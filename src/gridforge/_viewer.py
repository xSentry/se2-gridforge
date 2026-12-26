"""Self-contained canvas viewer. No file reads, network requests or WebGL required."""

VIEWER = r"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GridForge · Occupancy viewer</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--line:#2a3848;--accent:#70efce;--muted:#a9bbce;--base:#111a24}
body{margin:0;background:#141e2a;color:#ecf2fa;font:14px/1.45 system-ui,sans-serif}
header,nav,footer,.row{display:flex;align-items:center;gap:12px}
header{height:60px;border-bottom:1px solid var(--line);padding:0 20px}
header strong{letter-spacing:.03em;font-size:17px}
small,.mono,output,dt,dd{font:12px/1.5 ui-monospace,Consolas,monospace}
small,dt,footer{color:var(--muted)}
main{display:grid;grid-template-columns:1fr minmax(270px,22%);height:calc(100dvh - 60px)}
section{min-width:0;display:grid;grid-template-rows:auto 1fr auto}
nav,footer{padding:10px 16px;flex-wrap:wrap}
nav{border-bottom:1px solid var(--line);gap:5px}
footer{border-top:1px solid var(--line);font-size:12px}
aside{min-height:0;overflow:auto;padding:17px;border-left:1px solid var(--line)}
#stage{min-height:180px;position:relative;background:var(--base);background-image:linear-gradient(#1a2734 1px,transparent 1px),linear-gradient(90deg,#1a2734 1px,transparent 1px);background-size:32px 32px}
canvas{display:block;width:100%;height:100%;position:absolute;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}
button,select,input{font:inherit;border:1px solid var(--line);border-radius:6px;color:inherit;background:#1a2939;padding:7px 10px;max-width:100%}
button,select{cursor:pointer}
button:hover,select:hover{border-color:var(--muted)}
button[aria-pressed=true]{color:var(--accent);border-color:#499f8b;background:#153b39}
input[type=range]{accent-color:var(--accent);flex:1;min-width:60px;padding:0}
input[type=search],select{width:100%;margin-top:7px}
h2{font-size:15px;margin:0 0 10px;overflow-wrap:anywhere}
hr{border:0;border-top:1px solid var(--line);margin:16px 0}
dl{display:grid;grid-template-columns:auto 1fr;gap:5px}
dd{margin:0;text-align:right;overflow-wrap:anywhere}
#collisions button{color:#ff93a3;text-align:left;width:100%;margin:2px 0}
#collisions{max-height:160px;overflow:auto}
#parts{font:13px/1.6 ui-monospace,Consolas,monospace;padding:4px}
option{padding:5px}
#counts,#zoom{margin-left:auto}
#status{color:var(--accent)}
@media(max-width:780px){
main{display:block;height:auto}section{height:70dvh;min-height:400px}aside{border:0;border-top:1px solid var(--line)}
header small,#tip{display:none}nav,footer{padding:7px}nav button{font-size:12px;padding:6px}
}
</style>
<header>
<svg width="26" height="28" viewBox="0 0 26 28" aria-hidden="true">
<path d="M13 1L25 8V20L13 27L1 20V8ZM1 8L13 15L25 8M13 15V27M19 11V17L13 20" fill="none" stroke="#70efce" stroke-width="1.8"/></svg>
<strong>GridForge</strong><small>OCCUPANCY VIEWER</small><span class="mono" id="counts"></span>
</header>
<main><section>
<nav aria-label="View">
<button data-view="iso">Isometric</button><button data-view="front">Front</button>
<button data-view="side">Side</button><button data-view="top">Top</button>
<span id="zoom" class="mono"></span>
<button id="out" aria-label="Zoom out">−</button><button id="in" aria-label="Zoom in">+</button>
<button id="fit">Fit</button>
</nav>
<div id="stage"><canvas aria-label="Block occupancy. Use the parts list to select by keyboard."></canvas></div>
<footer><span id="status" class="mono"></span><span id="tip">Drag to orbit · Shift-drag to pan · Wheel to zoom · Click to pick</span></footer>
</section>
<aside>
<h2>Section</h2>
<div class="row"><label for="cut">Y ≤</label><input id="cut" type="range"><output for="cut" id="level"></output></div>
<select id="root" aria-label="Visible root"><option value="-1">All roots</option></select>
<hr>
<h2 id="issue"></h2><div id="collisions"></div>
<hr>
<h2>Placements</h2>
<input type="search" id="filter" placeholder="Search block or #index" aria-label="Filter placements">
<select id="parts" size="7" aria-label="Select placement"></select>
<hr>
<div id="detail" aria-live="polite"></div>
<small>25 cm cells · Occupied boxes only<br>Bounds include hollow space.</small>
</aside></main>
<script>
"use strict";
const scene=/*SCENE*/;
const $=id=>document.getElementById(id);
const canvas=document.querySelector("canvas"), ctx=canvas.getContext("2d");
const {parts,roots,collisions,bounds}=scene;
const presets={iso:[Math.PI/4,Math.atan(1/Math.sqrt(2))],front:[Math.PI,0],side:[Math.PI/2,0],top:[0,Math.PI/2]};
let [yaw,pitch]=presets.iso, zoom=1, panX=0, panY=0, picked=scene.highlights[0]??-1;
let paths=[], drag=null, queued=false;
const cut=$("cut"), list=$("parts"), root=$("root"), search=$("filter");
cut.min=bounds.lower[1]; cut.max=bounds.end[1]-1; cut.value=scene.cut;
roots.forEach((r,i)=>root.add(new Option(r.name+" · "+r.count,i)));
$("counts").textContent=parts.length+" parts  /  "+roots.length+" roots";
$("issue").textContent=collisions.length ? "Overlaps · "+collisions.length : "No cross-root overlaps";
for(const c of collisions){
  const button=document.createElement("button");
  const [a,b]=c.parts;
  button.textContent="#"+a+" × #"+b+"  ·  "+c.cells+" cells at "+c.lower.join(", ");
  button.onclick=()=>{root.value=-1; search.value=""; cut.value=cut.max; refresh(); choose(picked===a?b:a)};
  $("collisions").append(button);
}
function refresh(){
  list.replaceChildren();
  const term=search.value.trim().toLowerCase();
  for(const p of parts){
    if(+root.value!==-1 && p.root!==+root.value) continue;
    if(term.startsWith("#")?term!=="#"+p.id:!p.kind.toLowerCase().includes(term)) continue;
    const label=(p.accent?"◆ ":"")+"#"+p.id+"  "+p.kind;
    list.add(new Option(label,p.id));
  }
  list.value=picked;
}
function choose(id){
  picked=id; list.value=id;
  const detail=$("detail");
  detail.replaceChildren();
  const p=parts[id];
  if(!p){detail.textContent="Select a block to inspect its placement."; schedule(); return}
  const name=document.createElement("h2"), data=document.createElement("dl");
  name.textContent="#"+p.id+"  "+p.kind;
  for(const [key,value] of [
    ["Source root",roots[p.root].source_root],["Source index",p.source_index],["Motion",roots[p.root].dynamic?"Dynamic":"Static"],
    ["Lower",p.lower],["Size",p.size],["Pivot",p.pivot],["Forward",p.forward],["Up",p.up],
    ["Paint",p.paint],["Built",Math.round(p.progress*100)+"%"]
  ]){
    const k=document.createElement("dt"), v=document.createElement("dd");
    k.textContent=key; v.textContent=Array.isArray(value)?value.join(", "):value; data.append(k,v);
  }
  const reveal=document.createElement("button");
  reveal.textContent="Cut to top of block";
  reveal.onclick=()=>{cut.value=p.end[1]-1; schedule()};
  detail.append(name,data,reveal,document.createElement("hr"));
  schedule();
}
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const extent=bounds.end.map((n,i)=>n-bounds.lower[i]);
const centre=extent.map((n,i)=>bounds.lower[i]+n/2);
function schedule(){
  if(!queued){queued=true;requestAnimationFrame(draw)}
}
function draw(){
  queued=false;
  const width=canvas.clientWidth, height=canvas.clientHeight, ratio=Math.min(2,window.devicePixelRatio||1);
  canvas.width=Math.round(width*ratio); canvas.height=Math.round(height*ratio);
  ctx.scale(ratio,ratio); ctx.lineJoin="round";
  const sy=Math.sin(yaw), cy=Math.cos(yaw), sp=Math.sin(pitch), cp=Math.cos(pitch);
  const eye=[sy*cp,sp,cy*cp],right=[cy,0,-sy],down=[sy*sp,-cp,cy*sp];
  const scale=zoom*.86*Math.min(width/dot(extent,right.map(Math.abs)),height/dot(extent,down.map(Math.abs)));
  const top=+cut.value+1, clipped=end=>[end[0],Math.min(end[1],top),end[2]];
  const rootId=+root.value;
  const visible=p=>(rootId<0 || p.root===rootId)&&p.lower[1]<top;
  $("level").value=top-1;
  $("zoom").textContent=Math.round(zoom*100)+"%";
  $("status").textContent=parts[picked]&&!visible(parts[picked]) ? "Selection hidden by section" :
    parts.filter(visible).length+" in section  ·  "+extent.map(n=>n/4).join(" × ")+" m";
  const project=v=>{
    const d=v.map((n,k)=>n-centre[k]);
    return [width/2+panX+scale*dot(d,right),height/2+panY+scale*dot(d,down)];
  };
  paths=[];
  function box(p,lo,hi,overlay){
    if(lo[1]>=top) return;
    hi=clipped(hi);
    const end=clipped(p.end);
    for(let k=0;k<3;k++){
      if(Math.abs(eye[k])<1e-8) continue;
      if(eye[k]>0 ? hi[k]!==end[k] : lo[k]!==p.lower[k]) continue;
      const a=(k+1)%3,b=(k+2)%3;
      const verts=[[lo,lo],[hi,lo],[hi,hi],[lo,hi]].map(([x,y])=>{
        const v=lo.slice();
        v[k]=(eye[k]>0?hi:lo)[k];v[a]=x[a];v[b]=y[b];return v;
      });
      const pts=verts.map(project), path=new Path2D();
      path.moveTo(...pts[0]); for(const point of pts.slice(1))path.lineTo(...point); path.closePath();
      if(overlay!=="selection"){
        ctx.fillStyle=overlay==="collision"?"#ff4366aa":p.colors[k];
        ctx.fill(path);
      }
      if(!overlay) paths.push([path,p.id]);
      ctx.strokeStyle=overlay==="selection"?"#a8ffe9":overlay?"#ffe5ee":p.accent||"#09131d";
      ctx.lineWidth=overlay||p.accent?2:1;
      ctx.beginPath();
      for(let j=0;j<4;j++){
        const prev=(j+3)%4;
        if(!verts[j].some((v,n)=>n!==k && v===verts[prev][n] && (v===p.lower[n]||v===end[n]))) continue;
        ctx.moveTo(...pts[prev]);ctx.lineTo(...pts[j]);
      }
      ctx.stroke();
    }
  }
  function visit(node){
    if(node.boxes){
      for(const [i,lo,hi] of node.boxes)if(visible(parts[i]))box(parts[i],lo,hi);
      return;
    }
    const positive=eye[node.axis]>=0;
    visit(positive?node.low:node.high);visit(positive?node.high:node.low);
  }
  visit(scene.tree);
  for(const c of collisions)if(c.parts.every(i=>visible(parts[i])))box(c,c.lower,c.end,"collision");
  const selected=parts[picked];
  if(selected && visible(selected))box(selected,selected.lower,selected.end,"selection");
  ctx.lineWidth=2; ctx.font="12px monospace";ctx.textAlign="center";ctx.textBaseline="middle";
  for(const i of [0,1,2]){
    if(Math.abs(eye[i])>.995)continue;
    ctx.fillStyle=ctx.strokeStyle=["#ff8b89","#7ae7b0","#80bcff"][i];
    ctx.beginPath();ctx.moveTo(52,height-52);ctx.lineTo(52+right[i]*28,height-52+down[i]*28);ctx.stroke();
    ctx.fillText("XYZ"[i],52+right[i]*39,height-52+down[i]*39);
  }
}
function preset(name){
  document.querySelectorAll("[data-view]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.view===name));
  if(name){[yaw,pitch]=presets[name];fit()}
}
function fit(){panX=panY=0;zoom=1;schedule()}
function resize(factor){zoom=Math.max(.15,Math.min(50,zoom*factor));schedule()}
canvas.onwheel=e=>{e.preventDefault();resize(Math.exp(-.001*e.deltaY))};
canvas.onpointerdown=e=>{
  canvas.setPointerCapture(e.pointerId);
  drag={x:e.clientX,y:e.clientY,yaw,pitch,panX,panY,pan:e.shiftKey||e.button===1,moved:false};
};
canvas.onpointermove=e=>{
  if(!drag)return;
  const x=e.clientX-drag.x, y=e.clientY-drag.y;
  if(!drag.moved && Math.abs(x)+Math.abs(y)<4)return;
  drag.moved=true;
  if(drag.pan){panX=drag.panX+x;panY=drag.panY+y}
  else {yaw=drag.yaw-x*.009;pitch=Math.max(-Math.PI/2,Math.min(Math.PI/2,drag.pitch+y*.009));preset(null)}
  schedule();
};
canvas.onpointerup=e=>{
  if(drag&&!drag.moved){
    const rect=canvas.getBoundingClientRect();
    const x=(e.clientX-rect.left)*canvas.width/rect.width,y=(e.clientY-rect.top)*canvas.height/rect.height;
    const hit=paths.slice().reverse().find(([path])=>ctx.isPointInPath(path,x,y));
    search.value="";refresh();choose(hit?hit[1]:-1);
  }
  drag=null;
};
canvas.onpointercancel=()=>{drag=null};
document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>preset(b.dataset.view));
$("fit").onclick=fit;$("in").onclick=()=>resize(1.25);$("out").onclick=()=>resize(.8);
root.onchange=()=>{refresh();choose(-1)};
search.oninput=refresh;list.onchange=()=>choose(+list.value);cut.oninput=schedule;
new ResizeObserver(schedule).observe(canvas);
refresh();choose(picked);preset("iso");
</script></html>"""
