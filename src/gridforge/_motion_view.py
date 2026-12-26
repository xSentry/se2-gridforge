"""Standalone, offline playback of checked motion frames."""

import json

from .rotation import DIRECTION


def replay(out, parts, report):
    blocks = [[*key, p.lower, p.size, DIRECTION[p.up]] for key, p in parts.items()]
    payload = json.dumps(
        dict(geometry=blocks, **report), allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    (out / "replay.html").write_text(
        PAGE.replace("__DATA__", payload), encoding="utf-8"
    )


PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>GridForge · Motion study</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1220px;padding:3vw;color:#e3edf6;background:#0b141e;font:15px system-ui}
header,footer{display:flex;align-items:center;justify-content:space-between;gap:14px}
h1{font-size:23px}small,b{color:#6ed7c7;letter-spacing:1px}main{display:grid;grid-template-columns:1fr minmax(270px,30%);gap:20px}
canvas{width:100%;height:58vh;touch-action:none;cursor:grab;background:radial-gradient(#1b3245,#101e2c);border-radius:10px}
aside{overflow:auto;max-height:58vh}article{padding:14px;background:#142534;border-radius:8px;margin:9px 0;line-height:1.75}
button{color:#091725;background:#75e5ce;padding:10px 24px;border:0;border-radius:6px;cursor:pointer;font-weight:bold}
input{flex:1;accent-color:#75e5ce}output{font-variant-numeric:tabular-nums}p{color:#a6bac9;line-height:1.6}#notice{color:#ffc47d}
@media(max-width:760px){main{display:block}canvas{height:43vh}aside{max-height:none}header{flex-wrap:wrap}}
</style>
<header><h1>GridForge &nbsp; / &nbsp; Motion study</h1><small>OFFLINE • BOX PREVIEW</small></header>
<p id="notice"></p>
<main><section><canvas aria-label="Rotatable block geometry"></canvas>
<div id="timeline" style="position:relative;height:6px;background:#1f3546;margin:12px 0"></div><footer><button id="play">Play</button><input id="seek" aria-label="Frame" type="range" min="0" value="0"><output></output></footer>
<p>Drag to orbit · Scroll to zoom · Scrub to inspect each pose</p></section><aside></aside></main>
<p id="notes"></p>
<script>
const data=__DATA__, frames=data.frames, $=s=>document.querySelector(s), canvas=$('canvas'),ctx=canvas.getContext('2d'),seek=$('#seek'),play=$('#play');
seek.max=frames.length-1;
let yaw=-.62,tilt=.32,zoom=1,playing=false,stamp=0;
const colors=['#739cc0','#62cfbc','#f9af5d','#b8a1e4','#92bce6'];
const fmt=x=>Number(x.toFixed(3)),id=k=>k.slice(0,2).join('.');
function world(g,v){
 const [x,y,z,w]=g.q,[a,b,c]=v, i=2*(y*c-z*b),j=2*(z*a-x*c),k=2*(x*b-y*a);
 return [a+w*i+y*k-z*j,b+w*j+z*i-x*k,c+w*k+x*j-y*i].map((t,n)=>t*.25+g.p[n]);
}
function boxes(f){
 let blocks=data.geometry.slice();
 data.joints.forEach((j,n)=>{
 if(j.kind!='piston'||!f.joints[n].extension)return;
 let [i,b,l,s,u]=blocks.find(k=>id(k)==id(j.key)),k=Math.abs(u)-1;
 l=l.slice();s=s.slice();let d=4*f.joints[n].extension;l[k]+=u>0?s[k]:-d;s[k]=d;blocks.push([i,b,l,s,u,true]);
 });
 return blocks.map(([i,b,l,s,u,shaft])=>[i,b,Array.from({length:8},(_,m)=>world(f.grids[i],l.map((v,n)=>v-.5+((m>>n)&1)*s[n]))),shaft]);
}
let low=[Infinity,Infinity,Infinity],high=low.map(v=>-v);
for(const f of frames)for(const [i,b,c] of boxes(f))for(const point of c)point.forEach((x,n)=>{low[n]=Math.min(low[n],x);high[n]=Math.max(high[n],x)});
let center=low.map((x,i)=>(x+high[i])/2),extent=Math.hypot(...low.map((x,i)=>high[i]-x));
const summary=data.summary;
$('#notice').textContent=[summary.review_required?'Review required':null,summary.synchronization,summary.sdk_blocks+' SDK / '+summary.box_blocks+' box',summary.collisions+' collision intervals',summary.unresolved+' unresolved',summary.speed_violations+' speed violations','Loads '+summary.loads,summary.flex_contact_frames?summary.flex_contact_frames+' frames with contact under load':null,summary.free_modes?summary.free_modes+' unconstrained modes':null,data.conflict?'Stopped at '+fmt(data.conflict.seconds)+' s - '+data.conflict.reason:null].filter(Boolean).join('   ·   ');
$('#notes').textContent=data.assumptions.join(' ');
const contacts=frames.flatMap(f=>(f.load?.contacts||[]).map(blocks=>({start:f.seconds,end:f.seconds,status:'loaded contact',blocks})));
for(const e of [...data.events,...contacts]){
 const mark=document.createElement('span');
 mark.style.cssText='position:absolute;top:0;bottom:0;min-width:2px;left:'+100*e.start/data.scenario.seconds+'%;width:'+100*(e.end-e.start)/data.scenario.seconds+'%;background:'+(e.status=='collision'?'#ff5362':'#ffd36b');
 mark.title=e.status+' '+e.blocks.map(id).join(' / ');
 mark.style.cursor='pointer';
 if(e.status==='loaded contact')mark.style.background='#ff907a';
 mark.onclick=()=>{stop();seek.value=frames.reduce((best,f,i)=>Math.abs(f.seconds-e.start)<Math.abs(frames[best].seconds-e.start)?i:best,0);draw()};
 $('#timeline').appendChild(mark);
}
function draw(){
 const f=frames[+seek.value], t=f.seconds, issues=data.events.filter(e=>t>=e.start-1e-8&&t<=e.end+1e-8);
 for(const blocks of f.load?.contacts||[])issues.push({blocks,status:'collision'});
 $('output').textContent=t.toFixed(2)+' / '+data.scenario.seconds+' s';
 const w=canvas.width=canvas.clientWidth*devicePixelRatio,h=canvas.height=canvas.clientHeight*devicePixelRatio,scale=.94*Math.min(w,h)*zoom/extent;
 const project=p=>{const [x,y,z]=p.map((x,i)=>x-center[i]),a=x*Math.cos(yaw)-z*Math.sin(yaw),d=x*Math.sin(yaw)+z*Math.cos(yaw);
 return [w/2+a*scale,h/2+scale*(d*Math.sin(tilt)-y*Math.cos(tilt)),y*Math.sin(tilt)+d*Math.cos(tilt)]};
 let faces=[];
 for(const [i,b,c,shaft] of boxes(f)){
 const p=c.map(project), hit=issues.find(e=>e.blocks.some(k=>id(k)==id([i,b])));
 const col=hit?(hit.status=='collision'?'#ff5362':'#ffd36b'):shaft?'#e1e9ee':colors[i%colors.length];
 for(const q of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]]){
 const pts=q.map(k=>p[k]),[r,s,v]=pts,area=(s[0]-r[0])*(v[1]-r[1])-(s[1]-r[1])*(v[0]-r[0]);
 if(area<0)faces.push([pts.reduce((a,b)=>a+b[2],0),pts,col,Math.min(1,.52+Math.abs(area)**.5/scale*.4)]);
 }}
 for(const [,pts,col,light] of faces.sort((a,b)=>a[0]-b[0])){
 ctx.beginPath();for(const p of pts)ctx.lineTo(p[0],p[1]);ctx.closePath();ctx.fillStyle=col;ctx.fill();ctx.fillStyle='rgba(0,10,20,'+(1-light)+')';ctx.fill();ctx.strokeStyle='#112334';ctx.stroke();}
 $('aside').innerHTML='<small>JOINTS / GRID.BLOCK</small>'+data.joints.map((j,n)=>{
 const state=f.joints[n],r=f.load?.reactions?.[n];
 return '<article><b>'+j.kind.toUpperCase()+' '+id(j.key)+' → '+id(j.head)+'</b><br>'+
 (state.angle==null?fmt(state.extension)+' m travel':fmt(state.angle)+'° · '+fmt(state.vertical_offset*1000)+' mm offset')+
 (r?'<br>'+fmt(Math.hypot(...r.force_n))+' N reaction<br>'+fmt(r.effort)+' '+r.unit+' drive · '+fmt(r.drive_power_w)+' W'+(r.overload||r.installed_max_exceeded?' · OVERLOAD':''):'')+'</article>'}).join('')+
 (f.load?.deflection||[]).map(d=>'<article>Grid '+d.grid+' · '+fmt(1000*Math.hypot(...d.translation_m))+' mm shift</article>').join('')+
 (f.load?.contacts||[]).map(pair=>'<article>Loaded contact · '+pair.map(id).join(' / ')+'</article>').join('')+
 data.events.slice(0,30).map(e=>'<article>'+e.status+' · '+e.blocks.map(id).join(' / ')+'<br>'+fmt(e.start)+' – '+fmt(e.end)+' s</article>').join('');
}
function stop(){playing=false;play.textContent='Play'}
function tick(now){if(!playing)return;let t=(now-stamp)/1000;while(+seek.value<frames.length-1&&frames[+seek.value+1].seconds<=t)seek.value++;draw();if(+seek.value===frames.length-1)stop();else requestAnimationFrame(tick)}
play.onclick=()=>{if(playing)return stop();if(+seek.value===frames.length-1)seek.value=0;stamp=performance.now()-1000*frames[+seek.value].seconds;playing=true;play.textContent='Pause';requestAnimationFrame(tick)};
seek.oninput=()=>{stop();draw()};canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId);
canvas.onpointermove=e=>{if(canvas.hasPointerCapture(e.pointerId)){yaw+=e.movementX*.01;tilt=Math.max(-1.55,Math.min(1.55,tilt+e.movementY*.01));draw()}};
canvas.onwheel=e=>{e.preventDefault();zoom=Math.max(.2,Math.min(8,zoom*Math.exp(-e.deltaY*.001)));draw()};
window.onresize=draw;draw();
</script></html>"""
