#!/usr/bin/env python3
import hashlib,json,pathlib,sys,shutil
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
tag="v0.0.10-alpha";name="dm32-frankenfirmware-"+tag+".bin"
features=json.loads((root/"resolved-features.json").read_text())
assert all(features.get(x)=="y" for x in ("FM","DMR","P25","NXDN","YSF","M17","DSTAR"))
data=(root/"dm32-multimode-engineering.bin").read_bytes()
assert 0<len(data)<=901120
(out/name).write_bytes(data)
(out/"manifest.json").write_text(json.dumps({"board":"dm32","version":tag,"application_base":"0x0300C000","codec_slot":"0x030E8000","codec_included":False,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"source_commit":sys.argv[3],"contacts":1024,"channels":1024,"expanded_contacts_integrated":False,"hardware_tested":False,"features":[k for k,v in features.items() if v=="y"]},indent=2))
for n in ("prepared-source.tar.gz","DONOR-GPL-3.0.txt","RADIOFOUNDRY-LICENSE.txt","resolved-features.json"):shutil.copy2(root/n,out/n)
