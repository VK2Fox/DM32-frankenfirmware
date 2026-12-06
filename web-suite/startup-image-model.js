export const WIDTH=220,HEIGHT=310,SIZE=32+32+WIDTH*HEIGHT/2;
export function rgb565(r,g,b){return ((r>>3)<<11)|((g>>2)<<5)|(b>>3)}
export function rgb(v){return [Math.round((v>>11)*255/31),Math.round(((v>>5)&63)*255/63),Math.round((v&31)*255/31)]}
export function crc32(a){let c=0xffffffff;for(const b of a){c^=b;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^0xffffffff)>>>0}
export function convert(data){
 if(data.length!==WIDTH*HEIGHT*4)throw Error("Invalid image size");
 // Weighted median cut on RGB565 histogram: deterministic and limited to 65536 entries.
 const hist=new Uint32Array(65536);for(let i=0;i<data.length;i+=4)hist[rgb565(data[i],data[i+1],data[i+2])]++;
 let boxes=[Array.from(hist.keys()).filter(v=>hist[v]).map(v=>({v,c:rgb(v),n:hist[v]}))];
 function stats(box){const lo=[255,255,255],hi=[0,0,0];let n=0;for(const p of box){n+=p.n;for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p.c[k]);hi[k]=Math.max(hi[k],p.c[k])}}const d=hi.map((v,k)=>v-lo[k]),axis=d.indexOf(Math.max(...d));return {axis,score:d[axis]*Math.sqrt(n),n}}
 while(boxes.length<16){let best=-1,score=-1;for(let i=0;i<boxes.length;i++)if(boxes[i].length>1&&stats(boxes[i]).score>score){best=i;score=stats(boxes[i]).score}if(best<0)break;const box=boxes[best],s=stats(box);box.sort((a,b)=>a.c[s.axis]-b.c[s.axis]||a.v-b.v);let sum=0,j=0;while(j<box.length-1&&sum<s.n/2){sum+=box[j++].n}boxes.splice(best,1,box.slice(0,j),box.slice(j))}
 const palette=boxes.map(box=>{let n=0,c=[0,0,0];for(const p of box){n+=p.n;for(let k=0;k<3;k++)c[k]+=p.c[k]*p.n}return rgb565(...c.map(v=>Math.round(v/n)))});
 while(palette.length<16)palette.push(palette[0]||0);
 const colors=palette.map(rgb),lookup=new Uint8Array(65536);
 for(let v=0;v<hist.length;v++)if(hist[v]){const c=rgb(v);let best=0,d=Infinity;for(let k=0;k<16;k++){const q=colors[k],e=(c[0]-q[0])**2+2*(c[1]-q[1])**2+(c[2]-q[2])**2;if(e<d){d=e;best=k}}lookup[v]=best}
 const out=new Uint8Array(SIZE),view=new DataView(out.buffer),preview=new Uint8ClampedArray(data.length);
 out.set([70,70,83,80,1,4,16,0]);view.setUint16(8,WIDTH,true);view.setUint16(10,HEIGHT,true);view.setUint32(12,WIDTH*HEIGHT/2,true);
 palette.forEach((v,i)=>view.setUint16(32+2*i,v,true));
 for(let i=0;i<WIDTH*HEIGHT;i++){const k=i*4,p=lookup[rgb565(data[k],data[k+1],data[k+2])];out[64+(i>>1)]|=p<<((i&1)?0:4);preview.set([...colors[p],255],k)}
 view.setUint32(16,crc32(out.subarray(32)),true);return {out,preview,palette}
}
export function verify(a){if(a.length!==SIZE)return false;const v=new DataView(a.buffer,a.byteOffset,a.byteLength);return a[0]===70&&a[1]===70&&a[2]===83&&a[3]===80&&a[4]===1&&a[5]===4&&a[6]===16&&v.getUint16(8,true)===WIDTH&&v.getUint16(10,true)===HEIGHT&&v.getUint32(12,true)===WIDTH*HEIGHT/2&&v.getUint32(16,true)===crc32(a.subarray(32))}
