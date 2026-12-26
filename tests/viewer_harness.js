// Exercise the emitted script under Node without launching a browser.
const assert = require("node:assert/strict");
class Element {
  constructor() {
    this.clientWidth = 720;
    this.clientHeight = 400;
    this.children = [];
    this.value = "";
  }
  replaceChildren() { this.children = [] }
  append(...items) { this.children.push(...items) }
  add(item) {
    if (!this.children.length) this.value = item.value;
    this.append(item);
  }
  getBoundingClientRect() { return {left:0, top:0, width:720, height:400} }
  setPointerCapture() {}
  getContext() {
    return new Proxy({}, {get:(_,key) => key==="isPointInPath" ?
      (path,x,y) => path.hit(x,y) : () => {}});
  }
}
class Path2D {
  constructor(){this.points=[]}
  moveTo(x,y){this.points.push([x,y])}
  lineTo(x,y){this.moveTo(x,y)}
  closePath(){}
  hit(x,y){
    // Front view only. Faces are axis-aligned rectangles.
    return [x,y].every((v,i)=>{
      const coords=this.points.map(p=>p[i]);
      return Math.min(...coords)<=v && v<=Math.max(...coords);
    });
  }
}
const elements = {}, document = {
  getElementById(id) { return elements[id] ??= new Element() },
  createElement() { return new Element() },
  querySelector() { return new Element() },
  querySelectorAll() { return [] }
};
const window={devicePixelRatio:1};
class Option { constructor(name,value){this.value=value} }
class ResizeObserver { observe(){} }
function requestAnimationFrame(fn) { fn() }
document.getElementById("root").add(new Option("All roots",-1));

/*VIEWER*/

assert.equal(paths.length,6);
const jump=$("collisions").children[0];
assert.equal(picked,0);
jump.onclick();
assert.equal(picked,1);
assert.equal(parts[picked].source_index,1);
jump.onclick();
assert.equal(picked,0);
preset("front");
cut.value=0;
cut.oninput();
assert.equal(paths.length,2);
root.value=0;
root.onchange();
assert.equal(paths.length,1);
const click=(x,y)=>{
  const e={clientX:x,clientY:y};
  canvas.onpointerdown(e);
  canvas.onpointerup(e);
};
click(360,250);
assert.equal(picked,0);
click(5,5);
assert.equal(picked,-1);
$("in").onclick();
assert.ok(zoom>1);
$("fit").onclick();
assert.equal(zoom,1);
search.value="#1";
search.oninput();
assert.equal(list.children.length,0);
