"""Local, script-free data embedded in a self-contained shift inspector."""

import json
from pathlib import Path


def save(path, scene, samples, sizes, report):
    paths = {name: [] for name in sizes}
    for (actor, tick), (_, _, at) in samples.items():
        paths[actor].append(at)
    floors = {}
    for y in {trace[0][1] for trace in paths.values()}:
        floors[y] = [
            [x, z, int((x, y, z) in scene.solid)]
            for x, height, z in sorted(scene.solid)
            if height == y - 1
        ]
    data = json.dumps(
        [report, paths, sizes, floors], separators=(",", ":"), allow_nan=False
    )
    with Path(path).open("x", encoding="utf-8") as file:
        file.write(PAGE.replace("PAYLOAD", data.replace("<", r"\u003c")))


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>GridForge · Shift rehearsal</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:3vw;background:#09121c;color:#e6edf6;font:15px system-ui;max-width:1280px}
header,footer,article{display:flex;align-items:center;gap:14px}header{justify-content:space-between}
em{font:600 12px monospace;color:#85e6d6;letter-spacing:2px}h1{font-size:clamp(23px,3vw,34px);margin:7px 0 20px}
main{display:grid;grid-template-columns:2fr 1fr;gap:22px}canvas{width:100%;border:1px solid #2e4359;border-radius:8px}
article{border-bottom:1px solid #273543;padding:12px 0}article b{margin-left:auto}p,small{color:#acbdcd}
button,select{background:#192d40;color:inherit;padding:8px 12px;border:1px solid #36506b;border-radius:5px;cursor:pointer}
button:hover{background:#254864}input{flex:1;accent-color:#77d1c2;min-width:50px}
footer{padding:16px 0;flex-wrap:wrap}output{font:16px monospace}#events{max-height:34vh;overflow:auto;display:grid;gap:5px}
#events button{text-align:left}#errors{color:#ffac92;overflow-wrap:anywhere}
@media(max-width:760px){main{grid-template-columns:1fr}}
</style>
<header><em>GRIDFORGE / OFFLINE</em><select id="level" aria-label="Floor"></select></header>
<h1>Shift rehearsal</h1>
<main><section><canvas id="map" width="1040" height="660"></canvas>
<footer><button id="prev" aria-label="Previous tick">−</button><input id="time" type="range" min="0" value="0" aria-label="Tick">
<button id="next" aria-label="Next tick">+</button><output id="clock"></output></footer>
<small>Top view · 25 cm cells · Navy floor · Slate obstacles at foot height · Dotted path ahead</small>
</section><aside><em>CREW</em><div id="crew"></div><p id="errors"></p><em>JUMP TO EVENT</em><p></p><div id="events"></div></aside></main>
<p>Positions follow the declared schedule and supported grid paths. Task labels describe intended work. No game AI or physics is running.</p>
<script>
const [report,paths,sizes,floors]=PAYLOAD;
const el=id=>document.getElementById(id), time=el("time"), level=el("level"), ctx=el("map").getContext("2d");
const color=i=>"hsl("+((170+137*i)%360)+" 78% 69%)";
const entries=Object.entries(report.actors);
time.max=report.ticks;
for(const y of Object.keys(floors)) level.add(new Option("Floor Y = "+y,y));
function show(t){
 time.value=t;t=+time.value;
 el("clock").textContent=t+" / "+report.ticks;
 const y=+level.value, cells=floors[y], crew=el("crew");
 crew.replaceChildren();
 let x0=Infinity,z0=Infinity,x1=-Infinity,z1=-Infinity;
 function include(x,z){x0=Math.min(x0,x);z0=Math.min(z0,z);x1=Math.max(x1,x);z1=Math.max(z1,z)}
 for(const [x,z] of cells)include(x,z);
 for(const [name] of entries)for(const [x,h,z] of paths[name])if(h===y)include(x,z);
 const k=Math.min(960/(x1-x0+1),580/(z1-z0+1));
 ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle="#101d2c";ctx.fillRect(0,0,1040,660);
 ctx.setTransform(k,0,0,k,520-k*(x0+x1+1)/2,330-k*(z0+z1+1)/2);
 for(const [x,z,solid] of cells){ctx.fillStyle=solid?"#63748b":"#23374b";ctx.fillRect(x,z,1.04,1.04)}
 entries.forEach(([name,trace],i)=>{
  const path=paths[name],at=path[Math.min(t,path.length-1)], [w,,d]=sizes[name];
  const current=trace.filter(r=>r.tick<=t).at(-1);
  const card=document.createElement("article"),label=document.createElement("span"),state=document.createElement("b");
  label.textContent=name+" · "+at.join(", ");label.style.color=color(i);
  state.textContent=current.state+(current.task?" / "+current.task:"");card.append(label,state);crew.append(card);
  if(at[1]!==y)return;
  ctx.lineWidth=3/k;ctx.strokeStyle=color(i);
  for(const [start,end,dash] of [[0,t,[]],[t,path.length-1,[6/k,6/k]]]){
    ctx.setLineDash(dash);ctx.beginPath();
    for(let n=start;n<=end&&n<path.length;n++)ctx.lineTo(path[n][0]+w/2,path[n][2]+d/2);
    ctx.stroke();
  }
  ctx.setLineDash([]);ctx.fillStyle=current.state==="inactive"?"#87909e":color(i);
  ctx.fillRect(at[0],at[2],w,d);ctx.strokeStyle="#09121c";ctx.lineWidth=1.5/k;ctx.strokeRect(at[0],at[2],w,d);
 });
}
el("errors").textContent=report.ok?"":JSON.stringify(report.issues);
const events=entries.flatMap(([name,trace],i)=>trace.map(r=>({...r,name,i})));
for(const issue of report.issues)if(issue.code==="traffic")events.push({tick:issue.tick,name:"Conflict",state:issue.actors.join(" + "),at:issue.at[0],i:2});
for(const r of events.sort((a,b)=>a.tick-b.tick)){
 const b=document.createElement("button");b.textContent=r.tick+" · "+r.name+" / "+r.state;
 b.style.color=color(r.i);b.onclick=()=>{level.value=r.at[1];show(r.tick)};el("events").append(b);
}
time.oninput=level.onchange=()=>show(time.value);
el("prev").onclick=()=>show(+time.value-1);el("next").onclick=()=>show(+time.value+1);
show(0);
</script></html>"""
