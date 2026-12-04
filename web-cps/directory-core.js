(function(root){
"use strict";
const FIELDS=["protocol","network","kind","address","name","description","module","source","hidden","favorite"];
const kinds={DMR:["private","talkgroup","gateway_command"],P25:["private","talkgroup","gateway_command"],NXDN:["private","talkgroup","gateway_command"],DSTAR:["private","reflector"],YSF:["room"],M17:["private","reflector"]};
function parseCSV(text){
 text=text.replace(/^\uFEFF/,""); let rows=[],row=[],cell="",quoted=false,closed=false;
 function push(){row.push(cell);cell="";closed=false}
 function end(){push();if(row.some(v=>v!==""))rows.push(row);row=[]}
 for(let i=0;i<text.length;i++){let c=text[i];if(quoted){if(c==='"'){if(text[i+1]==='"'){cell+='"';i++}else{quoted=false;closed=true}}else cell+=c}
 else if(c===','){push()}else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;end()}else if(c==='"'&&!cell&&!closed){quoted=true}else{if(closed||c==='"')throw Error("Malformed CSV");cell+=c}}
 if(quoted)throw Error("Unclosed CSV quote");if(cell||row.length||closed)end();if(!rows.length)return [];
 let header=rows.shift();if(new Set(header).size!==header.length||!FIELDS.slice(0,5).every(f=>header.includes(f)))throw Error("Missing or duplicate CSV columns");
 return rows.map((r,i)=>{if(r.length!==header.length)throw Error("Wrong column count in row "+(i+2));return Object.fromEntries(FIELDS.map(f=>[f,header.includes(f)?r[header.indexOf(f)]:""]))})
}
function csv(rows){return [FIELDS,...rows.map(r=>FIELDS.map(f=>r[f]??""))].map(row=>row.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(",")).join("\r\n")+"\r\n"}
function key(r){return JSON.stringify(["protocol","network","kind","address","module"].map(f=>r[f]||""))}
function normalize(r,partial=false){let a=Object.fromEntries(FIELDS.map(f=>[f,String(r[f]??"").trim()]));a.protocol=a.protocol.toUpperCase();a.kind=a.kind.toLowerCase();a.module=a.module.toUpperCase();
 if(!Object.hasOwn(kinds,a.protocol)||!kinds[a.protocol].includes(a.kind)||!a.network||!a.address)throw Error("Invalid protocol, type, network or address");
 if(a.network.length>64||a.address.length>64||a.name.length>96||a.description.length>256)throw Error("Field too long");
 if(["DMR","P25","NXDN"].includes(a.protocol)){let max=a.protocol==="DMR"||a.protocol==="P25"&&a.kind==="private"?16777215:65535;if(!/^\d+$/.test(a.address)||+a.address<1||+a.address>max)throw Error("Numeric address outside supported range");a.address=String(+a.address);if(a.module)throw Error("Numeric destination cannot have a module")}
 else if(a.protocol==="YSF"){a.address=a.address.toUpperCase();if(!/^(?:\d{5}|FCS\d{5})$/.test(a.address)||a.module)throw Error("Invalid YSF/FCS room")}
 else {a.address=a.address.toUpperCase();if(a.kind==="reflector"){if(!(a.protocol==="DSTAR"?/^(?:REF|XRF|DCS|XLX)[A-Z0-9]{3}$/:/^M17-[A-Z0-9]{3}$/).test(a.address))throw Error("Invalid reflector address")}else if(!/^[A-Z0-9][A-Z0-9 /-]{0,8}$/.test(a.address))throw Error("Invalid callsign");if(a.module&&!/^[A-Z]$/.test(a.module))throw Error("Invalid module")}
 for(let f of ["hidden","favorite"])if(!["","0","1"].includes(a[f]))throw Error("Invalid "+f);
 if(!partial&&!a.name)throw Error("Name required");return a}
function merge(defaults,custom,includeHidden=false){let map=new Map(defaults.map(r=>[key(r),{...r}]));for(let r of custom){let k=key(r),b=map.get(k)||{};for(let f of FIELDS)if(r[f]!=="")b[f]=r[f];b.source="custom";map.set(k,b)}return [...map.values()].filter(r=>includeHidden||r.hidden!=="1").sort((a,b)=>(a.name||a.address).localeCompare(b.name||b.address))}
const api={FIELDS,kinds,parseCSV,csv,key,normalize,merge};if(typeof module!=="undefined")module.exports=api;else root.DirectoryCore=api;
})(globalThis);