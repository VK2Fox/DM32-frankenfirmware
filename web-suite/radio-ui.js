const $=id=>document.getElementById(id),canvas=$("panel"),ctx=canvas.getContext("2d");
let m=null;
function button(label,fn,parent){const b=document.createElement("button");b.textContent=label;b.className="tree-row";b.onclick=fn;parent.append(b);return b}
function frame(){const ptr=m._vk_frame();const data=new Uint8ClampedArray(m.HEAPU8.buffer,ptr,240*320*4);ctx.putImageData(new ImageData(new Uint8ClampedArray(data),240,320),0,0)}
function run(token,reset=false){if(!m)return;if(reset)m._vk_reset();const ok=m.ccall("vk_key","number",["string"],[token]);$("keyStatus").textContent=ok?"":m.UTF8ToString(m._vk_error());frame()}
for(const k of ["1","2","3","4","5","6","7","8","9","*","0","#"]){const b=document.createElement("button");b.textContent=k;b.dataset.token=k==="*"?"quick":k==="#"?"ctx":k;$("digits").append(b)}
document.querySelectorAll("[data-token]").forEach(b=>{b.disabled=true;b.onclick=()=>run(b.dataset.token)});
$("restart").onclick=()=>{if(m){m._vk_reset();frame()}};


document.addEventListener("keydown",e=>{if(e.target.closest("input,select,textarea,button"))return;const k={ArrowUp:"up",ArrowDown:"down",Enter:"ok",Escape:"back",Home:"long:back","*":"quick","#":"ctx"}[e.key]||(/^\d$/.test(e.key)?e.key:null);if(k){e.preventDefault();run(k)}});
try{const res=await fetch("./radio-ui/release.json",{cache:"no-cache"});if(!res.ok)throw Error("Matching simulator release unavailable");const info=await res.json();if(!["v0.0.7-alpha","v0.0.8-alpha"].includes(info.version))throw Error("Simulator version mismatch");$("shortcuts").textContent=info.version+" — "+Object.keys(info.features).filter(k=>info.features[k]==="y"&&["FM","DMR","P25","NXDN","YSF","M17","DSTAR"].includes(k)).join(" / ");const {default:create}=await import("./radio-ui/radio-ui.mjs");m=await create({locateFile:p=>new URL("./radio-ui/"+p,location.href).href});if(!m._vk_reset())throw Error("Simulator reset failed");frame();document.querySelectorAll("button").forEach(b=>b.disabled=false);$("engineStatus").textContent="Firmware UI engine loaded — source-backed display and navigation."}catch(e){$("engineStatus").textContent="Matching current firmware simulator is not available in this deployment. "+e.message}
