"use strict";
const D=DirectoryCore,$=id=>document.getElementById(id),store="franken-directory-custom-v1";
let defaults=[],custom=[],tab="All",page=0,editing=null,storageOK=true;
try{custom=JSON.parse(localStorage.getItem(store)||"[]").map(r=>D.normalize(r,true))}catch(e){storageOK=false;$("status").textContent="Local storage unavailable or invalid; export custom changes manually."}
function status(s){$("status").textContent=s+(storageOK?"":" • Browser persistence unavailable; export custom CSV.")}
function save(){try{localStorage.setItem(store,JSON.stringify(custom));storageOK=true}catch(e){storageOK=false}render()}
function put(r){let k=D.key(r);custom=custom.filter(x=>D.key(x)!==k);custom.push(r);save()}
function download(name,rows){let url=URL.createObjectURL(new Blob([D.csv(rows)],{type:"text/csv;charset=utf-8"}));let a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
function button(s,fn){let b=document.createElement("button");b.textContent=s;b.type="button";b.onclick=fn;return b}
const tabs=["All","Contacts","DMR TG","P25 TG","NXDN TG","D-STAR REF","YSF Rooms","M17","Gateway commands"];
function category(r){if(r.kind==="private")return "Contacts";if(r.kind==="gateway_command")return "Gateway commands";return {DMR:"DMR TG",P25:"P25 TG",NXDN:"NXDN TG",DSTAR:"D-STAR REF",YSF:"YSF Rooms",M17:"M17"}[r.protocol]}
function render(){let all=D.merge(defaults,custom,true), scoped=all.filter(r=>tab==="All"||category(r)===tab);let n=$("network"),old=n.value;n.replaceChildren(new Option("All networks",""));for(let v of [...new Set(scoped.map(r=>r.network))].sort())n.add(new Option(v,v));n.value=[...n.options].some(o=>o.value===old)?old:"";
 let q=$("search").value.toLowerCase();let rows=scoped.filter(r=>(!n.value||r.network===n.value)&&(!$("favorites").checked||r.favorite==="1")&&($("showHidden").checked||r.hidden!=="1")&&(!q||[r.name,r.address,r.description,r.network].some(v=>(v||"").toLowerCase().includes(q))));
 let pages=Math.max(1,Math.ceil(rows.length/50));page=Math.min(page,pages-1);$("count").textContent=rows.length+" matching destinations • "+all.length+" total • "+custom.length+" custom overrides";$("page").textContent=(page+1)+" / "+pages;$("prev").disabled=page===0;$("next").disabled=page>=pages-1;
 $("rows").replaceChildren();for(let r of rows.slice(page*50,page*50+50)){let tr=document.createElement("tr");if(r.hidden==="1")tr.className="hidden";for(let f of ["protocol","network","kind","address","module","name"]){let td=document.createElement("td");td.textContent=r[f]||"";tr.append(td)}let td=document.createElement("td");td.append(button("Edit",()=>edit(r)),button(r.favorite==="1"?"Unstar":"Star",()=>put({...r,favorite:r.favorite==="1"?"0":"1"})),button(r.hidden==="1"?"Unhide":"Hide",()=>put({...r,hidden:r.hidden==="1"?"0":"1"})),button("Reset",()=>{custom=custom.filter(x=>D.key(x)!==D.key(r));save()}));tr.append(td);$("rows").append(tr)}
 for(let b of $("tabs").children)b.classList.toggle("active",b.textContent===tab)}
for(let t of tabs)$("tabs").append(button(t,()=>{tab=t;page=0;$("network").value="";render()}));
function kinds(){let k=$("kind");k.replaceChildren(...D.kinds[$("protocol").value].map(v=>new Option(v,v)))}
function lock(v){for(let f of ["protocol","network","kind","address","module"])$("editor").elements[f].disabled=v}
function edit(r){let e=$("editor").elements;lock(false);e.protocol.value=r.protocol;kinds();for(let f of ["network","kind","address","module","name","description"])e[f].value=r[f]||"";e.favorite.checked=r.favorite==="1";editing=r;lock(true);$("editor").scrollIntoView({block:"center"})}
function reset(){editing=null;lock(false);$("editor").reset();kinds()}
$("protocol").onchange=kinds;$("reset").onclick=reset;
$("editor").onsubmit=e=>{e.preventDefault();try{let el=e.target.elements,r={};for(let f of ["protocol","network","kind","address","module","name","description"])r[f]=el[f].value;r.favorite=el.favorite.checked?"1":"0";r.hidden=editing?.hidden||"0";r.source="custom";put(D.normalize(r));reset();status("Custom entry saved.")}catch(err){status(err.message)}};
for(let id of ["network","search","favorites","showHidden"])$(id).oninput=()=>{page=0;render()};$("prev").onclick=()=>{page--;render()};$("next").onclick=()=>{page++;render()};
for(let id of ["defaults","custom"])$(id).onchange=async e=>{let f=e.target.files[0];if(!f)return;try{if(f.size>32*1024*1024)throw Error("CSV exceeds 32 MiB browser limit");let rows=D.parseCSV(await f.text()).map(r=>D.normalize(r,id==="custom"));if(id==="defaults")defaults=rows;else{let map=new Map(custom.map(r=>[D.key(r),r]));for(let r of rows)map.set(D.key(r),r);custom=[...map.values()];save()}page=0;render();status("Loaded "+rows.length+" "+id+" entries.")}catch(err){status("Import rejected: "+err.message)}finally{e.target.value=""}};
$("exportCustom").onclick=()=>download("custom.csv",custom);$("exportMerged").onclick=()=>download("directory.csv",D.merge(defaults,custom));$("clearCustom").onclick=()=>{if(confirm("Remove all local custom overrides? Export a backup first.")){custom=[];save();status("Custom changes cleared.")}};
kinds();render();
let loading=false,manualRevision=0;
$("defaults").addEventListener("change",()=>{manualRevision++});
async function autoDefaults(){
 if(loading)return;loading=true;const rev=manualRevision;$("refreshDefaults").disabled=true;status("Loading Pi-Star listings...");
 try {
  const response=await fetch("/api/directory",{cache:"no-cache"});
  if(!response.ok)throw Error("Directory service returned "+response.status);
  const data=await response.json();if(!Array.isArray(data.rows)||!Array.isArray(data.report))throw Error("Invalid directory response");
  let rows=[],invalid=0;for(const r of data.rows){try{rows.push(D.normalize(r))}catch(e){invalid++}}
  if(!rows.length)throw Error("No usable listings returned");
  if(rev!==manualRevision)return;
  defaults=rows;page=0;render();
  const failed=data.report.filter(r=>r.status!=="fresh").map(r=>r.network+" ("+r.status+")");
  status("Loaded "+rows.length+" listings automatically."+ (invalid?" "+invalid+" invalid records skipped.":"")+(failed.length?" Unavailable or cached: "+failed.join(", "):""));
 }catch(e){status("Automatic directory load failed: "+e.message+". Existing entries retained; CSV import remains available.")}
 finally{loading=false;$("refreshDefaults").disabled=false}
}
$("refreshDefaults").onclick=autoDefaults;autoDefaults();
