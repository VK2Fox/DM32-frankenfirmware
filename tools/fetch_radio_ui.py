#!/usr/bin/env python3
"""Install published browser engine into site if built; fallback UI remains available."""
import pathlib,sys,urllib.request,tarfile,io,hashlib
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
url="https://github.com/VK2Fox/DM32-frankenfirmware/releases/download/v0.0.8-alpha/dm32-vk-ui-v8.tar.gz"
try:
 try:
  with urllib.request.urlopen(url,timeout=60) as r:data=r.read(25*1024*1024+1)
 except Exception:
  with urllib.request.urlopen(url.replace("v0.0.8-alpha","v0.0.7-alpha").replace("v8.tar.gz","v7.tar.gz"),timeout=60) as r:data=r.read(25*1024*1024+1)
 if len(data)>25*1024*1024:raise ValueError("oversized browser package")
 with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
  expected={"radio-ui.mjs","radio-ui.wasm","LICENSE.txt","DONOR-GPL-3.0.txt","release.json","SHA256SUMS.txt"}
  if set(t.getnames())!=expected:raise ValueError("Unexpected archive entries")
  files={}
  for n in expected:
   m=t.getmember(n)
   if not m.isfile() or m.size>25*1024*1024:raise ValueError("Invalid asset")
   files[n]=t.extractfile(m).read()
  sums=dict((name,digest) for digest,name in (l.split() for l in files["SHA256SUMS.txt"].decode().splitlines()))
  for n in expected-{"SHA256SUMS.txt"}:
   if hashlib.sha256(files[n]).hexdigest()!=sums.get(n):raise ValueError("Digest mismatch")
  for n,d in files.items():(out/n).write_bytes(d)
 print("Published browser UI installed")
except Exception as e:print("Native UI browser engine not available; no substitute simulator will be shown:",e)
