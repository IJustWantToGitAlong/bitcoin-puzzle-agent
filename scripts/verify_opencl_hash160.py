"""End-to-end OpenCL HASH160 validation for compressed secp256k1 public keys.

Runs SHA-256 then RIPEMD-160 on the Intel GPU and compares the final
HASH160 against an independent Python hashlib reference. Correctness only;
this is not a private-key search or throughput benchmark.
"""
import hashlib
import struct
import numpy as np
import pyopencl as cl

RL = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,
      7,4,13,1,10,6,15,3,12,0,9,5,2,14,11,8,
      3,10,14,4,9,15,8,1,2,7,0,6,13,11,5,12,
      1,9,11,10,0,8,12,4,13,3,7,15,14,5,6,2,
      4,0,5,9,7,12,2,10,14,1,3,8,11,6,15,13]
RR = [5,14,7,0,9,2,11,4,13,6,15,8,1,10,3,12,
      6,11,3,7,0,13,5,10,14,15,8,12,4,9,1,2,
      15,5,1,3,7,14,6,9,11,8,12,2,10,0,4,13,
      8,6,4,1,3,11,15,0,5,12,2,13,9,7,10,14,
      12,15,10,4,1,5,8,7,6,2,13,14,0,3,9,11]
SL = [11,14,15,12,5,8,7,9,11,13,14,15,6,7,9,8,
      7,6,8,13,11,9,7,15,7,12,15,9,11,7,13,12,
      11,13,6,7,14,9,13,15,14,8,13,6,5,12,7,5,
      11,12,14,15,14,15,9,8,9,14,5,6,8,6,5,12,
      9,15,5,11,6,8,13,12,5,12,13,14,11,8,5,6]
SR = [8,9,9,11,13,15,15,5,7,7,8,11,14,14,12,6,
      9,13,15,7,12,8,9,11,7,7,12,7,6,15,13,11,
      9,7,15,11,8,6,6,14,12,13,5,14,13,13,7,5,
      15,5,8,11,14,14,6,14,6,9,12,9,12,5,15,8,
      8,5,12,9,12,5,14,6,8,13,6,5,15,13,11,11]

SHA256_KERNEL = r"""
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

RIPEMD160_TEMPLATE = r"""
__constant uint RL[80] = {{{RL}}};
__constant uint RR[80] = {{{RR}}};
__constant uint SL[80] = {{{SL}}};
__constant uint SR[80] = {{{SR}}};
#define ROL(x,n) rotate((x),(uint)(n))
uint fleft(uint j,uint x,uint y,uint z) {{
    if(j<16) return x^y^z;
    if(j<32) return (x&y)|(~x&z);
    if(j<48) return (x|~y)^z;
    if(j<64) return (x&z)|(y&~z);
    return x^(y|~z);
}}
uint fright(uint j,uint x,uint y,uint z) {{
    if(j<16) return x^(y|~z);
    if(j<32) return (x&z)|(y&~z);
    if(j<48) return (x|~y)^z;
    if(j<64) return (x&y)|(~x&z);
    return x^y^z;
}}
__kernel void ripemd160_32(__global const uchar *input,
                           __global uint *output) {{
    uint gid=get_global_id(0);
    __global const uchar *p=input+gid*32;
    uint X[16];
    for(uint i=0;i<16;i++) X[i]=0;
    for(uint i=0;i<32;i++) X[i>>2]|=((uint)p[i])<<(8*(i&3));
    X[8]=0x00000080U;
    X[14]=256U;
    uint h0=0x67452301U,h1=0xefcdab89U,h2=0x98badcfeU;
    uint h3=0x10325476U,h4=0xc3d2e1f0U;
    uint a=h0,b=h1,c=h2,d=h3,e=h4;
    uint aa=h0,bb=h1,cc=h2,dd=h3,ee=h4;
    for(uint j=0;j<80;j++) {{
        uint r=j/16;
        uint kl = r==0?0x00000000U:r==1?0x5a827999U:
                  r==2?0x6ed9eba1U:r==3?0x8f1bbcdcU:0xa953fd4eU;
        uint kr = r==0?0x50a28be6U:r==1?0x5c4dd124U:
                  r==2?0x6d703ef3U:r==3?0x7a6d76e9U:0x00000000U;
        uint t=ROL(a+fleft(j,b,c,d)+X[RL[j]]+kl,SL[j])+e;
        a=e;e=d;d=ROL(c,10);c=b;b=t;
        t=ROL(aa+fright(j,bb,cc,dd)+X[RR[j]]+kr,SR[j])+ee;
        aa=ee;ee=dd;dd=ROL(cc,10);cc=bb;bb=t;
    }}
    uint t=h1+c+dd;
    output[gid*5+0]=h1+c+dd;
    output[gid*5+1]=h2+d+ee;
    output[gid*5+2]=h3+e+aa;
    output[gid*5+3]=h4+a+bb;
    output[gid*5+4]=h0+b+cc;
}}
"""

RIPEMD160_KERNEL = RIPEMD160_TEMPLATE.format(
    RL=",".join(map(str, RL)), RR=",".join(map(str, RR)),
    SL=",".join(map(str, SL)), SR=",".join(map(str, SR))
)

VECTORS = [
    ("compressed secp256k1 G",
     bytes.fromhex("0279BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798"),
     "751e76e8199196d454941c45d1b3a323f1433bd6"),
    ("compressed secp256k1 2G",
     bytes.fromhex("02C6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5"),
     None),
]

def padded_sha_block(message):
    if len(message) > 55:
        raise ValueError("one-block SHA-256 input must be <=55 bytes")
    block = bytearray(64)
    block[:len(message)] = message
    block[len(message)] = 0x80
    block[56:64] = (len(message) * 8).to_bytes(8, "big")
    return block

def main():
    devices = [d for p in cl.get_platforms() for d in p.get_devices()
               if d.type & cl.device_type.GPU]
    if not devices:
        raise SystemExit("No OpenCL GPU device found")
    device = next((d for d in devices if "Iris" in d.name), devices[0])
    print(f"GPU: {device.name}")
    print(f"Driver: {device.driver_version}")

    ctx = cl.Context([device])
    queue = cl.CommandQueue(ctx)
    program = cl.Program(ctx, SHA256_KERNEL + "\n" + RIPEMD160_KERNEL).build()

    blocks = np.frombuffer(
        b"".join(padded_sha_block(pub) for _, pub, _ in VECTORS),
        dtype=np.uint8).copy()
    sha_words = np.empty((len(VECTORS), 8), dtype=np.uint32)
    ib = cl.Buffer(ctx, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR,
                   hostbuf=blocks)
    sb = cl.Buffer(ctx, cl.mem_flags.WRITE_ONLY, sha_words.nbytes)
    program.sha256_blocks(queue, (len(VECTORS),), None, ib, sb)
    cl.enqueue_copy(queue, sha_words, sb).wait()

    sha_bytes = b"".join(struct.pack(">8I", *map(int, row)) for row in sha_words)
    digest_input = np.frombuffer(sha_bytes, dtype=np.uint8).copy()
    ripemd_words = np.empty((len(VECTORS), 5), dtype=np.uint32)
    rb_in = cl.Buffer(ctx, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR,
                      hostbuf=digest_input)
    rb_out = cl.Buffer(ctx, cl.mem_flags.WRITE_ONLY, ripemd_words.nbytes)
    program.ripemd160_32(queue, (len(VECTORS),), None, rb_in, rb_out)
    cl.enqueue_copy(queue, ripemd_words, rb_out).wait()

    failures = []
    for i, (name, pub, known_hash160) in enumerate(VECTORS):
        gpu_sha = struct.pack(">8I", *map(int, sha_words[i])).hex()
        cpu_sha = hashlib.sha256(pub).hexdigest()
        gpu_hash160 = struct.pack("<5I", *map(int, ripemd_words[i])).hex()
        cpu_hash160 = hashlib.new("ripemd160", hashlib.sha256(pub).digest()).hexdigest()
        ok = gpu_sha == cpu_sha and gpu_hash160 == cpu_hash160
        if known_hash160 is not None:
            ok = ok and cpu_hash160 == known_hash160
        print(f"{name}: {'PASS' if ok else 'FAIL'}")
        print(f"  GPU SHA-256: {gpu_sha}")
        print(f"  CPU SHA-256: {cpu_sha}")
        print(f"  GPU HASH160: {gpu_hash160}")
        print(f"  CPU HASH160: {cpu_hash160}")
        if not ok:
            failures.append(name)
    if failures:
        raise SystemExit("FAILED: " + ", ".join(failures))
    print(f"PASS: complete GPU HASH160 pipeline ({len(VECTORS)} public keys)")

if __name__ == "__main__":
    main()
