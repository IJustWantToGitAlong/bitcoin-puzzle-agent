"""OpenCL RIPEMD-160 validation for 32-byte SHA-256 digests.

This is a correctness test, not a throughput benchmark. The kernel accepts
one 32-byte digest per work-item and applies the single-block RIPEMD-160
padding required for HASH160.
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

def arr(name, values):
    return f"__constant uint {name}[80] = {{{','.join(str(x) for x in values)}}};"

KERNEL = r"""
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
""".format(RL=",".join(map(str,RL)),RR=",".join(map(str,RR)),
           SL=",".join(map(str,SL)),SR=",".join(map(str,SR)))

def main():
    try:
        hashlib.new("ripemd160")
    except ValueError as exc:
        raise SystemExit(f"CPU RIPEMD-160 unavailable: {exc}")
    devices=[d for p in cl.get_platforms() for d in p.get_devices()
             if d.type & cl.device_type.GPU]
    if not devices:
        raise SystemExit("No OpenCL GPU device found")
    device=next((d for d in devices if "Iris" in d.name),devices[0])
    print(f"GPU: {device.name}")
    print(f"Driver: {device.driver_version}")

    # Test the generator's SHA-256 digest plus three deterministic 32-byte inputs.
    inputs=[
        hashlib.sha256(bytes.fromhex(
          "0279BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798"
        )).digest(),
        bytes(32),
        bytes(range(32)),
        hashlib.sha256(b"OpenCL RIPEMD-160 validation").digest(),
    ]
    host=np.frombuffer(b"".join(inputs),dtype=np.uint8).copy()
    output=np.empty((len(inputs),5),dtype=np.uint32)
    ctx=cl.Context([device]); queue=cl.CommandQueue(ctx)
    program=cl.Program(ctx,KERNEL).build()
    ib=cl.Buffer(ctx,cl.mem_flags.READ_ONLY|cl.mem_flags.COPY_HOST_PTR,hostbuf=host)
    ob=cl.Buffer(ctx,cl.mem_flags.WRITE_ONLY,output.nbytes)
    program.ripemd160_32(queue,(len(inputs),),None,ib,ob)
    cl.enqueue_copy(queue,output,ob).wait()

    failures=[]
    for i,value in enumerate(inputs):
        gpu=struct.pack("<5I",*map(int,output[i])).hex()
        cpu=hashlib.new("ripemd160",value).hexdigest()
        print(f"vector {i}: {'PASS' if gpu==cpu else 'FAIL'}")
        print(f"  GPU: {gpu}")
        print(f"  CPU: {cpu}")
        if gpu!=cpu: failures.append(i)
    if failures:
        raise SystemExit(f"FAILED vectors: {failures}")
    print(f"PASS: all {len(inputs)} OpenCL RIPEMD-160 vectors")

if __name__=="__main__":
    main()
