// Multimode workspace: configuration only, never an RF or legacy binary encoder.
export const MODES=[
{id:"fm",label:"FM",status:"native",fields:["rxHz","txHz","rxTone","txTone"]},
{id:"dmr",label:"DMR",status:"native",fields:["rxHz","txHz","id","colorCode","timeslot"]},
{id:"dmr-t3",label:"DMR Tier III",status:"upstream",fields:["system","id"]},
{id:"p25",label:"P25",status:"upstream",fields:["rxHz","txHz","id","nac"]},
{id:"p25-trunk",label:"P25 trunking",status:"upstream",fields:["system","id"]},
{id:"nxdn",label:"NXDN",status:"upstream",fields:["rxHz","txHz","id","ran"]},
{id:"dstar",label:"D-STAR",status:"development",fields:["rxHz","txHz","mycall","urcall","rpt1","rpt2","reflector","module"]},
{id:"ysf",label:"YSF",status:"development",fields:["rxHz","txHz","callsign","room"]},
{id:"m17",label:"M17",status:"development",fields:["rxHz","txHz","source","destination","can"]}];
const byId=id=>MODES.find(m=>m.id===id);
export function fresh(){return {format:"vk2fox-multimode/1",enabled:MODES.filter(m=>m.status!=="development").map(m=>m.id),records:[]}}
export function validate(p){
 if(p?.format!=="vk2fox-multimode/1"||!Array.isArray(p.enabled)||!Array.isArray(p.records)||p.records.length>20000)throw Error("Invalid multimode project");
 if(new Set(p.enabled).size!==p.enabled.length||p.enabled.some(id=>!byId(id)))throw Error("Invalid mode selection");
 const seen=new Set();
 for(const r of p.records){
  const m=byId(r.mode);if(!m||typeof r.key!=="string"||seen.has(r.key)||typeof r.name!=="string"||!r.name.trim()||r.name.length>64||!r.fields||typeof r.fields!=="object"||Array.isArray(r.fields))throw Error("Invalid or duplicate mode record");seen.add(r.key);
  for(const [k,v] of Object.entries(r.fields)){if(!m.fields.includes(k)||typeof v!=="string"||v.length>100)throw Error("Invalid field: "+k);
   if(k.endsWith("Hz")&&v&&(!/^\d+$/.test(v)||Number(v)<=0||Number(v)>=1e9))throw Error("Frequency must be in Hz");
   if(k==="module"&&v&&!/^[A-Z]$/.test(v))throw Error("Module must be A–Z");
   if(["mycall","urcall","rpt1","rpt2"].includes(k)&&v&&!/^[A-Z0-9 /]{1,8}$/.test(v))throw Error("D-STAR callsign field must be 1–8 uppercase characters");
   if(k==="can"&&v&&(!/^\d+$/.test(v)||Number(v)>15))throw Error("M17 CAN must be 0–15");
  }
 }
 return p
}
export function toggle(p,id,on){if(!byId(id))throw Error("Unknown mode");return validate({...p,enabled:on?[...new Set([...p.enabled,id])]:p.enabled.filter(x=>x!==id)})}
export function visible(p){return p.records.filter(r=>p.enabled.includes(r.mode))}
export function upsert(p,r){return validate({...p,records:[...p.records.filter(x=>x.key!==r.key),r]})}
export function importTargets(p,rows){
 let next=p;const seen=new Set(p.records.map(r=>r.key));let added=0;
 for(const r of rows){const mode=String(r.protocol).toLowerCase().replace(/-/g,"");if(!["dstar","ysf","m17"].includes(mode))continue;const address=String(r.address??"").slice(0,100);if(!address)continue;
 const key="directory:"+JSON.stringify([mode,r.network,r.kind,address,r.module??""]);if(seen.has(key))continue;seen.add(key);
 const fields=mode==="dstar"?{reflector:address,...(/^[A-Z]$/.test(r.module??"")?{module:r.module}:{})}:mode==="ysf"?{room:address}:{destination:address};
 if(next.records.length>=20000)break;
 next=upsert(next,{key,mode,name:String(r.name||address).slice(0,64),fields});added++;
 }return {project:next,added}
}
