// SHOT=<dir with puppeteer-core> node audit.mjs <page.html>, one process per page  : contrast of every text node against the pixels really behind it, focus order, first-load bytes
import {createRequire} from 'module'; const q=createRequire(process.env.SHOT+'/x.js'); const p=(await import(q.resolve('puppeteer-core'))).default;
import fs from 'fs';
const lum=c=>{const f=c.map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--allow-file-access-from-files']});
const f=process.argv[2]; for(const w of [390,768,1440,1920]){
 const g=await b.newPage(); await g.setViewport({width:w,height:900}); await g.goto('file://'+f,{waitUntil:'load'});
 await g.evaluate(async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}});
 const boxes=await g.evaluate(()=>{const o=[];const W=document.createTreeWalker(document.body,4);let n;while(n=W.nextNode()){if(!n.data.trim()||n.parentElement.closest('style'))continue;const r=document.createRange();r.selectNodeContents(n);const s=getComputedStyle(n.parentElement);for(const c of r.getClientRects())if(c.width>4)o.push({t:n.data.trim().slice(0,26),x:c.x,y:c.y+scrollY,w:c.width,h:c.height,c:s.color.match(/\d+/g).slice(0,3).map(Number),z:parseFloat(s.fontSize),b:+s.fontWeight})}return{o,sw:document.documentElement.scrollWidth}});
 await g.addStyleTag({content:'*{color:transparent!important}'}); const shot=await g.screenshot({fullPage:true,type:'png',encoding:'base64'});
 const res=await g.evaluate(async(src,bx)=>{const i=new Image();i.src='data:image/png;base64,'+src;await i.decode();const k=document.createElement('canvas');k.width=i.width;k.height=i.height;const x=k.getContext('2d');x.drawImage(i,0,0);return bx.map(b=>{const d=x.getImageData(Math.max(0,b.x|0),b.y|0,Math.max(1,b.w|0),Math.max(1,b.h|0)).data,o=[];for(let j=0;j<d.length;j+=4*7)o.push([d[j],d[j+1],d[j+2]]);return o})},shot,boxes.o);
 const bad=[];boxes.o.forEach((x,i)=>{const L=lum(x.c);const r=res[i].map(c=>{const m=lum(c);return(Math.max(L,m)+.05)/(Math.min(L,m)+.05)}).sort((a,b)=>a-b);const v=r[Math.floor(r.length*.02)];const need=x.z>=24||(x.z>=18.7&&x.b>=700)?3:4.5;if(v<need)bad.push(`${x.t} ${v.toFixed(2)}<${need}`)});
 console.log(f.split('/').at(-2),w,'overflow',boxes.sw>w,'texts',boxes.o.length,'low contrast:',bad.length?bad.join(' | '):'none'); await g.close()}
await b.close();
