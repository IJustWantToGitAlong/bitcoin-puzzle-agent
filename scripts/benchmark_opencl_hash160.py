"""Benchmark the validated OpenCL SHA-256 + RIPEMD-160 HASH160 pipeline.

Measures GPU kernel time and end-to-end host wall time for hashing already-
available 33-byte public-key buffers. It deliberately excludes secp256k1
scalar multiplication/key generation and does not perform a puzzle search.
"""
import argparse
import hashlib
import struct
import time

import numpy as np
import pyopencl as cl

from verify_opencl_hash160 import (
    SHA256_KERNEL, RIPEMD160_KERNEL, VECTORS, padded_sha_block
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=16384)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=3)
    args = parser.parse_args()
    if args.batch_size < 2 or args.iterations < 1 or args.warmup < 0:
        raise SystemExit("batch-size must be >=2, iterations >=1, warmup >=0")

    devices = [d for p in cl.get_platforms() for d in p.get_devices()
               if d.type & cl.device_type.GPU]
    if not devices:
        raise SystemExit("No OpenCL GPU device found")
    device = next((d for d in devices if "Iris" in d.name), devices[0])
    print(f"GPU: {device.name}")
    print(f"Driver: {device.driver_version}")

    # Alternate two known-valid compressed secp256k1 public keys.
    pubs = [VECTORS[i % len(VECTORS)][1] for i in range(args.batch_size)]
    blocks = np.frombuffer(
        b"".join(padded_sha_block(pub) for pub in pubs), dtype=np.uint8
    ).copy()
    sha_words = np.empty((args.batch_size, 8), dtype=np.uint32)
    ripemd_words = np.empty((args.batch_size, 5), dtype=np.uint32)

    ctx = cl.Context([device])
    queue = cl.CommandQueue(ctx, properties=cl.command_queue_properties.PROFILING_ENABLE)
    program = cl.Program(ctx, SHA256_KERNEL + "\n" + RIPEMD160_KERNEL).build()
    ib = cl.Buffer(ctx, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR,
                   hostbuf=blocks)
    sb = cl.Buffer(ctx, cl.mem_flags.READ_WRITE, sha_words.nbytes)
    rb = cl.Buffer(ctx, cl.mem_flags.READ_WRITE, args.batch_size * 32)

    def enqueue_pipeline():
        e1 = program.sha256_blocks(queue, (args.batch_size,), None, ib, sb)
        e2 = program.ripemd160_32(queue, (args.batch_size,), None, sb, rb)
        return e1, e2

    for _ in range(args.warmup):
        enqueue_pipeline()
    queue.finish()

    events = []
    wall_start = time.perf_counter()
    for _ in range(args.iterations):
        events.append(enqueue_pipeline())
    queue.finish()
    wall_elapsed = time.perf_counter() - wall_start

    gpu_kernel_seconds = sum(
        (e2.profile.end - e1.profile.start) / 1e9 for e1, ec, e2 in events
    )
    sha_seconds = sum((e1.profile.end - e1.profile.start) / 1e9
                      for e1, e2 in events)
    ripemd_seconds = sum((e2.profile.end - e2.profile.start) / 1e9
                         for e1, e2 in events)

    cl.enqueue_copy(queue, sha_words, sb).wait()
    cl.enqueue_copy(queue, ripemd_words, rb).wait()

    expected = []
    for _, pub, _ in VECTORS:
        expected.append(hashlib.new(
            "ripemd160", hashlib.sha256(pub).digest()
        ).digest())
    failures = 0
    for i in range(args.batch_size):
        actual = struct.pack("<5I", *map(int, ripemd_words[i]))
        if actual != expected[i % len(expected)]:
            failures += 1
    if failures:
        raise SystemExit(f"Correctness check failed for {failures} outputs")

    total = args.batch_size * args.iterations
    print(f"Correctness: PASS ({args.batch_size} outputs verified)")
    print(f"Batch size: {args.batch_size}")
    print(f"Measured iterations: {args.iterations}")
    print(f"Total HASH160 operations: {total}")
    print(f"GPU SHA-256 kernel time: {sha_seconds:.6f} s")
    print(f"GPU RIPEMD-160 kernel time: {ripemd_seconds:.6f} s")
    print(f"GPU pipeline kernel time: {gpu_kernel_seconds:.6f} s")
    print(f"GPU kernel throughput: {total / gpu_kernel_seconds:,.0f} HASH160/s")
    print(f"Host wall time (enqueue + execution): {wall_elapsed:.6f} s")
    print(f"Host wall throughput: {total / wall_elapsed:,.0f} HASH160/s")
    print("Scope: hashing precomputed public keys only; excludes ECC scalar multiplication,")
    print("       key generation, host-to-device input transfer, and puzzle search.")


if __name__ == "__main__":
    main()
