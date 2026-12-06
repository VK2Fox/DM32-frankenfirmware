import {sample,main,categories,contacts,importProject} from "./simulator-model.js";
const $=id=>document.getElementById(id),el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e};
let rows=sample.slice(),future=false,ready=true,powered=true,stack=[{page:"Home",i:0}],query="",chosen=sample[1],channel="AUSTRALIA",zone="Australia",toast="",tx=false;
const page=()=>stack.at(-1);
const contactPages={"Contacts":["dmr","all"],"Private contacts":["dmr","private"],"DMR talkgroups":["dmr","group"],"P25 talkgroups":["p25","group"],"NXDN talkgroups":["nxdn","group"]};
const lists={"Messages":["Inbox","Compose"],"Recent":["No calls heard yet"],"Zones":["Australia","Local repeaters","Simplex"],"Channels":["AUSTRALIA","LOCAL REPEATER","SIMPLEX"],"Tools":["Scan","Position","Hotspot","Diagnostics"],"Settings":["Advanced"],"Advanced":["DMR ID and name","About","Codeplug","Diagnostics","Factory reset"],"RX group lists":["Australia RX group"],"Caller ID lookup":["Demo ID database — no private data"],"D-STAR reflectors":["Future network directory"],"YSF rooms":["Future network directory"],"M17 reflectors":["Future network directory"]};
function items(){
 const p=page().page;
 if(p==="Menu")return main.map(name=>({name}));
 if(p==="Contacts"&&future)return categories.map(name=>({name}));
 if(contactPages[p]){const [mode,type]=contactPages[p];return contacts(rows,ready,mode,type,query).map(c=>({name:c.name,value:String(c.id),c}))}
 if(p==="Contact details")return [{name:chosen.name,value:String(chosen.id)},{name:"Mode",value:chosen.mode.toUpperCase()},{name:"Slot",value:String(chosen.number)},{name:chosen.mode==="dmr"?"Select talkgroup":"Preview only"}];
 return (lists[p]||[]).map(name=>({name}));
}
function push(p){stack.push({page:p,i:0});query="";$("search").value="";draw()}
function back(){if(stack.length>1)stack.pop();query="";$("search").value="";draw()}
function message(t){toast=t;draw()}
function select(i=page().i){
 const p=page().page,a=items()[i];if(p==="Home"){push("Menu");return}if(!a)return;
 if(a.c){chosen=a.c;if(future)push("Contact details");else{stack=[{page:"Home",i:0}];message("Selected TG "+chosen.id)}return}
 if(p==="Contact details"){if(i===3){if(chosen.mode!=="dmr"){message("Preview only — mode not integrated");return}stack=[{page:"Home",i:0}];message("Selected TG "+chosen.id)}return}
 if(p==="Zones"){zone=a.name;stack=[{page:"Home",i:0}];draw();return}
 if(p==="Channels"){channel=a.name;stack=[{page:"Home",i:0}];draw();return}
 if(p==="Menu"||p==="Settings"||(p==="Contacts"&&future)||p==="Advanced"){if(a.name==="Factory reset"){message("Reset is disabled in simulator");return}push(a.name);return}
 message("Preview only — no radio operation");
}
function key(k){
 if(k==="power"){powered=!powered;draw();return}if(!powered)return;
 if(k==="home"){stack=[{page:"Home",i:0}];query="";draw();return}
 if(k==="back"){if(query){query=query.slice(0,-1);page().i=0;$("search").value=query;draw()}else back();return}
 if(k==="ok"){select();return}
 if(k==="up"||k==="down"){let n=items().length;if(n)page().i=(page().i+(k==="up"?-1:1)+n)%n;draw();return}
 if(k==="context"){if(contactPages[page().page]&&items()[page().i]?.c){chosen=items()[page().i].c;push("Contact details")}else message("Context menu preview");return}
 if(k==="ptt"){tx=true;draw();setTimeout(()=>{tx=false;draw()},700);return}
 if(/^\d$/.test(k)){if(contactPages[page().page]&&!(future&&page().page==="Contacts")){query+=k;page().i=0;$("search").value=query;draw()}else if(page().page==="Menu"&&Number(k)>0)select(Number(k)-1)}
}
function draw(){
 const p=page().page,screen=$("screen"),lcd=$("lcd");lcd.classList.toggle("current",!future);
 $("status").replaceChildren(el("span",powered?(tx?"TX SIM":"DMR ▂▄▆"):""),el("span",powered?"▰  85%":""));
 $("soft").replaceChildren(el("span",powered?(p==="Home"?"MENU":"OK / SELECT"):""),el("span",powered?(p==="Home"?"CONTACTS":"BACK"):""));
 screen.replaceChildren();$("breadcrumb").textContent=stack.map(x=>x.page).join(" › ");
 if(!powered){screen.style.background="#090909";return}screen.style.background="";
 if(p==="Home"){
  screen.append(el("div","ZONE • "+zone,"home-zone"));
  const c=el("div","","channel");c.append(el("div","CH 001"),el("strong",channel),el("small","TG "+chosen.id+" · TS 2 · CC 1"));screen.append(c);
  for(const [l,v] of [["RX","438.50000"],["TX","433.50000"]]){const f=el("div","","freq");f.append(el("small",l),el("span",v));screen.append(f)}
  screen.append(el("div",tx?"SIMULATED PTT — NO RF":toast||"Last heard: —","footnote"));
 }else{
  screen.append(el("div",p,"screen-title"));
  if(p==="About"||p==="Codeplug"){
   const lines=p==="About"?["VK2FOX Frankenfirmware",future?"Proposed interface":"v0.0.4-alpha model","Based on RadioFoundry","DM32UV • simulator"]:["Channels: 1,024","Contact slots: "+(ready?"20,000":"1,024"),"Ext header: "+(ready?"FFCT v1":"not initialized"),"Mapped mode: DMR","Demo records: "+contacts(rows,ready).length];
   lines.forEach(x=>screen.append(el("div",x,"line")));
  }else{
   const a=items();page().i=Math.max(0,Math.min(page().i,a.length-1));const start=Math.max(0,Math.min(page().i-3,a.length-7));
   if(!a.length)screen.append(el("div","No matches","line"));
   a.slice(start,start+7).forEach((x,j)=>{const i=start+j,r=el("div","","row"+(i===page().i?" selected":""));r.append(el("span",x.name),el("small",x.value||"›"));r.onclick=()=>{page().i=i;select(i)};screen.append(r)});
   screen.append(el("div",toast||((query?"Find: "+query+" · ":"")+a.length+" items"),"footnote"));
  }
 }
 const tree=$("tree");tree.replaceChildren();for(const name of (p==="Contacts"&&future?categories:main)){const b=el("button",name,"tree-row");b.onclick=()=>{stack=[{page:"Home",i:0},{page:"Menu",i:0}];if(categories.includes(name))stack.push({page:"Contacts",i:0});push(name)};tree.append(b)}
 toast="";
}
for(const k of ["1","2","3","4","5","6","7","8","9","*","0","#"]){const b=el("button",k);b.dataset.key=k==="#"?"context":k;$("digits").append(b)}
document.querySelectorAll("[data-key]").forEach(b=>b.addEventListener("click",()=>key(b.dataset.key)));
$("layout").onchange=()=>{future=$("layout").value==="future";stack=[{page:"Home",i:0}];query="";draw()};
$("storage").onchange=()=>{ready=$("storage").value==="ready";page().i=0;draw()};
$("reset").onclick=()=>{rows=sample.slice();chosen=sample[1];channel="AUSTRALIA";zone="Australia";powered=true;query="";$("search").value="";$("importStatus").textContent="";stack=[{page:"Home",i:0}];draw()};
$("search").oninput=()=>{query=$("search").value;if(!contactPages[page().page]||(future&&page().page==="Contacts")){stack=[{page:"Home",i:0},{page:"Menu",i:0},{page:"Contacts",i:0}];if(future)stack.push({page:"DMR talkgroups",i:0})}page().i=0;draw()};
$("file").onchange=async()=>{try{const f=$("file").files[0];if(!f)return;if(f.size>80*1024*1024)throw Error("Project exceeds local simulator size limit");const extra=importProject(JSON.parse(await f.text()));rows=[...sample.filter(c=>c.number<=1024),...extra];$("importStatus").textContent="Loaded "+extra.length+" extension records locally. Legacy records remain synthetic; base binary is not decoded.";ready=true;$("storage").value="ready";draw()}catch(e){$("importStatus").textContent=e.message}};
document.addEventListener("keydown",e=>{if(e.target.closest("input,select,textarea,button"))return;const k={ArrowUp:"up",ArrowDown:"down",Enter:"ok",Escape:"back",Home:"home","#":"context"}[e.key]||(/^\d$/.test(e.key)?e.key:null);if(k){e.preventDefault();key(k)}});
draw();
