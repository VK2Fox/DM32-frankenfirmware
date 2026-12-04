#!/usr/bin/env python3
"""Restrict the public loader to verified VK2FOX DM32 releases."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"static/js/flasher/app.js"
s=p.read_text(encoding="utf-8")
def replace(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError("Unexpected upstream loader source: "+old)
 s=s.replace(old,new,1)
replace("function startView() {", """let vkRelease = null;
let vkCatalog = null;
async function vkReleases() {
 if(vkCatalog)return vkCatalog;
 const r=await fetch(ROOT+"firmware/releases.json",{cache:"no-cache"});
 if(!r.ok)throw Error("Release catalogue unavailable: "+r.status);
 const data=await r.json();
 if(!Array.isArray(data.releases))throw Error("Invalid release catalogue");
 return vkCatalog=data.releases;
}
function startView() {
 const out=h("div",{class:"flasher"});
 out.append(panel("VK2FOX Frankenfirmware releases",notice("Back up firmware, calibration and codeplug before installation. Choose a release below; no firmware is installed automatically.","info"),h("p",{},"Loading releases…")));
 (async()=>{try{
 const releases=await vkReleases();if(!out.isConnected)return;
 out.replaceChildren(panel("Choose firmware release",
 ...releases.map(r=>h("div",{class:"notice"},
 h("h3",{},r.tag+(r===releases[0]?" · Latest":"")),
 h("p",{},h("strong",{},r.stability)),
 h("p",{},r.description),
 h("p",{class:"small"},r.installable?("DM32 · "+r.bytes.toLocaleString()+" bytes · "+r.contacts+" contacts"):"Not available for web installation"),
 h("a",{href:r.url,target:"_blank",rel:"noopener"},"Release notes")," ",
 button("Select "+r.tag,()=>{vkRelease=r;S.task="install";S.step=0;render()},{primary:true,disabled:!r.installable}))),
 h("p",{class:"small muted"},"Stability descriptions are based on release metadata and documented testing, not inferred from version numbers.")));
 }catch(e){if(out.isConnected)out.replaceChildren(notice(e.message,"bad"))}})();
 return out;
}
function upstreamStartViewUnused() {""")
replace("function buildView() {", """function buildView() {
 const out=h("div",{class:"flasher"});
 const forward=S.forward;
 forward(null);
 out.append(panel("Selected Frankenfirmware",h("p",{},"Loading and verifying firmware…")));
 (async()=>{
  try{
   if(S.board?.id!=="dm32")throw Error("Only the DM32 board is supported");
   if(!vkRelease)throw Error("Return to the release list and select a firmware version.");
   const r=vkRelease;
   if(!r.installable||!/^dm32-frankenfirmware-v[0-9A-Za-z.\\-]+\\.bin$/.test(r.file))throw Error("Release is not installable");
   const response=await fetch(ROOT+"firmware/"+r.file);
   if(!response.ok)throw Error("Firmware download failed: "+response.status);
   const image=new Uint8Array(await response.arrayBuffer());
   if(image.length!==r.bytes||image.length>901120||await sha256(image)!==r.sha256)throw Error("Firmware size or SHA-256 mismatch");
   const manifest=await forDevBuild(S.board,image);
   manifest.version=r.tag;manifest.git=r.source_commit;
   const board=await verify(manifest,image,fb(),"dm32");
   if(!out.isConnected)return;
   S.firmware={manifest,image,source:"VK2FOX Frankenfirmware "+r.tag,origin:"own",board};
   out.replaceChildren(panel("Selected firmware",notice("Verified "+r.tag+" — "+r.bytes.toLocaleString()+" bytes.","ok"),h("p",{},r.stability+": "+r.description),h("p",{},"Continue to the original device checks and backup procedure.")));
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
replace("showBetaNotice();","/* Upstream release promotion omitted for VK2FOX builds. */")
p.write_text(s,encoding="utf-8")
