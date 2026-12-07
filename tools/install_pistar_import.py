import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1])
p=root/"static/js/editor/app.js"
s=p.read_text(encoding="utf-8")
marker='import { openRrImport } from "./rrpart.js";'
assert s.count(marker)==1
s=s.replace(marker,marker+'\nimport { openPiStar, openLibrary, openExpanded, mergeMain, mergedTalkgroups } from "./pistar-vk2fox.js";')
marker='button(t("editor.w2c.import_tg"), () => openRrImport(api()), { quiet: true })) : null;'
assert s.count(marker)==1
s=s.replace(marker,'button(t("editor.w2c.import_tg"), () => openRrImport(api()), { quiet: true }), button("Auto import Pi-Star TGs", () => openLibrary(api()), { primary: true }), button("Add TGs to radio codeplug", () => openPiStar(api()))) : null;')
marker='button(t("editor.undo"), undo, { disabled: !S.history.canUndo, quiet: true }),'
assert s.count(marker)==1
s=s.replace(marker,'button("Pi-Star Library", () => openLibrary(api()), { primary: true }), button("Merge saved expanded TGs", () => mergeMain(api())), button("Save expanded project", () => saveExpandedProject()),\n\t\t\t'+marker)
# Main model overlay. Never encode expanded records with the legacy binary encoder.
def patch(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError("Upstream marker mismatch: "+old)
 s=s.replace(old,new,1)
patch('function saveFile(kind) {','''function saveFile(kind) {
 if (expandedActive()) return say("Expanded codeplug: legacy binary export blocked. Use Save expanded project.", "bad");''')
patch('function writeRadio() {','''function writeRadio() {
 if (expandedActive()) return say("Expanded codeplug requires matching firmware and transfer protocol. Radio write blocked.", "bad");''')
patch('function draftSoon() {','''function expandedActive(){return S.model.contacts.length>1024 || S.model.contacts.some(c=>c.number>1024);}
function expandedDraft(){
 const m=S.model; numberAll(m); const extra=m.contacts.filter(c=>c.number>1024);
 if(!expandedActive())return {bytes:saveBytes(encode(m)),extra:[]};
 if(m.contacts.some(c=>!Number.isInteger(c.number)||c.number<1||c.number>20000))throw Error("Invalid expanded slot");
 const keep=m.contacts.filter(c=>c.number<=1024),removed=new Set(extra);
 if([...m.channels,...(m.vfo||[])].some(c=>c&&(removed.has(c.contact)||Number(c.contact?.number??c.contact)>1024))||m.rxLists.some(l=>l.contacts.some(c=>(removed.has(c)||Number(c?.number??c)>1024))))throw Error("Expanded references not supported");
 if(extra.some(c=>c.trunk||c.folder||c.zone||c.type!=="group"))throw Error("Expanded folder/system/private records cannot yet be saved in the project format");
 return {bytes:saveBytes(encode({...m,contacts:keep})),extra:extra.map(c=>({number:c.number,id:c.id,name:c.name,mode:c.mode??"any",type:c.type,timeslot:c.timeslot}))};
}
function saveExpandedProject(){
 try {const d=expandedDraft();download("frankenfirmware-project.json",new TextEncoder().encode(JSON.stringify({format:"vk2fox-project/1",base:Array.from(d.bytes),extra:d.extra})));}catch(e){say(e.message,"bad")}
}
function draftSoon() {''')
patch('bytes: saveBytes(encode(S.model)), name: S.fileName','...expandedDraft(), name: S.fileName')
patch('load(decode(imageFrom(draft.bytes)), draft.name || "codeplug");','const restored=decode(imageFrom(draft.bytes)); if(Array.isArray(draft.extra)) restored.contacts.push(...draft.extra); load(restored, draft.name || "codeplug");')
patch('async function openPicked(name, bytes) {','''async function openPicked(name, bytes) {
 if(name.endsWith(".json")){
  try{
   const d=JSON.parse(new TextDecoder().decode(bytes));
   if(d.format!=="vk2fox-project/1"||!Array.isArray(d.base)||!Array.isArray(d.extra)||d.extra.length>18976||!d.extra.every(c=>Number.isInteger(c.number)&&c.number>1024&&c.number<=20000&&Number.isInteger(c.id)&&c.id>0&&c.id<=16777215&&["dmr","p25","nxdn","any"].includes(c.mode)&&c.type==="group"&&typeof c.name==="string"&&c.name.length<=16)||new Set(d.extra.map(c=>c.number)).size!==d.extra.length)throw Error("Invalid expanded project");
   const model=decode(imageFrom(Uint8Array.from(d.base)));model.contacts.push(...d.extra);load(model,name);show("talkgroups");return;
  }catch(e){return say("Project open failed: "+e.message,"bad")}
 }
''')
# Extend file picker without modifying legacy transport.
s=s.replace('accept: ".bin,.zip,.yaml,.yml,.csv,.txt"','accept: ".bin,.zip,.yaml,.yml,.csv,.txt,.json"')
patch('encode: () => encode(S.model),','encode: () => { if(expandedActive())throw Error("Use Save expanded project; legacy export cannot preserve expanded records."); return encode(S.model); },')
# Native table controls use an independent editable contact limit.
s=s.replace("LIMITS.contacts","20000")
p.write_text(s,encoding="utf-8")
model=p.parent.parent/"codeplug/model.js"
m=model.read_text()
assert m.count("assignNumbers(m.contacts, LIMITS.contacts);")==1
m=m.replace("assignNumbers(m.contacts, LIMITS.contacts);","assignNumbers(m.contacts, 20000);")
assert m.count('["contacts", LIMITS.contacts]')==1
m=m.replace('["contacts", LIMITS.contacts]','["contacts", 20000]')
assert m.count("export function encode(m) {")==1
m=m.replace("export function encode(m) {","export function encode(m) {\n if(m.contacts.length>1024||m.contacts.some(c=>c.number>1024))throw Error(\"Expanded contacts must use the project encoder; legacy binary export refused.\");")
model.write_text(m)
for name in ("kpg.js","columns.js"):
 q=p.parent/name
 if q.exists():q.write_text(q.read_text().replace("LIMITS.contacts","20000"))

shutil.copy2(pathlib.Path(__file__).resolve().parents[1]/"web-cps/pistar-vk2fox.js",p.parent/"pistar-vk2fox.js")
shutil.copy2(pathlib.Path(__file__).resolve().parents[1]/"web-cps/pistar-library.js",p.parent/"pistar-library.js")
