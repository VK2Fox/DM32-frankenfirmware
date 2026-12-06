// Pure simulator navigation and synthetic data; no device APIs.
export const sample=[
{number:1,name:"Worldwide",id:91,mode:"dmr",type:"group"},
{number:2,name:"Australia",id:505,mode:"dmr",type:"group"},
{number:3,name:"VK2FOX",id:5050123,mode:"dmr",type:"private"},
{number:1024,name:"Legacy boundary",id:5051,mode:"dmr",type:"group"},
{number:1025,name:"Extended NSW",id:50510,mode:"dmr",type:"group"},
{number:1026,name:"P25 example",id:101,mode:"p25",type:"group"},
{number:1027,name:"NXDN example",id:202,mode:"nxdn",type:"group"},
{number:20000,name:"Final slot test",id:9990,mode:"dmr",type:"group"}];
export const main=["Contacts","Messages","Recent","Zones","Channels","Tools","Settings"];
export const categories=["Private contacts","DMR talkgroups","P25 talkgroups","NXDN talkgroups","D-STAR reflectors","YSF rooms","M17 reflectors","RX group lists","Caller ID lookup"];
export function contacts(rows,ready,mode="dmr",type="all",query=""){
 const q=String(query).toLowerCase();
 return rows.filter(c=>c.number<=(ready?20000:1024)&&c.mode===mode&&(type==="all"||c.type===type)&&[c.name,c.id,c.number].some(v=>String(v).toLowerCase().includes(q))).sort((a,b)=>a.number-b.number);
}
export function importProject(d){
 if(d?.format!=="vk2fox-project/1"||!Array.isArray(d.extra)||d.extra.length>18976)throw Error("Expected a saved expanded CPS project");
 const seen=new Set();
 return d.extra.map(c=>{
  if(!Number.isInteger(c.number)||c.number<1025||c.number>20000||seen.has(c.number)||!["dmr","p25","nxdn"].includes(c.mode)||c.type!=="group"||!Number.isInteger(c.id)||c.id<1||c.id>(c.mode==="dmr"?16777215:65535)||typeof c.name!=="string"||c.name.length>16)throw Error("Invalid or duplicate extension slot");
  seen.add(c.number);return {number:c.number,name:c.name,id:c.id,mode:c.mode,type:c.type};
 });
}
