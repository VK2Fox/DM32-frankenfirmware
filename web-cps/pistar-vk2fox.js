// VK2FOX Pi-Star import, adapted for the upstream RadioWorks editor.
import { LIMITS } from "../codeplug/records.js";
import { newContact } from "../codeplug/model.js";
import { ID_RANGES } from "../codeplug/contactmodes.js";
import { newFolder, FOLDERS_MAX } from "../codeplug/contactfolders.js";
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
 },()=>{closed=true});
 load();
}
