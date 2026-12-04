// VK2FOX Pi-Star import, adapted for the upstream RadioWorks editor.
import { LIMITS } from "../codeplug/records.js";
import { newContact } from "../codeplug/model.js";
import { ID_RANGES } from "../codeplug/contactmodes.js";
import { newFolder, FOLDERS_MAX } from "../codeplug/contactfolders.js";
import { readLibrary,storeLibrary,filterLibrary,totals,storeExpanded } from "./pistar-library.js";
const modes=["dmr","p25","nxdn"];
const label=m=>m.toUpperCase();
const nameFor=(s,id)=>String(s||id).replace(/[^\x20-\x7e]/g,"?").trim().slice(0,LIMITS.name)||String(id);
export function planImport(model,rows,mode,network,query,max=LIMITS.contacts){
 const existing=new Set(model.contacts.filter(c=>!c.trunk&&c.type==="group"&&((c.mode??"any")===mode||(c.mode??"any")==="any")).map(c=>c.id));
 const used=new Set(model.contacts.map(c=>c.number).filter(n=>Number.isInteger(n)&&n>=1&&n<=max));
 const available=Math.max(0,max-model.contacts.length);
 const candidates=[];let duplicate=0,invalid=0,overflow=0,slot=1;
 for(const r of rows){
  if(String(r.protocol).toLowerCase()!==mode||r.kind!=="talkgroup"||(network&&r.network!==network)||query&&![r.name,r.address,r.network,r.description].some(x=>String(x??"").toLowerCase().includes(query)))continue;
  const id=Number(r.address),range=ID_RANGES[mode]?.group;
  if(!/^\d+$/.test(String(r.address))||!range||!Number.isSafeInteger(id)||id<range[0]||id>range[1]){invalid++;continue}
  if(existing.has(id)){duplicate++;continue}existing.add(id);
  if(candidates.length>=available){overflow++;continue}
  while(used.has(slot))slot++;if(slot>max){overflow++;continue}
  candidates.push({number:slot,id,name:nameFor(r.name,id),type:"group",timeslot:0,mode});used.add(slot++);
 }
 return {candidates,duplicate,invalid,overflow,available};
}
export function openPiStar(api){
 const {h,button}=api;
 const mode=h("select",{},...modes.map(m=>h("option",{value:m},label(m))));
 const network=h("select",{},h("option",{value:""},"All networks"));
 const query=h("input",{type:"search",placeholder:"Filter by name, ID or region"});
 const report=h("p",{role:"status",class:"small muted"},"Loading Pi-Star directory…");
 const preview=h("p",{class:"small"});
 let rows=[],ready=false,closed=false,loading=false;
 const update=()=>{const p=planImport(api.model,rows,mode.value,network.value,query.value.trim().toLowerCase());preview.textContent=p.candidates.length+" new / "+p.available+" available slots; "+p.duplicate+" duplicates, "+p.overflow+" over capacity, "+p.invalid+" invalid. Existing contacts will not be replaced.";return p};
 const networks=()=>{network.replaceChildren(h("option",{value:""},"All networks"),...[...new Set(rows.filter(r=>String(r.protocol).toLowerCase()===mode.value&&r.kind==="talkgroup").map(r=>r.network))].sort().map(n=>h("option",{value:n},n)));update()};
 async function load(){if(loading)return;loading=true;ready=false;report.textContent="Loading Pi-Star directory…";try{const res=await fetch("/api/directory",{cache:"no-cache"});if(!res.ok)throw Error("HTTP "+res.status);const data=await res.json();if(!Array.isArray(data.rows)||!Array.isArray(data.report))throw Error("Invalid response");if(closed)return;rows=data.rows;ready=true;const missing=data.report.filter(r=>r.status!=="fresh").map(r=>r.network);report.textContent=rows.length+" directory entries loaded."+ (missing.length?" Unavailable/cached: "+missing.join(", "):"");networks()}catch(e){if(!closed)report.textContent="Directory unavailable: "+e.message}finally{loading=false}}
 mode.onchange=networks;network.onchange=update;query.oninput=update;
 api.dialog("Auto import Pi-Star talkgroups",[h("p",{},"Select a mode and optionally a network or filter. D-STAR, YSF and M17 remain in the separate directory because this codeplug cannot encode them."),h("label",{},"Mode ",mode),h("label",{},"Network ",network),h("label",{},"Search ",query),button("Refresh listings",load),report,preview,h("p",{class:"small muted"},"Import saves to the current CPS workspace using its normal autosave. Read the radio first if you want to retain its existing codeplug; use Write Radio separately after review.")],"Import and store",(close)=>{
 if(!ready){report.textContent="Wait for a successful directory load.";return}
 const p=update();if(!p.candidates.length)return;
 const m=api.model,md=mode.value,folderName=label(md)+" Pi-Star";
 api.change("Import Pi-Star "+label(md),()=>{
  m.folders??=[];
  let folder=m.folders.find(f=>f.name===folderName&&f.kind==="tg"&&f.mode===md&&!f.trunk);
  if(!folder&&m.folders.length<FOLDERS_MAX){folder=newFolder({name:folderName,kind:"tg",mode:md});m.folders.push(folder)}
  for(const c of p.candidates)m.contacts.push(newContact({...c,...(folder?{folder}:{})}));
 });
 close();api.say("Imported "+p.candidates.length+" "+label(md)+" talkgroups into the current workspace. "+p.overflow+" exceeded capacity; "+p.duplicate+" duplicates skipped. Review and Write Radio when ready.","ok");
 },()=>{closed=true},{cancel:"Close"});
 load();
}

export function openLibrary(api){
 const {h,button}=api;
 const mode=h("select",{},h("option",{value:""},"All modes"),...["DMR","P25","NXDN","DSTAR","YSF","M17"].map(m=>h("option",{value:m},m)));
 const network=h("select",{},h("option",{value:""},"All networks"));
 const query=h("input",{type:"search",placeholder:"Search saved entries"});
 const status=h("p",{role:"status"},"Opening stored library…"),summary=h("p",{class:"small"}),body=h("tbody",{}),pageLabel=h("span",{}),prev=button("Previous",()=>{page--;draw()}),next=button("Next",()=>{page++;draw()});
 let saved=[],page=0,closed=false,busy=false;
 const selected=()=>filterLibrary(saved,mode.value,network.value,query.value);
 function draw(){
  const rows=selected(),pages=Math.max(1,Math.ceil(rows.length/100));page=Math.max(0,Math.min(page,pages-1));
  summary.textContent="Stored: "+saved.length+" | "+Object.entries(totals(saved)).map(([m,n])=>m+": "+n).join(" · ")+" | Matching: "+rows.length;
  body.replaceChildren(...rows.slice(page*100,page*100+100).map(r=>h("tr",{},...["protocol","network","kind","address","name"].map(k=>h("td",{},String(r[k]??""))))));
  pageLabel.textContent=" Page "+(page+1)+" of "+pages+" ";prev.disabled=page===0;next.disabled=page>=pages-1;
 }
 function networks(){network.replaceChildren(h("option",{value:""},"All networks"),...[...new Set(filterLibrary(saved,mode.value).map(r=>r.network))].sort().map(n=>h("option",{value:n},n)));page=0;draw()}
 async function load(){if(busy)return;busy=true;try{status.textContent="Fetching complete Pi-Star listings…";const res=await fetch("/api/directory",{cache:"no-cache"});if(!res.ok)throw Error("HTTP "+res.status);const data=await res.json();if(!Array.isArray(data.rows)||!Array.isArray(data.report))throw Error("Invalid directory response");const incoming=filterLibrary(data.rows,mode.value,network.value);saved=await storeLibrary(incoming);if(closed)return;const missing=data.report.filter(r=>r.status!=="fresh");status.textContent="Received "+data.rows.length+" entries; saved "+incoming.length+" matching entries. "+(missing.length?"Incomplete sources: "+missing.map(r=>r.protocol+"/"+r.network).join(", "):"All configured sources reported success.");networks()}catch(e){if(!closed)status.textContent="Import failed: "+e.message}finally{busy=false}}
 mode.onchange=networks;network.onchange=()=>{page=0;draw()};query.oninput=()=>{page=0;draw()};
 const d=api.dialog("Pi-Star Talkgroup Library",[h("p",{},"Full browser library, independent of the radio's 1,024 slots. Select All modes and All networks to store every returned entry. No radio writes."),h("label",{},"Mode ",mode),h("label",{},"Network ",network),button("Import and store all matching TGs",load,{primary:true}),status,summary,h("label",{},"Search ",query),h("div",{style:"overflow:auto;max-height:45vh"},h("table",{},h("thead",{},h("tr",{},...["Mode","Network","Type","ID","Name"].map(x=>h("th",{},x)))),body)),h("div",{},prev,pageLabel,next),button("Export saved library JSON",()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(saved,null,2)],{type:"application/json"}));const a=h("a",{href:url,download:"pistar-library.json"});a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}),button("Merge into main codeplug",()=>{const rows=selected();d.close();mergeMain(api,rows)},{primary:true}),button("Add to legacy radio codeplug (1024 max)",()=>openPiStar(api))],null,()=>{},()=>{closed=true},{cancel:"Close"});
 readLibrary().then(rows=>{if(closed||busy)return;saved=rows;status.textContent="Saved library loaded. Use Import to refresh.";networks()}).catch(e=>{if(!closed)status.textContent="Storage error: "+e.message});
}

export function openExpanded(api,incoming=[]){
 const {h,button}=api;
 const status=h("p",{role:"status"},"Loading expanded codeplug…"),summary=h("p",{}),body=h("tbody",{}),q=h("input",{type:"search",placeholder:"Search expanded contacts"}),mode=h("select",{},...["ALL","DMR","P25","NXDN"].map(m=>h("option",{value:m},m))),pageLabel=h("span",{}),prev=button("Previous",()=>{page--;draw()}),next=button("Next",()=>{page++;draw()});
 let rows=[],page=0,closed=false,busy=true;
 const draw=()=>{const list=rows.filter(r=>(mode.value==="ALL"||r.mode.toUpperCase()===mode.value)&&[r.name,r.id,r.mode,r.network].some(v=>String(v??"").toLowerCase().includes(q.value.toLowerCase())));const pages=Math.max(1,Math.ceil(list.length/100));page=Math.max(0,Math.min(page,pages-1));summary.textContent=rows.length+" / 20,000 expanded contact slots | "+["dmr","p25","nxdn"].map(m=>m.toUpperCase()+": "+rows.filter(r=>r.mode===m).length).join(" · ")+" | Matching: "+list.length;body.replaceChildren(...list.slice(page*100,page*100+100).map(r=>h("tr",{},...["number","mode","id","name","network"].map(k=>h("td",{},String(r[k]??""))))));pageLabel.textContent=" Page "+(page+1)+" of "+pages+" ";prev.disabled=page===0;next.disabled=page>=pages-1};
 const exportFile=()=>{if(busy)return;const url=URL.createObjectURL(new Blob([JSON.stringify({format:"vk2fox-expanded-contacts/1",capacity:20000,contacts:rows},null,2)],{type:"application/json"}));const a=h("a",{href:url,download:"frankenfirmware-expanded-contacts.json"});a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
 api.dialog("Expanded Codeplug – Contacts & Talkgroups",[h("p",{},"Offline expanded contact table. This is a separate development format, not a flashable radio codeplug. Write Radio still uses the legacy workspace and cannot transfer these records."),status,summary,h("label",{},"Mode ",mode),q,h("div",{style:"overflow:auto;max-height:45vh"},h("table",{},h("thead",{},h("tr",{},...["Slot","Mode","ID","Name","Network"].map(x=>h("th",{},x)))),body)),h("div",{},prev,pageLabel,next),button("Export expanded codeplug JSON",exportFile)],null,()=>{},()=>{closed=true},{cancel:"Close"});
 q.oninput=mode.onchange=()=>{page=0;draw()};
 (async()=>{try{const result=await storeExpanded(incoming);if(closed)return;rows=result.rows;status.textContent="Added "+result.added+" contacts; "+result.duplicate+" duplicate mode/ID entries; "+result.overflow+" exceed capacity; "+result.unsupported+" unsupported or invalid entries. Saved locally.";draw()}catch(e){if(!closed)status.textContent="Expanded codeplug error: "+e.message}finally{busy=false}})();
}

export async function mergeMain(api,incoming=null){
 try{
  const source=incoming??(await storeExpanded([])).rows.map(r=>({protocol:r.mode.toUpperCase(),kind:"talkgroup",address:String(r.id),name:r.name,network:r.network}));
  const m=api.model, existing=new Set(m.contacts.filter(c=>c.type==="group"&&!c.trunk).map(c=>(c.mode??"any")+":"+c.id)),used=new Set(m.contacts.map(c=>c.number));
  let slot=1,duplicates=0,overflow=0,invalid=0;
  const candidates=[];
  for(const r of source){
   const mode=String(r.protocol).toLowerCase(),id=Number(r.address),range=ID_RANGES[mode]?.group;
   if(r.kind!=="talkgroup"||!range||!modes.includes(mode)||!/^\d+$/.test(String(r.address))||!Number.isSafeInteger(id)||id<range[0]||id>range[1]){invalid++;continue}
   const key=mode+":"+id;
   if(existing.has(key)||existing.has("any:"+id)){duplicates++;continue}
   if(m.contacts.length+candidates.length>=20000){overflow++;continue}
   while(used.has(slot))slot++;if(slot>20000){overflow++;continue}
   candidates.push(newContact({number:slot,name:nameFor(r.name,id),id,mode,type:"group",timeslot:0}));used.add(slot++);existing.add(key);
  }
  if(candidates.length)api.change("Merge expanded talkgroups into main codeplug",()=>{m.contacts.push(...candidates)});
  api.show("talkgroups");
  api.say("Main codeplug: "+m.contacts.length+" contacts; "+candidates.length+" added, "+duplicates+" duplicates, "+overflow+" over capacity, "+invalid+" unsupported. Expanded radio writes and legacy exports are blocked.","info");
 }catch(e){api.say("Merge failed: "+e.message,"bad")}
}
export function mergedTalkgroups(api){
 const {h,button}=api;let page=0;
 const query=h("input",{type:"search",placeholder:"Search main codeplug talkgroups"}),mode=h("select",{},...["all","any","dmr","p25","nxdn"].map(m=>h("option",{value:m},m.toUpperCase()))),body=h("tbody",{}),summary=h("p",{}),prev=button("Previous",()=>{page--;draw()}),next=button("Next",()=>{page++;draw()});
 function draw(){const q=query.value.toLowerCase(),rows=api.model.contacts.filter(c=>c.type!=="private"&&(mode.value==="all"||(c.mode??"any")===mode.value)&&[c.name,c.id,c.number].some(x=>String(x).toLowerCase().includes(q))),pages=Math.max(1,Math.ceil(rows.length/100));page=Math.max(0,Math.min(page,pages-1));summary.textContent=api.model.contacts.length+" / 20,000 main codeplug contacts · "+rows.length+" matching talkgroups · Page "+(page+1)+"/"+pages;body.replaceChildren(...rows.slice(page*100,page*100+100).map(c=>h("tr",{},...[c.number,c.mode??"any",c.id,c.name].map(v=>h("td",{},String(v))))));prev.disabled=page===0;next.disabled=page>=pages-1}
 query.oninput=mode.onchange=()=>{page=0;draw()};draw();return h("div",{},h("p",{class:"notice"},"Expanded main codeplug: radio writes and legacy binary exports blocked. Existing channels and settings remain in this workspace. Expanded talkgroup table is read-only in this development build."),query,mode,summary,h("div",{style:"overflow:auto"},h("table",{},h("thead",{},h("tr",{},...["Slot","Mode","ID","Name"].map(x=>h("th",{},x)))),body)),prev,next)
}
