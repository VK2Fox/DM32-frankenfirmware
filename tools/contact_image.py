#!/usr/bin/env python3
"""Offline contact snapshot builder; output is NOT a flash image."""
import argparse, pathlib, struct, zlib
SIZE=24
LEGACY=1024
def build(raw, slots):
    if len(raw)!=LEGACY*SIZE:
        raise ValueError("Expected exactly 1024 raw legacy contact records")
    if not LEGACY<=slots<=(0xffffffff-32)//SIZE:
        raise ValueError("Invalid capacity")
    payload=raw+b'\xff'*((slots-LEGACY)*SIZE)
    h=struct.pack('<4sIIII',b'FFC1',1,slots,SIZE,zlib.crc32(payload))
    return h+struct.pack('<I',zlib.crc32(h))+bytes(8)+payload
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('legacy_table',type=pathlib.Path)
    p.add_argument('output',type=pathlib.Path)
    p.add_argument('--slots',type=int,default=20000)
    a=p.parse_args()
    if a.slots>1000000: p.error('Host tool safety ceiling: 1 million slots')
    try:
        image=build(a.legacy_table.read_bytes(),a.slots)
        with a.output.open('xb') as f: f.write(image)
    except (ValueError,OSError) as e: p.error(str(e))
    print(f'{a.slots} slots; {len(image)} bytes; offline snapshot only')
if __name__=='__main__': main()
