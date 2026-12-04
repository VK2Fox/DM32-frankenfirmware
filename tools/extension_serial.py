#!/usr/bin/env python3
"""Engineering extension serial tool. Read-only unless explicit initialize or write requested."""
import argparse,json,struct
MAGIC=b"FFCT"
def record(c):
 mode={"dmr":1,"nxdn":2,"p25":3}[c["mode"]]
 slot=int(c["number"]);id=int(c["id"])
 if not 1025<=slot<=20000 or not 1<=id<=(0xffffff if mode==1 else 65535) or c.get("type")!="group":raise ValueError("Invalid extension contact")
 name=str(c["name"]).encode("ascii","replace")[:16]
 if not name or any(x<32 or x>126 for x in name):raise ValueError("Invalid name")
 return slot,mode,name.ljust(16,b"\xff")+bytes.fromhex(f"{id:08d}")+b"\x00\x00\x00\x01"
def command(op,payload=b""):return b"D\xf3"+bytes([op])+payload
def transact(port,op,payload=b""):
 port.write(command(op,payload));port.flush();r=port.read(31)
 if len(r)!=31 or r[:3]!=command(op):raise RuntimeError("No compatible extension reply")
 return r
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("port");p.add_argument("--baud",type=int,default=115200);p.add_argument("--probe",action="store_true");p.add_argument("--initialize",action="store_true");p.add_argument("--project");p.add_argument("--use-at-own-risk",action="store_true");a=p.parse_args()
 if (a.initialize or a.project) and not a.use_at_own_risk:p.error("Writes require --use-at-own-risk and a verified backup/recovery method")
 rows=[]
 if a.project:
  with open(a.project,encoding="utf-8") as f:d=json.load(f)
  if d.get("format")!="vk2fox-project/1":raise ValueError("Expected expanded CPS project")
  rows=[record(c) for c in d["extra"]]
  if len({r[0] for r in rows})!=len(rows):raise ValueError("Duplicate slots")
 import serial
 with serial.Serial(a.port,a.baud,timeout=30) as port:
  probe=transact(port,0)
  if probe[3]!=1 or probe[4]!=1 or int.from_bytes(probe[6:8],"big")!=20000:raise RuntimeError("Unsupported protocol")
  print("Extension header status:",probe[5],"(0 unreadable, 1 erased header, 2 owned, 3 foreign)")
  if not (a.initialize or a.project):return
  port.write(b"C\x00");port.flush()
  if port.read(1)!=b"-":raise RuntimeError("Programming session failed")
  try:
   if a.initialize and probe[5]!=2:
    if transact(port,1,MAGIC)[3]!=1:raise RuntimeError("Native region not completely blank or initialization failed")
   if a.project:
    if transact(port,0)[5]!=2:raise RuntimeError("Extension not initialized")
    for slot,mode,raw in rows:
     addr=struct.pack(">H",slot)
     old=transact(port,2,addr)
     if old[3]==1 and (old[6]!=mode or old[7:]!=raw):raise RuntimeError(f"Occupied extension slot {slot}; refusing overwrite")
     if old[3]!=1 and transact(port,3,addr+bytes([mode])+raw+MAGIC)[3]!=1:raise RuntimeError(f"Write failed at {slot}")
     check=transact(port,2,addr)
     if check[3]!=1 or check[6]!=mode or check[7:]!=raw:raise RuntimeError(f"Readback failed at {slot}")
    print("Verified",len(rows),"extension records")
  finally:
   port.write(b"C\x05");port.flush()
if __name__=="__main__":main()
