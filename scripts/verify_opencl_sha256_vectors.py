"""Multi-vector OpenCL SHA-256 validation for one-block messages.

The host performs standard SHA-256 padding; the GPU performs the 64-round
compression. This is a correctness test, not a throughput benchmark.
Messages must be at most 55 bytes (one SHA-256 block after padding).
"""
import hashlib
import struct
import sys

import numpy as np
import pyopencl as cl

KERNEL = r"""
__constant uint K[64] = {
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,
0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,
0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,
0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,
0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,
0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,
0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,
0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,
0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
};
#define ROR(x,n) rotate((x), (uint)(32-(n)))

__kernel void sha256_blocks(__global const uchar *blocks,
                            __global uint *digests) {
    const uint gid = get_global_id(0);
    const __global uchar *block = blocks + gid * 64;
    uint w[64];
    for (uint i=0; i<16; ++i) {
        uint j=i*4;
        w[i]=((uint)block[j]<<24)|((uint)block[j+1]<<16)|
             ((uint)block[j+2]<<8)|(uint)block[j+3];
    }
    for (uint i=16; i<64; ++i) {
        uint x=w[i-15], y=w[i-2];
        uint s0=ROR(x,7)^ROR(x,18)^(x>>3);
        uint s1=ROR(y,17)^ROR(y,19)^(y>>10);
        w[i]=w[i-16]+s0+w[i-7]+s1;
    }

    uint a=0x6a09e667U, b=0xbb67ae85U;
    uint c=0x3c6ef372U, d=0xa54ff53aU;
    uint e=0x510e527fU, f=0x9b05688cU;
    uint g=0x1f83d9abU, h=0x5be0cd19U;
    for (uint i=0; i<64; ++i) {
        uint s1=ROR(e,6)^ROR(e,11)^ROR(e,25);
        uint ch=(e&f)^((~e)&g);
        uint t1=h+s1+ch+K[i]+w[i];
        uint s0=ROR(a,2)^ROR(a,13)^ROR(a,22);
        uint maj=(a&b)^(a&c)^(b&c);
        uint t2=s0+maj;
        h=g; g=f; f=e; e=d+t1;
        d=c; c=b; b=a; a=t1+t2;
    }
    __global uint *out=digests+gid*8;
    out[0]=a+0x6a09e667U; out[1]=b+0xbb67ae85U;
    out[2]=c+0x3c6ef372U; out[3]=d+0xa54ff53aU;
    out[4]=e+0x510e527fU; out[5]=f+0x9b05688cU;
    out[6]=g+0x1f83d9abU; out[7]=h+0x5be0cd19U;
}
"""

VECTORS = [
    ("empty", b"", "e3b0c44298fc1c149afbf4c8996fb924"
                "27ae41e4649b934ca495991b7852b855"),
    ("abc", b"abc", "ba7816bf8f01cfea414140de5dae2223"
                    "b00361a396177a9cb410ff61f20015ad"),
    ("compressed secp256k1 G", bytes.fromhex(
        "0279BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798"
    ), "0f715baf5d4c2ed329785cef29e562f73488c8a2bb9dbc5700b361d54b9b0554"),
    ("55-byte boundary", bytes(range(55)), None),
]


def padded_block(message):
    if len(message) > 55:
        raise ValueError("this test supports one-block messages up to 55 bytes")
    block = bytearray(64)
    block[:len(message)] = message
    block[len(message)] = 0x80
    block[56:64] = (len(message) * 8).to_bytes(8, "big")
    return block


def main():
    try:
        devices = [
            device
            for platform in cl.get_platforms()
            for device in platform.get_devices()
            if device.type & cl.device_type.GPU
        ]
    except Exception as exc:
        raise SystemExit(f"OpenCL discovery failed: {exc}") from exc
    if not devices:
        raise SystemExit("No OpenCL GPU device found")

    device = next(
        (d for d in devices if "Iris" in d.name),
        devices[0],
    )
    print(f"GPU: {device.name}")
    print(f"Driver: {device.driver_version}")

    blocks = np.frombuffer(
        b"".join(padded_block(message) for _, message, _ in VECTORS),
        dtype=np.uint8,
    ).copy()
    output = np.empty((len(VECTORS), 8), dtype=np.uint32)

    context = cl.Context([device])
    queue = cl.CommandQueue(context)
    program = cl.Program(context, KERNEL).build()
    input_buffer = cl.Buffer(
        context, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR,
        hostbuf=blocks,
    )
    output_buffer = cl.Buffer(
        context, cl.mem_flags.WRITE_ONLY, output.nbytes
    )
    program.sha256_blocks(
        queue, (len(VECTORS),), None, input_buffer, output_buffer
    )
    cl.enqueue_copy(queue, output, output_buffer).wait()

    failures = []
    for index, (name, message, known_answer) in enumerate(VECTORS):
        gpu_digest = struct.pack(">8I", *map(int, output[index])).hex()
        cpu_digest = hashlib.sha256(message).hexdigest()
        if gpu_digest != cpu_digest:
            failures.append(name)
        if known_answer is not None and cpu_digest != known_answer:
            failures.append(f"{name} CPU known-answer")
        print(f"{name}: {'PASS' if gpu_digest == cpu_digest else 'FAIL'}")
        print(f"  GPU: {gpu_digest}")
        print(f"  CPU: {cpu_digest}")

    if failures:
        raise SystemExit("FAILED: " + ", ".join(failures))
    print(f"PASS: all {len(VECTORS)} OpenCL SHA-256 vectors")


if __name__ == "__main__":
    main()
