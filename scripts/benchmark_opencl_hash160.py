"""Profiled OpenCL HASH160 throughput benchmark.

Hashes batches of already-available compressed secp256k1 public keys.
Reports device kernel throughput and host enqueue/execution throughput.
Excludes ECC scalar multiplication/key generation and puzzle search.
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

CONVERT_KERNEL = r"""
__kernel void sha_words_to_digest(__global const uint *words,
                                  __global uchar *digests) {
    uint gid = get_global_id(0);
    for (uint i = 0; i < 8; ++i) {
        uint v = words[gid * 8 + i];
        digests[gid * 32 + i * 4 + 0] = (uchar)(v >> 24);
        digests[gid * 32 + i * 4 + 1] = (uchar)(v >> 16);
        digests[gid * 32 + i * 4 + 2] = (uchar)(v >> 8);
        digests[gid * 32 + i * 4 + 3] = (uchar)v;
    }
}
"""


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

    # Alternate two valid compressed secp256k1 public keys.
    pubs = [VECTORS[i % len(VECTORS)][1] for i in range(args.batch_size)]
    blocks = np.frombuffer(
        b"".join(padded_sha_block(pub) for pub in pubs), dtype=np.uint8
    ).copy()
    sha_words = np.empty((args.batch_size, 8), dtype=np.uint32)
    ripemd_words = np.empty((args.batch_size, 5), dtype=np.uint32)

    ctx = cl.Context([device])
    queue = cl.CommandQueue(
        ctx, properties=cl.command_queue_properties.PROFILING_ENABLE
    )
    source = SHA256_KERNEL + "\n" + CONVERT_KERNEL + "\n" + RIPEMD160_KERNEL
    program = cl.Program(ctx, source).build()
    sha_kernel = cl.Kernel(program, "sha256_blocks")
    convert_kernel = cl.Kernel(program, "sha_words_to_digest")
    ripemd_kernel = cl.Kernel(program, "ripemd160_32")
    ib = cl.Buffer(ctx, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR,
                   hostbuf=blocks)
    sb = cl.Buffer(ctx, cl.mem_flags.READ_WRITE, sha_words.nbytes)
    db = cl.Buffer(ctx, cl.mem_flags.READ_WRITE, args.batch_size * 32)
    rb = cl.Buffer(ctx, cl.mem_flags.WRITE_ONLY, ripemd_words.nbytes)

    def enqueue_pipeline():
        e_sha = sha_kernel(queue, (args.batch_size,), None, ib, sb)
        e_convert = convert_kernel(queue, (args.batch_size,), None, sb, db)
        e_ripemd = ripemd_kernel(queue, (args.batch_size,), None, db, rb)
        return e_sha, e_convert, e_ripemd

    for _ in range(args.warmup):
        enqueue_pipeline()
    queue.finish()

    events = []
    wall_start = time.perf_counter()
    for _ in range(args.iterations):
        events.append(enqueue_pipeline())
    queue.finish()
    wall_elapsed = time.perf_counter() - wall_start

    sha_seconds = sum((a.profile.end - a.profile.start) / 1e9
                      for a, _, _ in events)
    convert_seconds = sum((b.profile.end - b.profile.start) / 1e9
                          for _, b, _ in events)
    ripemd_seconds = sum((c.profile.end - c.profile.start) / 1e9
                         for _, _, c in events)
    pipeline_seconds = sum((c.profile.end - a.profile.start) / 1e9
                           for a, _, c in events)

    cl.enqueue_copy(queue, sha_words, sb).wait()
    cl.enqueue_copy(queue, ripemd_words, rb).wait()

    expected = [
        hashlib.new("ripemd160", hashlib.sha256(pub).digest()).digest()
        for _, pub, _ in VECTORS
    ]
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
    print(f"GPU byte-order conversion time: {convert_seconds:.6f} s")
    print(f"GPU RIPEMD-160 kernel time: {ripemd_seconds:.6f} s")
    print(f"GPU pipeline kernel time: {pipeline_seconds:.6f} s")
    print(f"GPU kernel throughput: {total / pipeline_seconds:,.0f} HASH160/s")
    print(f"Host wall time (enqueue + execution): {wall_elapsed:.6f} s")
    print(f"Host wall throughput: {total / wall_elapsed:,.0f} HASH160/s")
    print("Scope: hashes precomputed public keys; excludes ECC scalar multiplication,")
    print("       key generation, host-to-device input transfer, and puzzle search.")


if __name__ == "__main__":
    main()
