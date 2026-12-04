// Independent browser library; never encoded into the legacy radio image.
export const identity=r=>JSON.stringify([r.protocol,r.network,r.kind,r.address,r.module||""]);
export function mergeLibrary(old, incoming){
 const map=new Map(old.map(r=>[identity(r),r]));
 for(const r of incoming)if(r&&typeof r.protocol==="string"&&typeof r.network==="string"&&typeof r.address==="string"&&typeof r.kind==="string")map.set(identity(r),r);
 return [...map.values()];
}
export function filterLibrary(rows,mode="",network="",query=""){
 const q=query.trim().toLowerCase();
 return rows.filter(r=>(!mode||r.protocol===mode)&&(!network||r.network===network)&&(!q||[r.name,r.address,r.network,r.description].some(x=>String(x??"").toLowerCase().includes(q))));
}
export function totals(rows){const out={};for(const r of rows)out[r.protocol]=(out[r.protocol]||0)+1;return out}
export function openStore(){return new Promise((resolve,reject)=>{const req=indexedDB.open("vk2fox-pistar-library",1);req.onupgradeneeded=()=>req.result.createObjectStore("library");req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error)})}
export async function readLibrary(){const db=await openStore();try{return await new Promise((resolve,reject)=>{const req=db.transaction("library").objectStore("library").get("rows");req.onsuccess=()=>resolve(req.result||[]);req.onerror=()=>reject(req.error)})}finally{db.close()}}
export async function storeLibrary(rows){const db=await openStore();try{return await new Promise((resolve,reject)=>{const tx=db.transaction("library","readwrite"),store=tx.objectStore("library"),req=store.get("rows");let merged;req.onsuccess=()=>{merged=mergeLibrary(req.result||[],rows);store.put(merged,"rows")};tx.oncomplete=()=>resolve(merged);tx.onabort=tx.onerror=()=>reject(tx.error||Error("Library storage failed"))})}finally{db.close()}}
