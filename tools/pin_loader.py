#!/usr/bin/env python3
"""Restrict the public loader to the pinned DM32 engineering alpha."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"static/js/flasher/app.js"
s=p.read_text(encoding="utf-8")
def replace(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError("Unexpected upstream loader source: "+old)
 s=s.replace(old,new,1)
replace("function startView() {", """function startView() {
 return panel("Install DM32 Frankenfirmware",
  notice("Engineering alpha v0.0.1. Hardware testing pending; list sizes remain unchanged. Back up firmware, calibration and codeplug before proceeding.", "info"),
  button("Install v0.0.1-alpha", () => { S.task = "install"; S.step = 0; render(); }, { primary: true }));
}
function upstreamStartViewUnused() {""")
replace("function buildView() {", """function buildView() {
 const out=h("div",{class:"flasher"});
 const forward=S.forward;
 forward(null);
 out.append(panel("Preloaded Frankenfirmware",h("p",{},"Loading and verifying v0.0.1-alpha…")));
 (async()=>{
  try{
   if(S.board?.id!=="dm32")throw Error("Only the DM32 board is supported");
   const response=await fetch(ROOT+"firmware/dm32-frankenfirmware-v0.0.1-alpha.bin");
   if(!response.ok)throw Error("Firmware download failed: "+response.status);
   const image=new Uint8Array(await response.arrayBuffer());
   if(image.length!==779904 || await sha256(image)!=="256882eafb1874c79716cb4a20c2ad74272f713d9f9da3df4ecdc1f8354d8c12")throw Error("Pinned firmware size or SHA-256 mismatch");
   const manifest=await forDevBuild(S.board,image);
   manifest.version="v0.0.1-alpha";
   manifest.git="3dc6c84faa18a53fb60c109d6cad95b7ed3b2ceb";
   const board=await verify(manifest,image,fb(),"dm32");
   if(!out.isConnected)return;
   S.firmware={manifest,image,source:"VK2FOX Frankenfirmware v0.0.1-alpha",origin:"own",board};
   out.replaceChildren(panel("Preloaded Frankenfirmware",notice("Verified v0.0.1-alpha — 779,904 bytes. No codec included.", "ok"),h("p",{},"Continue to the original device checks and backup procedure.")));
   forward(button("Continue",()=>next(),{primary:true}));
  }catch(e){if(out.isConnected){out.replaceChildren(notice(e.message,"bad"));forward(null)}}
 })();
 return out;
}
function upstreamBuildViewUnused() {""")
replace("S.data = await loadData();", """S.data = await loadData();
  S.data.radios=S.data.radios.filter(r=>r.flash.board==="dm32");
  if(S.data.radios.length!==1)throw Error("DM32 board registry unavailable");""")
replace('if (/(?:^#|&)update(?:&|$)/.test(location.hash)) {','if (false) {')
replace("showBetaNotice();","/* Upstream release promotion omitted for pinned VK2FOX build. */")
p.write_text(s,encoding="utf-8")
