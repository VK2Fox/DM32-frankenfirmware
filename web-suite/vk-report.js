// SPDX-License-Identifier: MIT
// VK2FOX reporting overlay; original RadioFoundry diagnostics retained locally.
import * as diag from "./diag.js";
import {h,t,button,download,stopBars} from "./flasher/dom.js";
import {zip} from "./flasher/zip.js";
const ISSUES="https://github.com/VK2Fox/DM32-frankenfirmware/issues/new";
export const REPORTING=false;
export const reportingActive=()=>false;
let toolName="web",contextFn=()=>({}),adapterNow=null;
export async function initReporting({tool,context}){
 toolName=tool||"web";contextFn=context||(()=>({}));
 diag.configure({tool:toolName,context:contextFn});
 addEventListener("error",ev=>diag.error("uncaught",ev.error||Error(ev.message||"script error")));
 addEventListener("unhandledrejection",ev=>diag.error("unhandled",ev.reason));
}
export function setAdapter(a){adapterNow=a||null}
export function scrubEvent(ev){return ev}
export function captureOptions(){return {}}
export function helpLinks(){return h("a",{href:"https://github.com/VK2Fox/DM32-frankenfirmware/issues",target:"_blank",rel:"noopener"},"VK2FOX GitHub Issues")}
export function reportButton({quiet=true}={}){return button("Report to VK2FOX",()=>reportDialog(),{quiet})}
export function reportLine(){return h("p",{class:"report-line small"},"Report problems to VK2FOX. ",reportButton()," ",helpLinks())}
export function reportedLine(rec=diag.currentError()){return rec?.expected?null:reportLine()}
export function errorNotice(text,{next=null,retry=null,rec=diag.currentError()}={}){
 stopBars();const el=h("div",{class:"notice bad"},h("p",{},text),next?h("p",{},next):null,retry?button(t("report.try_again"),()=>{el.remove();retry()},{primary:true}):null,reportedLine(rec));return el;
}
function clean(x){return diag.scrub(String(x??"")).slice(0,300)}
function metadata(){
 const c=contextFn()||{},f=c.firmware||{},now=c.now||{},last=diag.currentError();
 return {tool:clean(toolName),board:clean(c.board||c.radio||now.board),task:clean(c.task),step:clean(c.step),firmware:clean(f.version),build:clean(f.git),currentFirmware:clean(now.version),errorStage:clean(last?.stage),adapterChip:clean(adapterNow?.chip),practice:!!c.sim};
}
export function reportDialog(){
 const d=h("dialog",{class:"confirm report-dialog"}),desc=h("textarea",{rows:5, maxlength:2000,placeholder:"Describe the problem and steps to reproduce it"}),include=h("input",{type:"checkbox",checked:false}),preview=h("textarea",{rows:9,readOnly:true}),status=h("p",{role:"status"});
 function body(){const m=metadata();return "## Problem\n"+desc.value.trim()+"\n\n## Diagnostic information\n"+Object.entries(m).map(([k,v])=>"- "+k+": "+v).join("\n")+(include.checked?"\n\n## Reviewed local diagnostic trail\n"+diag.trail(12).map(clean).join("\n").slice(0,1800):"")+"\n\n## Expected behaviour\n\n## Steps to reproduce\n";}
 function update(){preview.value=body()}
 desc.oninput=include.onchange=update;update();
 d.append(h("h2",{},"Report to VK2FOX GitHub"),h("p",{},"GitHub issues are public. Review the report before submitting. No radio backups, codeplug files, firmware dumps or email addresses are uploaded. Automatic telemetry is disabled."),desc,h("label",{},include," Include scrubbed recent diagnostic trail (optional)"),h("p",{},"Review report:"),preview,status,h("div",{class:"confirm-actions"},button("Close",()=>d.close()),button("Download report",()=>download("vk2fox-diagnostic-report.txt",new TextEncoder().encode(body()),"text/plain")),button("Open GitHub issue",()=>{
 const text=body();const url=new URL(ISSUES);url.searchParams.set("title","["+toolName+"] Firmware / CPS problem");url.searchParams.set("body",text);
 if(url.href.length>7500){status.textContent="Report is too long for a prefilled link. Download the report and paste reviewed text into GitHub Issues.";return}
 window.open(url.href,"_blank","noopener");status.textContent="GitHub opened. Sign in, review and submit the issue there.";
 },{primary:true})));
 d.addEventListener("close",()=>d.remove());document.body.append(d);d.showModal();return d;
}
