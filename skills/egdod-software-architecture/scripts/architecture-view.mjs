#!/usr/bin/env node
import { mkdir, readFile, writeFile, lstat, stat, rename, unlink, open, realpath } from 'node:fs/promises';
import { createHash, randomUUID } from 'node:crypto';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const FORMAT = 'cd-architecture-view/v1';
const ROLES = new Set(['human','module','agent','tool','state-store','external']);
const STATES = new Set(['documented','observed','inferred','proposed','decided','implemented','verified']);
const KINDS = new Set(['command','query','event','artifact','human-gate','reads','writes','control','subscription','unspecified','ownership']);
const finding = (code, subject, evidence, supported_fixes, level = 'error') => ({level,code,subject,evidence,supported_fixes});
const text = (value) => typeof value === 'string' && value.trim().length > 0;
const obj = (value) => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const refs = (value) => Array.isArray(value) && value.length && value.every(text);
const escapeHtml = (value) => String(value || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');

export function validate(view) {
  const notes = [];
  if (!obj(view)) return [finding('view-not-object','document','The input must be one JSON object.',['Provide a cd-architecture-view/v1 object.'])];
  if (view.format !== FORMAT) notes.push(finding('wrong-format','format','Expected ' + FORMAT + '.',['Set format to ' + FORMAT + '.']));
  if (!text(view.view_id) || !text(view.title) || !['topology','interaction'].includes(view.view_type)) notes.push(finding('invalid-view-identity','view','A stable ID, title, and supported view type are required.',['Provide view_id, title, and topology or interaction.']));
  if (!obj(view.purpose) || !text(view.purpose.audience) || !text(view.purpose.decision) || !Array.isArray(view.purpose.concerns) || !view.purpose.concerns.length) notes.push(finding('incomplete-purpose','purpose','Audience, decision, and concerns ground the view in a reader task.',['Provide audience, decision, and concerns.']));
  if (!obj(view.source) || !text(view.source.case_id) || !/^[a-f0-9]{64}$/i.test(view.source.case_digest || '') || !text(view.source.case_artifact)) notes.push(finding('untraceable-source','source','A derived view names its Case, SHA-256 digest, and source artifact.',['Provide case_id, case_digest, and case_artifact.']));
  if (!Array.isArray(view.nodes) || !view.nodes.length) return notes.concat(finding('missing-nodes','nodes','The view has no responsibilities.',['Add scoped nodes derived from the Case.']));
  if (view.nodes.length > 16) notes.push(finding('view-overloaded','nodes','One view holds sixteen nodes or fewer.',['Split the narrative into focused views.']));
  const ids = new Set(), cells = new Set();
  for (const node of view.nodes) {
    const subject = 'node:' + (node && node.id || 'unknown');
    if (!obj(node) || !text(node.id) || ids.has(node.id)) { notes.push(finding('invalid-node-id',subject,'Node IDs must be unique.',['Use a unique node ID.'])); continue; }
    ids.add(node.id);
    if (!text(node.label) || !ROLES.has(node.role) || !STATES.has(node.evidence_state) || !text(node.summary) || !refs(node.source_refs)) notes.push(finding('incomplete-node',subject,'Nodes need label, role, evidence state, summary, and source anchors.',['Complete the node from the Case.']));
    if (!Number.isInteger(node.rank) || !Number.isInteger(node.lane) || node.rank < 0 || node.rank > 12 || node.lane < 0 || node.lane > 8) notes.push(finding('invalid-position',subject,'Use integer rank 0-12 and lane 0-8.',['Assign a valid position.']));
    else { const cell = node.rank + ':' + node.lane; if (cells.has(cell)) notes.push(finding('overlapping-node-coordinate',subject,'Two nodes share ' + cell + '.',['Move one node.'])); cells.add(cell); }
  }
  if (!Array.isArray(view.edges)) notes.push(finding('missing-edges','edges','Edges must be an array.',['Use an empty array when needed.']));
  else { const edgeIds=new Set(); for (const edge of view.edges) {
    const subject = 'edge:' + (edge && edge.id || 'unknown');
    if (!obj(edge) || !text(edge.id) || edgeIds.has(edge.id) || !ids.has(edge.from) || !ids.has(edge.to) || edge.from === edge.to || !KINDS.has(edge.kind) || !STATES.has(edge.evidence_state) || !refs(edge.source_refs)) notes.push(finding('invalid-edge',subject,'Edges need two distinct nodes, semantic kind/state, and source anchors.',['Complete the edge from the Case contract or flow.']));
    if (obj(edge)) edgeIds.add(edge.id);
  }}
  return notes;
}

// The renderer and preflight consume the same geometry. Text bounds use the
// bundled monospace styling, conservative wide-glyph estimates, and padding.
const NODE_WIDTH = 188, CLEARANCE = 8, LABEL_PADDING = 10;
const rounded = (n) => Math.round(n * 100) / 100;
const glyphWidth = (char) => char.codePointAt(0) > 255 ? 15 : 7.4;
const textWidth = (value) => Array.from(value).reduce((sum, char) => sum + glyphWidth(char), 0);
function wrapLabel(value, maxWidth = 172) {
  const lines = []; let line = '';
  for (const word of String(value).trim().split(/\s+/)) {
    if (line && textWidth(line + ' ' + word) <= maxWidth) { line += ' ' + word; continue; }
    if (line) { lines.push(line); line = ''; }
    for (const char of Array.from(word)) {
      if (line && textWidth(line + char) > maxWidth) { lines.push(line); line = ''; }
      line += char;
    }
  }
  if (line) lines.push(line);
  return lines.length ? lines : [''];
}
const intersects = (a,b,padding = 0) => a.x < b.x+b.width+padding && a.x+a.width+padding > b.x && a.y < b.y+b.height+padding && a.y+a.height+padding > b.y;
const inflate = (r,n) => ({x:r.x-n,y:r.y-n,width:r.width+2*n,height:r.height+2*n});
const inside = (p,r) => p.x > r.x && p.x < r.x+r.width && p.y > r.y && p.y < r.y+r.height;
function crossesRect(a,b,r) {
  if (a.x === b.x) return a.x > r.x && a.x < r.x+r.width && Math.max(a.y,b.y) > r.y && Math.min(a.y,b.y) < r.y+r.height;
  if (a.y === b.y) return a.y > r.y && a.y < r.y+r.height && Math.max(a.x,b.x) > r.x && Math.min(a.x,b.x) < r.x+r.width;
  return true;
}
function simplify(points) {
  const result = [];
  for (const point of points) {
    const last = result.at(-1);
    if (last && last.x === point.x && last.y === point.y) continue;
    const prev = result.at(-2);
    // Only remove a middle point when the direction is preserved, not at a U-turn.
    if (prev && last && ((prev.x === last.x && last.x === point.x && (last.y-prev.y)*(point.y-last.y) >= 0) || (prev.y === last.y && last.y === point.y && (last.x-prev.x)*(point.x-last.x) >= 0))) result.pop();
    result.push(point);
  }
  return result;
}

// A shared orthogonal visibility grid routes around nodes and label rectangles.
// Labels are obstacles even for their own edge; the deliberate bridge between
// the label's two anchors is added separately beneath its opaque background.
function makeRouter(layout) {
  const obstacles = [...layout.nodes,...layout.edges.map((edge)=>edge.label)].map((rect)=>inflate(rect,6));
  const xs = new Set([16,layout.width-16]), ys = new Set([16,layout.height-16]);
  const add = (p) => { xs.add(p.x); ys.add(p.y); };
  for (const r of [...layout.nodes,...layout.edges.map((edge)=>edge.label)]) {
    xs.add(rounded(r.x-CLEARANCE)); xs.add(rounded(r.x+r.width+CLEARANCE));
    ys.add(rounded(r.y-CLEARANCE)); ys.add(rounded(r.y+r.height+CLEARANCE));
  }
  for (const edge of layout.edges) { add(edge.startEscape); add(edge.endEscape); add(edge.labelStart); add(edge.labelEnd); }
  const xx = [...xs].sort((a,b)=>a-b), yy = [...ys].sort((a,b)=>a-b), cols=xx.length;
  const xid=new Map(xx.map((x,i)=>[x,i])), yid=new Map(yy.map((y,i)=>[y,i]));
  const point = (id) => ({x:xx[id%cols],y:yy[Math.floor(id/cols)]});
  const idOf = (p) => yid.get(p.y)*cols+xid.get(p.x);
  const neighbors = new Map();
  function adjacent(id) {
    if (neighbors.has(id)) return neighbors.get(id);
    const a=point(id), col=id%cols, row=Math.floor(id/cols), found=[];
    if (!obstacles.some((r)=>inside(a,r))) {
      for (const [next,dir] of [[col>0?id-1:-1,1],[col+1<cols?id+1:-1,1],[row>0?id-cols:-1,2],[row+1<yy.length?id+cols:-1,2]]) {
        if (next < 0) continue;
        const b=point(next);
        if (!obstacles.some((r)=>crossesRect(a,b,r))) found.push({next,dir,length:Math.abs(a.x-b.x)+Math.abs(a.y-b.y)});
      }
    }
    neighbors.set(id,found); return found;
  }
  // Small binary heap keeps crowded but valid views responsive without dependencies.
  return (start,end) => {
    const source=idOf(start), target=idOf(end), heap=[], costs=new Map(), previous=new Map();
    const push=(entry)=>{heap.push(entry);let i=heap.length-1;while(i){const p=(i-1)>>1;if(heap[p].score<=entry.score)break;heap[i]=heap[p];i=p;}heap[i]=entry;};
    const pop=()=>{const first=heap[0],last=heap.pop();if(heap.length){let i=0;while(i*2+1<heap.length){let c=i*2+1;if(c+1<heap.length&&heap[c+1].score<heap[c].score)c++;if(heap[c].score>=last.score)break;heap[i]=heap[c];i=c;}heap[i]=last;}return first;};
    const heuristic=(id)=>{const p=point(id);return Math.abs(p.x-end.x)+Math.abs(p.y-end.y);};
    costs.set(source*3,0); push({key:source*3,id:source,dir:0,cost:0,score:heuristic(source)});
    while(heap.length) {
      const current=pop(); if(current.cost!==costs.get(current.key))continue;
      if(current.id===target) {
        const route=[]; let key=current.key;
        while(key!==undefined){route.push(point(Math.floor(key/3)));key=previous.get(key);}
        return simplify(route.reverse());
      }
      for(const step of adjacent(current.id)) {
        const key=step.next*3+step.dir, cost=current.cost+step.length+(current.dir&&current.dir!==step.dir?18:0);
        if(cost>=(costs.get(key)??Infinity))continue;
        costs.set(key,cost);previous.set(key,current.key);push({key,id:step.next,dir:step.dir,cost,score:cost+heuristic(step.next)});
      }
    }
    return null;
  };
}

export function layoutView(view) {
  const maxRank=Math.max(...view.nodes.map((node)=>node.rank));
  const nodes=view.nodes.map((node)=>{const labelLines=wrapLabel(node.label,145);return {...node,width:NODE_WIDTH,height:Math.max(80,labelLines.length*18+44),labelLines};});
  const byId=new Map(nodes.map((node)=>[node.id,node]));
  const edges=view.edges.map((edge)=>{
    const lines=wrapLabel(edge.label || edge.kind), from=byId.get(edge.from),to=byId.get(edge.to);
    return {...edge,adjacent:to.rank===from.rank+1,points:[],label:{x:0,y:0,width:Math.ceil(Math.max(...lines.map(textWidth)))+2*LABEL_PADDING,height:lines.length*16+12,lines}};
  });
  const gaps=Array.from({length:maxRank+1},()=>100);
  for(const edge of edges) {
    const from=byId.get(edge.from),to=byId.get(edge.to);
    if(edge.adjacent || from.rank===to.rank) gaps[from.rank]=Math.max(gaps[from.rank],edge.label.width+80);
  }
  const rankX=[80];for(let rank=1;rank<=maxRank;rank++)rankX[rank]=rankX[rank-1]+NODE_WIDTH+gaps[rank-1];
  const external=edges.filter((edge)=>!edge.adjacent);
  const topHeight=external.reduce((sum,edge)=>sum+edge.label.height+24,40);
  const top=Math.max(100,topHeight+36), rowPitch=Math.max(...nodes.map((node)=>node.height))+90;
  for(const node of nodes){node.x=rankX[node.rank];node.y=top+node.lane*rowPitch;}
  const width=Math.max(900,rankX[maxRank]+NODE_WIDTH+gaps[maxRank]+40);
  // Allocate ports separately on each node side so parallel relationships do not
  // depart from and arrive at an identical pixel.
  const ports=new Map();
  for(const edge of edges) {
    const from=byId.get(edge.from),to=byId.get(edge.to),forward=to.rank>=from.rank;
    edge.startSide=forward?'right':'left';edge.endSide=to.rank===from.rank?'right':forward?'left':'right';
    for(const [node,side,key] of [[from,edge.startSide,'start'],[to,edge.endSide,'end']]){
      const id=node.id+':'+side;if(!ports.has(id))ports.set(id,[]);ports.get(id).push({edge,node,side,key});
    }
  }
  for(const items of ports.values()) items.forEach(({edge,node,side,key},index)=>{
    edge[key]={x:side==='right'?node.x+node.width:node.x,y:rounded(node.y+12+(index+1)*(node.height-24)/(items.length+1))};
    edge[key+'Escape']={x:edge[key].x+(side==='right'?16:-16),y:edge[key].y};
  });
  let externalY=24;
  const placed=[];
  for(const edge of edges) {
    const from=byId.get(edge.from);
    if(edge.adjacent) {
      edge.label.x=rounded(from.x+NODE_WIDTH+(gaps[from.rank]-edge.label.width)/2);
      const ideal=rounded((edge.start.y+edge.end.y-edge.label.height)/2);
      let offset=0;
      while(true){
        const candidates=offset?[ideal+offset,ideal-offset]:[ideal];
        const y=candidates.find((candidate)=>candidate>=top && !placed.some((label)=>intersects({...edge.label,y:candidate},label,16)));
        if(y!==undefined){edge.label.y=y;break;}offset+=16;
      }
    } else {
      edge.label.x=rounded(Math.max(24,Math.min(width-edge.label.width-24,(edge.startEscape.x+edge.endEscape.x-edge.label.width)/2)));
      edge.label.y=externalY;externalY+=edge.label.height+24;
    }
    placed.push(edge.label);
    const left={x:rounded(edge.label.x-10),y:rounded(edge.label.y+edge.label.height/2)},right={x:rounded(edge.label.x+edge.label.width+10),y:rounded(edge.label.y+edge.label.height/2)};
    [edge.labelStart,edge.labelEnd]=edge.end.x>=edge.start.x?[left,right]:[right,left];
  }
  const height=Math.max(500,...nodes.map((node)=>node.y+node.height+60),...edges.map((edge)=>edge.label.y+edge.label.height+60));
  const layout={width,height,nodes,edges};
  const route=makeRouter(layout);
  for(const edge of edges) {
    const before=route(edge.startEscape,edge.labelStart),after=route(edge.labelEnd,edge.endEscape);
    edge.routed=Boolean(before&&after);
    if(edge.routed)edge.points=simplify([edge.start,...before,edge.labelEnd,...after,edge.end]);
  }
  return layout;
}

export function inspectLayout(layout) {
  const notes=[],cells=new Set(),coordinates=new Set();
  const note=(code,subject,evidence,level='error')=>notes.push(finding(code,subject,evidence,['Adjust the view spacing or report the renderer geometry defect.'],level));
  const checkBounds=(rect,subject)=>{if(![rect.x,rect.y,rect.width,rect.height].every(Number.isFinite)||rect.x<0||rect.y<0||rect.x+rect.width>layout.width||rect.y+rect.height>layout.height)note('out-of-bounds',subject,'Rendered geometry extends outside the SVG canvas.');};
  for(let i=0;i<layout.nodes.length;i++) {
    const node=layout.nodes[i],cell=node.rank+':'+node.lane,coordinate=node.x+':'+node.y;
    if(cells.has(cell)||coordinates.has(coordinate))note('overlapping-node-coordinate','node:'+node.id,'Two nodes share an assigned or rendered coordinate.');
    cells.add(cell);coordinates.add(coordinate);checkBounds(node,'node:'+node.id);
    for(const other of layout.nodes.slice(i+1))if(intersects(node,other))note('node-overlap','node:'+node.id,'Node rectangle overlaps '+other.id+'.');
  }
  for(let i=0;i<layout.edges.length;i++) {
    const edge=layout.edges[i],subject='edge:'+edge.id;
    checkBounds(edge.label,subject+':label');
    for(const node of layout.nodes)if(intersects(edge.label,node))note('label-node-conflict',subject,'Label rectangle overlaps '+node.id+'.','warning');
    for(const other of layout.edges.slice(i+1))if(intersects(edge.label,other.label))note('label-placement-conflict',subject,'Label rectangle overlaps '+other.id+'.','warning');
    if(edge.routed===false||edge.points.length<2)note('edge-route-unavailable',subject,'No obstacle-free orthogonal route was found.');
    for(const p of edge.points)checkBounds({...p,width:0,height:0},subject+':path');
    const segments=edge.points.slice(1).map((point,j)=>[edge.points[j],point]);
    if(segments.some(([a,b])=>a.x!==b.x&&a.y!==b.y))note('edge-route-invalid',subject,'An edge segment is not orthogonal.');
    for(const node of layout.nodes)if(segments.some(([a,b])=>crossesRect(a,b,node)))note('edge-node-intersection',subject,'Edge path crosses the interior of '+node.id+'.');
    for(const other of layout.edges)if(edge!==other&&segments.some(([a,b])=>crossesRect(a,b,other.label)))note('label-placement-conflict',subject,'Edge path crosses the label of '+other.id+'.','warning');
  }
  return notes;
}

export function render(view, layout=layoutView(view)) {
  const {width,height}=layout;
  const edges=layout.edges.map((edge)=>'<g class="edge" data-edge="'+escapeHtml(edge.id)+'" data-from="'+escapeHtml(edge.from)+'" data-to="'+escapeHtml(edge.to)+'"><path d="'+edge.points.map((p,index)=>(index?'L ':'M ')+p.x+' '+p.y).join(' ')+'" marker-end="url(#arrow)"/></g>').join('');
  const nodes=layout.nodes.map((node)=>'<g class="node role-'+escapeHtml(node.role)+'" data-node="'+escapeHtml(node.id)+'" tabindex="0" role="button" aria-label="'+escapeHtml(node.label)+'"><rect x="'+node.x+'" y="'+node.y+'" width="'+node.width+'" height="'+node.height+'" rx="14"/><rect class="mark" x="'+(node.x+14)+'" y="'+(node.y+14)+'" width="5" height="'+(node.height-28)+'" rx="3"/><text class="label" x="'+(node.x+25)+'" y="'+(node.y+26)+'">'+node.labelLines.map((line,index)=>'<tspan x="'+(node.x+25)+'" dy="'+(index?18:0)+'">'+escapeHtml(line)+'</tspan>').join('')+'</text><text class="state" x="'+(node.x+25)+'" y="'+(node.y+node.height-18)+'">'+escapeHtml(node.evidence_state)+'</text></g>').join('');
  const labels=layout.edges.map((edge)=>{const label=edge.label;return '<g class="edge-label" data-edge-label="'+escapeHtml(edge.id)+'"><rect x="'+label.x+'" y="'+label.y+'" width="'+label.width+'" height="'+label.height+'" rx="5"/><text x="'+(label.x+LABEL_PADDING)+'" y="'+(label.y+18)+'">'+label.lines.map((line,index)=>'<tspan x="'+(label.x+LABEL_PADDING)+'" dy="'+(index?16:0)+'">'+escapeHtml(line)+'</tspan>').join('')+'</text></g>';}).join('');
  const model = JSON.stringify(view).replace(/</g,'\\u003c');
  return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+escapeHtml(view.title)+'</title><style>:root{--bg:#0b1020;--panel:#111a30;--panel2:#17233e;--ink:#e8edf8;--muted:#a7b3ca;--line:#697899;--edge:#9fb0d4;--accent:#54d6bb;--grid:rgba(159,176,212,.09)}[data-theme="light"]{--bg:#f4f7fc;--panel:#fff;--panel2:#edf2fb;--ink:#15223a;--muted:#53627d;--line:#8290a9;--edge:#536e9e;--accent:#087f6d}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif}header{display:flex;justify-content:space-between;gap:18px;padding:26px 34px;border-bottom:1px solid var(--grid)}h1{font-size:24px;margin:0 0 6px}p{margin:0;color:var(--muted)}.source{font:12px ui-monospace,monospace;margin-top:10px;color:var(--accent)}button{padding:9px 12px;background:var(--panel2);color:var(--ink);border:1px solid var(--grid);border-radius:9px}.layout{display:grid;grid-template-columns:minmax(0,1fr) 330px}.diagram{min-width:0;padding:24px}.card{width:100%;min-width:0;background:var(--panel);border:1px solid var(--grid);border-radius:18px;overflow:auto}svg{display:block;background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:29px 29px}.edge path{fill:none;stroke:var(--edge);stroke-width:2}.edge-label{pointer-events:none}.edge-label rect{fill:var(--panel)}.edge-label text{fill:var(--muted);font:12px ui-monospace,monospace}.card:focus-visible,.node:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.node{cursor:pointer}.node rect:first-child{fill:var(--panel2);stroke:var(--line);stroke-width:1.5}.node.selected rect:first-child{stroke:var(--accent);stroke-width:3}.label{fill:var(--ink);font-size:14px;font-weight:750}.state{fill:var(--muted);font-size:11px;letter-spacing:.06em}.mark{fill:var(--accent)}.role-human .mark{fill:#f7b955}.role-module .mark{fill:#6ba9ff}.role-agent .mark{fill:#c58cff}.role-tool .mark{fill:#54d6bb}.role-state-store .mark{fill:#74d58a}.role-external .mark{fill:#fa8ca4}.sidebar{padding:26px;background:var(--panel);border-left:1px solid var(--grid)}.empty{color:var(--muted)}.tag{display:inline-block;padding:3px 8px;margin:8px 5px 12px 0;border-radius:99px;background:var(--panel2);font-size:12px;color:var(--muted)}.passport h3{font-size:21px;margin:0 0 6px}.passport h4{font-size:12px;text-transform:uppercase;color:var(--muted);margin:20px 0 6px}.passport ul{padding-left:18px;font:12px/1.45 ui-monospace,monospace}@media(max-width:920px){.layout{grid-template-columns:1fr}.sidebar{border-left:0;border-top:1px solid var(--grid)}header{flex-direction:column}}</style><body data-theme="'+escapeHtml(view.theme === 'light' ? 'light' : 'dark')+'"><header><div><h1>'+escapeHtml(view.title)+'</h1><p>'+escapeHtml(view.purpose.decision)+' — for '+escapeHtml(view.purpose.audience)+'.</p><div class="source">Derived from '+escapeHtml(view.source.case_id)+' · SHA-256 '+escapeHtml(view.source.case_digest.slice(0,12))+'… · '+escapeHtml(view.source.case_artifact)+'</div></div><button id="theme">Toggle theme</button></header><main class="layout"><section class="diagram"><div class="card" tabindex="0" role="region" aria-label="Scrollable architecture diagram"><svg viewBox="0 0 '+width+' '+height+'" width="'+width+'" height="'+height+'"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="currentColor"/></marker></defs>'+edges+nodes+labels+'</svg></div></section><aside class="sidebar"><h2>Architecture Passport</h2><div id="passport" class="empty">Select a responsibility to see its scope, evidence state, and source anchors.</div></aside></main><script>const view='+model+';const p=document.getElementById("passport");const esc=(x)=>String(x).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");const activateNode=(el)=>{const n=view.nodes.find((x)=>x.id===el.dataset.node);document.querySelectorAll(".node").forEach((x)=>x.classList.toggle("selected",x===el));p.className="passport";p.innerHTML="<h3>"+esc(n.label)+"</h3><span class=tag>"+esc(n.role)+"</span><span class=tag>"+esc(n.evidence_state)+"</span><p>"+esc(n.summary)+"</p><h4>Source anchors</h4><ul>"+n.source_refs.map((r)=>"<li>"+esc(r)+"</li>").join("")+"</ul>"};document.querySelectorAll(".node").forEach((el)=>{el.addEventListener("click",()=>activateNode(el));el.addEventListener("keydown",(event)=>{if(event.key==="Enter"||event.key===" "){event.preventDefault();activateNode(el);}});});document.getElementById("theme").addEventListener("click",()=>document.body.dataset.theme=document.body.dataset.theme==="dark"?"light":"dark");</script></body></html>';
}

function duplicateCoordinates(nodes) {
  const cells=new Set();
  return Array.isArray(nodes)&&nodes.some((node)=>{
    if(!obj(node)||!Number.isInteger(node.rank)||!Number.isInteger(node.lane))return false;
    const cell=node.rank+':'+node.lane;if(cells.has(cell))return true;cells.add(cell);return false;
  });
}

export function verifySource(view,bytes){
 const diagnostics=[];let c;try{c=JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/,''));}catch{ return [finding('invalid-case','source','Source Case is not JSON.',['Supply the exact native Case JSON.'])]; }
 if(c.case_id!==view.source.case_id||c.format!=='cd-architecture-case/v1')diagnostics.push(finding('case-identity-mismatch','source','Case identity differs.',['Re-export the view from this Case.']));
 if(createHash('sha256').update(bytes).digest('hex')!==view.source.case_digest.toLowerCase())diagnostics.push(finding('case-digest-mismatch','source','The exact Case bytes differ from the view digest.',['Export the Case and view together, then bind these exact bytes.']));
 function anchored(ref){if(!ref.startsWith('case.'))return false;let value=c,remainder=ref.slice(5);while(remainder){if(Array.isArray(value)){const match=value.map((v,i)=>({v,k:String(v?.id??i)})).filter(({k})=>remainder===k||remainder.startsWith(k+'.')).sort((a,b)=>b.k.length-a.k.length)[0];if(!match)return false;value=match.v;remainder=remainder.slice(match.k.length).replace(/^\./,'');}else if(obj(value)){const match=Object.keys(value).filter(k=>remainder===k||remainder.startsWith(k+'.')).sort((a,b)=>b.length-a.length)[0];if(!match)return false;value=value[match];remainder=remainder.slice(match.length).replace(/^\./,'');}else return false;}return value!==undefined&&value!==null;}
 for(const item of [...view.nodes,...view.edges])for(const ref of item.source_refs)if(!anchored(ref))diagnostics.push(finding('missing-case-anchor',item.id,ref+' does not resolve in the supplied Case.',['Correct the Case anchor before claiming a bound view.']));
 return diagnostics;
}
async function regularPath(value){
 let current=path.resolve(value);while(true){try{const info=await lstat(current);if(info.isSymbolicLink())throw Error('Linked paths are not supported: '+current);}catch(e){if(e.code!=='ENOENT')throw e;}const parent=path.dirname(current);if(parent===current)break;current=parent;}
}
async function atomicHtml(output,content,inputs){
 await regularPath(output);for(const input of inputs){await regularPath(input);if(path.resolve(input).toLowerCase()===path.resolve(output).toLowerCase())throw Error('Output must differ from all input artifacts.');try{const [a,b]=await Promise.all([stat(input),stat(output)]);if(a.dev===b.dev&&a.ino===b.ino)throw Error('Output aliases an input artifact.');}catch(e){if(e.code!=='ENOENT')throw e;}}
 await mkdir(path.dirname(path.resolve(output)),{recursive:true});const temporary=path.join(path.dirname(path.resolve(output)),'.egdod-'+randomUUID()+'.tmp');
 try{const handle=await open(temporary,'wx');try{await handle.writeFile(content,'utf8');await handle.sync();}finally{await handle.close();}await rename(temporary,output);}finally{await unlink(temporary).catch(e=>{if(e.code!=='ENOENT')throw e;});}
}
async function main() {
 await regularPath(process.argv[1]);
 const args=process.argv.slice(2),caseIndex=args.indexOf('--case');let caseFile=null;if(caseIndex>=0){caseFile=args[caseIndex+1];if(!caseFile)throw Error('--case needs a path.');args.splice(caseIndex,2);}
 const [command,input,output]=args;
 if(!['validate','render','visual-check'].includes(command)||!input||args.length!==(command==='render'?3:2))throw Error('Usage: validate <view.json> [--case <case.json>] | render <view.json> <output.html> [--case <case.json>] | visual-check <view.json> [--case <case.json>]');
 await regularPath(input);if(caseFile)await regularPath(caseFile);
 const view=JSON.parse((await readFile(input,'utf8')).replace(/^\uFEFF/,'')),diagnostics=validate(view);
 if(!diagnostics.some(x=>x.level==='error')&&caseFile)diagnostics.push(...verifySource(view,await readFile(caseFile)));
 const result={format:'cd-architecture-view-diagnostics/v1',command,view_id:view?.view_id||null,source_binding:caseFile?'checked-exact-bytes-and-anchors':'not-checked-shape-only',valid:!diagnostics.some(x=>x.level==='error'),diagnostics};
 if(command==='visual-check')result.geometry_preflight={node_count:view?.nodes?.length||0,edge_count:view?.edges?.length||0,duplicate_coordinates:duplicateCoordinates(view?.nodes)};
 if(!result.valid){console.log(JSON.stringify(result,null,2));process.exitCode=1;return;}
 if(command==='validate'){console.log(JSON.stringify(result,null,2));return;}
 const layout=layoutView(view),geometryNotes=inspectLayout(layout);result.diagnostics.push(...geometryNotes);result.valid=!result.diagnostics.some(x=>x.level==='error');
 if(command==='visual-check'){
 result.geometry_preflight={node_count:view.nodes.length,edge_count:view.edges.length,width:layout.width,height:layout.height,duplicate_coordinates:duplicateCoordinates(view.nodes),node_overlaps:geometryNotes.filter(x=>x.code==='node-overlap').length,edge_node_intersections:geometryNotes.filter(x=>x.code==='edge-node-intersection').length,label_conflicts:geometryNotes.filter(x=>['label-placement-conflict','label-node-conflict'].includes(x.code)).length,out_of_bounds:geometryNotes.filter(x=>x.code==='out-of-bounds').length};
 console.log(JSON.stringify({...result,visual_review:'pending-human-render-inspection',note:'Geometry preflight checks rectangles and routes; it does not prove architecture semantics or runtime behavior.'},null,2));if(!result.valid)process.exitCode=1;return;
 }
 if(!result.valid){console.log(JSON.stringify(result,null,2));process.exitCode=1;return;}
 const banner='<p role="note">Source binding: '+(caseFile?'exact Case bytes and anchors checked; semantic review still required':'not checked; source identity and anchor syntax only')+'.</p>';
 await atomicHtml(output,render(view,layout).replace('<main class="layout">',banner+'<main class="layout">'),[input,...(caseFile?[caseFile]:[])]);
 console.log(JSON.stringify({...result,output:path.resolve(output),rendered:'standalone-local-html',visual_review:'pending-human-render-inspection'},null,2));
}
if(process.argv[1]&&import.meta.url===pathToFileURL(await realpath(process.argv[1])).href)main().catch(error=>{console.error(JSON.stringify({format:'cd-architecture-view-diagnostics/v1',valid:false,diagnostics:[finding('renderer-error','runtime',error.message,['Correct the input or report the renderer defect.'])]},null,2));process.exitCode=1;});
