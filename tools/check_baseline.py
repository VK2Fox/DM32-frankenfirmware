#!/usr/bin/env python3
"""Verify and package an unmodified upstream baseline for engineering inspection."""
import hashlib, json, pathlib, subprocess, shutil
root=pathlib.Path(__file__).resolve().parents[1]
src=root/"upstream/radiofoundry"
pin="72242ab0cea6bb463863e0fa5aa0bb4f8187b548"
actual=subprocess.check_output(["git","-C",str(src),"rev-parse","HEAD"],text=True).strip()
if actual!=pin: raise SystemExit("Wrong upstream revision")
image=src/"build/dm32/rfoundry_dm32.bin"
data=image.read_bytes()
budget=0x030E8000-0x0300C000
if not 0<len(data)<=budget: raise SystemExit("Application image exceeds linker region or is empty")
out=root/"build/baseline"
out.mkdir(parents=True,exist_ok=True)
name="radiofoundry-dm32-unmodified-baseline.bin"
(out/name).write_bytes(data)
manifest={"board":"dm32","upstream":"RadioFoundry/RadioFoundry","commit":actual,"application_base":"0x0300C000","codec_slot":"0x030E8000","image":name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"hardware_tested":False,"frankenfirmware_features":False,"release_eligible":False}
(out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
(out/"README.txt").write_text("Unmodified RadioFoundry baseline for engineering inspection. NOT Frankenfirmware, not a hardware beta, no expanded storage. No proprietary codec included by this workflow. Do not use as an installation package.\n")
shutil.copy2(src/"LICENSE",out/"UPSTREAM-LICENSE.txt")
print(json.dumps(manifest,indent=2))
