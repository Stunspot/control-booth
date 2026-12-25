'use strict';
const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let spec = null, layer = 0, rotation = 0, selectedCell = null, fingerprint = '', storageKey = '', viewKey = '', launcherSelectionKey = '', loadSerial = 0;
let progress = {inventory:{}, layers:[]};
const example = {format:'gridmason-build-spec/v1',schema_version:1,artifact_id:'example-well',title:'Village well · example',target:{edition:'java',game_version:'illustrative only',environment:'vanilla',loader_or_server:null},coordinate_frame:{x:'east-positive',y:'up-positive',z:'south-positive',anchor:'minimum-corner'},origin:{x:100,y:64,z:200},size:{x:5,y:4,z:5},air_policy:'omit',palette:[{key:'STONE',block_id:'minecraft:stone',states:{},swatch:'#8A9389'},{key:'OAK',block_id:'minecraft:oak_planks',states:{},swatch:'#BD965D'}],placements:[],unsupported:['entities','block_entities','world_actions','native_formats'],provenance:{basis:'Explicit illustrative formal placements',evidence_status:'REPORTED',notes:'Diagram teaching example only; version properties unverified'}};
for(let x=0;x<5;x++) for(let z=0;z<5;z++) if(x===0||z===0||x===4||z===4) example.placements.push({x:x,y:0,z:z,palette:'STONE'});
for(let y=1;y<3;y++) for(const x of [0,4]) for(const z of [0,4]) example.placements.push({x:x,y:y,z:z,palette:'OAK'});
for(let x=0;x<5;x++) for(let z=0;z<5;z++) example.placements.push({x:x,y:3,z:z,palette:'OAK'});
function note(message){$('notice').textContent=message;}
const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const canonical = value => Array.isArray(value) ? '['+value.map(canonical).join(',')+']' : isRecord(value) ? '{'+Object.keys(value).sort().map(key=>JSON.stringify(key)+':'+canonical(value[key])).join(',')+'}' : JSON.stringify(value);
async function sha256Text(text){const bytes=new TextEncoder().encode(text);return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');}
function rememberSelectedBuild(value,kind){if(!launcherSelectionKey)return;try{localStorage.setItem(launcherSelectionKey,JSON.stringify({format:'gridmason-last-selection/v1',kind,spec:value}));}catch(e){note('This build is open now, but browser storage could not save it for return. Reopen it with Open a prepared build after closing this page.');}}
function validSpec(s){
  if(!isRecord(s)||s.format!=='gridmason-build-spec/v1'||s.schema_version!==1||!isRecord(s.size)||!isRecord(s.origin)||!Array.isArray(s.placements)||!Array.isArray(s.palette)) throw Error('Choose a canonical Gridmason Build Spec v1 JSON file.');
  if(typeof s.artifact_id!=='string'||!/^[a-z0-9][a-z0-9-]{0,62}$/.test(s.artifact_id)||typeof s.title!=='string'||!s.title.trim()||s.title.length>120) throw Error('Invalid artifact identity or title.');
  if(!isRecord(s.target)||!['java','bedrock'].includes(s.target.edition)||typeof s.target.game_version!=='string'||!s.target.game_version.trim()||!isRecord(s.coordinate_frame)||s.coordinate_frame.x!=='east-positive'||s.coordinate_frame.y!=='up-positive'||s.coordinate_frame.z!=='south-positive'||s.coordinate_frame.anchor!=='minimum-corner'||s.air_policy!=='omit') throw Error('Invalid target or coordinate frame.');
  for(const axis of ['x','y','z']) if(!Number.isInteger(s.size[axis])||s.size[axis]<1||s.size[axis]>128||!Number.isInteger(s.origin[axis])||Math.abs(s.origin[axis])>2147483647) throw Error('Invalid dimensions or origin.');
  if(s.size.x*s.size.y*s.size.z>65536||s.size.x*s.size.z>4096||s.placements.length<1||s.placements.length>65536||s.palette.length<1||s.palette.length>256) throw Error('This plan exceeds the diagram limits or contains no placements.');
  const keys = new Set(), identities = new Set();
  for(const p of s.palette){
    if(!isRecord(p)||typeof p.key!=='string'||!/^[A-Z][A-Z0-9_]{0,11}$/.test(p.key)||typeof p.swatch!=='string'||!/^#[0-9A-F]{6}$/.test(p.swatch)||typeof p.block_id!=='string'||!p.block_id.match(/^[a-z0-9_.-]+:[a-z0-9_./-]+$/)||!isRecord(p.states)) throw Error('Invalid palette entry.');
    for(const [key,value] of Object.entries(p.states)) if(!/^[a-z][a-z0-9_]{0,31}$/.test(key)||typeof value!=='string'||!/^[-a-z0-9_.]{1,64}$/.test(value)) throw Error('Invalid block state.');
    const identity=p.block_id+canonical(p.states);
    if(keys.has(p.key)||identities.has(identity)) throw Error('Duplicate palette key or block state.');
    keys.add(p.key);identities.add(identity);
  }
  const seen = new Set();
  for(const p of s.placements){
    if(!isRecord(p)||!keys.has(p.palette)||['x','y','z'].some(a=>!Number.isInteger(p[a])||p[a]<0||p[a]>=s.size[a])) throw Error('Invalid placement.');
    const id=[p.x,p.y,p.z].join(',');if(seen.has(id))throw Error('Duplicate placement.');seen.add(id);
  }
  if(!Array.isArray(s.unsupported)||!isRecord(s.provenance)||typeof s.provenance.basis!=='string'||typeof s.provenance.notes!=='string'||typeof s.provenance.evidence_status!=='string') throw Error('Invalid plan provenance or limitations.');
}
function checkedProgress(value, plan){
  if(!isRecord(value)||!isRecord(value.inventory)||!Array.isArray(value.layers)) throw Error('Progress values are invalid.');
  const keys=new Set(plan.palette.map(p=>p.key));
  const inventory={};
  for(const [key,count] of Object.entries(value.inventory)){
    if(!keys.has(key)||!Number.isSafeInteger(count)||count<0) throw Error('Progress inventory contains an invalid palette key or count.');
    inventory[key]=count;
  }
  if(value.layers.some(y=>!Number.isInteger(y)||y<0||y>=plan.size.y)) throw Error('Progress contains an invalid layer.');
  return {inventory,layers:[...new Set(value.layers)].sort((a,b)=>a-b)};
}
function countsFor(predicate){
  const counts={};for(const p of spec.placements)if(predicate(p))counts[p.palette]=(counts[p.palette]||0)+1;return counts;
}
function nextUnchecked(){for(let y=0;y<spec.size.y;y++)if(!progress.layers.includes(y))return y;return null;}
function sliceIcon(y){
  const cols=Math.min(spec.size.x,6),rows=Math.min(spec.size.z,6),cells=new Map();
  for(const p of spec.placements)if(p.y===y)cells.set(Math.floor(p.x*cols/spec.size.x)+','+Math.floor(p.z*rows/spec.size.z),p.palette);
  const colors=new Map(spec.palette.map(p=>[p.key,p.swatch]));
  let marks='';for(let z=0;z<rows;z++)for(let x=0;x<cols;x++){const key=cells.get(x+','+z);if(key)marks+='<rect x="'+(x*7)+'" y="'+(z*7)+'" width="6" height="6" fill="'+colors.get(key)+'"/>';}
  return '<svg class="stage-mini" viewBox="0 0 '+(cols*7)+' '+(rows*7)+'" aria-hidden="true" focusable="false">'+marks+'</svg>';
}
function persist(){try{localStorage.setItem(storageKey,JSON.stringify(progress));}catch(e){note('Browser storage is unavailable. Export layer preparation notes to keep them.');}}
function persistView(){if(!viewKey||!spec)return;try{localStorage.setItem(viewKey,JSON.stringify({layer,rotation,selectedCell,zoom:Number($('zoom').value),underlay:$('underlay').checked}));}catch(e){note('Browser view storage is unavailable. Your selected layer will not resume after closing this tab.');}}
async function load(s,kind){
  validSpec(s);
  const serial=++loadSerial;
  const bytes=new TextEncoder().encode(canonical(s));
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
  if(serial!==loadSerial)return;
  const key='gridmason-progress-'+digest, view='gridmason-view-'+digest;
  let saved={inventory:{},layers:[]},savedInvalid=false, savedView=null;
  try{const raw=localStorage.getItem(key);if(raw)saved=checkedProgress(JSON.parse(raw),s);}catch(e){savedInvalid=true;}
  try{const rawView=localStorage.getItem(view);if(rawView){const candidate=JSON.parse(rawView);if(isRecord(candidate)&&Number.isInteger(candidate.layer)&&candidate.layer>=0&&candidate.layer<s.size.y&&Number.isInteger(candidate.rotation)&&candidate.rotation>=0&&candidate.rotation<4)savedView=candidate;}}catch(e){}
  spec=s;fingerprint=digest;storageKey=key;viewKey=view;progress=saved;layer=savedView?.layer??0;rotation=savedView?.rotation??0;selectedCell=savedView?.selectedCell&&Number.isInteger(savedView.selectedCell.x)&&Number.isInteger(savedView.selectedCell.z)&&savedView.selectedCell.x>=0&&savedView.selectedCell.x<s.size.x&&savedView.selectedCell.z>=0&&savedView.selectedCell.z<s.size.z?{x:savedView.selectedCell.x,y:layer,z:savedView.selectedCell.z}:null;
  $('title').textContent=s.title;
  $('context').textContent=(s.target?.edition||'unknown edition')+' / '+(s.target?.game_version||'version unknown')+' · origin '+s.origin.x+', '+s.origin.y+', '+s.origin.z;
  $('plan-state').textContent=kind==='compiled'?'COMPILER PRODUCED STATIC PLAN':kind==='example'?'ILLUSTRATIVE EXAMPLE':'IMPORTED SPEC · DIAGRAM CHECKS';
  $('source-hint').textContent=kind==='example'?'Showing an illustrative well. Choose a compiled Build Pack or approved Build Spec to continue.':kind==='compiled'?'Exact placements are embedded in this portable pack.':'Build Spec loaded; use the native compiler for full validation.';
  $('provenance').innerHTML='<p><strong>Basis:</strong> '+esc(s.provenance.basis)+' · <strong>Evidence:</strong> '+esc(s.provenance.evidence_status)+'</p><p>'+esc(s.provenance.notes)+'</p><p>Layer marks are browser preparation notes based on this static plan. Material totals show what the design calls for, not owned stock. No Minecraft connection, automatic inventory readback, native schematic or in-world verification.</p>';
  $('footer').textContent='STATIC PLAN · '+s.placements.length+' placements · unsupported: '+s.unsupported.join(', ')+'. No in-world verification.';
  $('underlay').checked=savedView?.underlay!==false;
  render();if(Number.isInteger(savedView?.zoom)&&savedView.zoom>=18&&savedView.zoom<=100){$('zoom').value=savedView.zoom;$('grid').style.setProperty('--cell',savedView.zoom+'px');}else fit();drawOverview();persistView();
  note(savedInvalid?'Saved preparation state was invalid; start fresh or restore an export.':kind==='example'?'Illustrative placements loaded. Open a Build Spec to use your own plan.':kind==='compiled'?'Compiled static plan loaded. Canonical placements are preserved.':'Spec imported for diagram viewing. Run native compiler verification separately.');
}
function render(){
  if(!spec)return;
  const active=countsFor(p=>p.y===layer), remaining=countsFor(p=>!progress.layers.includes(p.y));
  const placed=spec.placements.filter(p=>p.y===layer);
  const next=nextUnchecked(), complete=progress.layers.length;
  $('progress').textContent=complete+' of '+spec.size.y+' layers marked done by you';
  $('progress-fill').style.width=(100*complete/spec.size.y)+'%';
  $('jump-next').disabled=next===null;
  $('next-head').textContent=next===null?'All layers marked done':'Layer '+next+' is next';
  $('next-sub').textContent=next===null?'This is your preparation record, not world verification.':'World Y '+(spec.origin.y+next)+' · '+spec.placements.filter(p=>p.y===next).length+' planned blocks · jump into the plan';
  $('stages').innerHTML=Array.from({length:spec.size.y},(_,y)=>{
    const n=spec.placements.filter(p=>p.y===y).length, done=progress.layers.includes(y), current=y===layer;
    return '<div class="stage '+(current?'is-current ':'')+(done?'is-done':'')+'"><button type="button" data-layer="'+y+'" '+(current?'aria-current="step"':'')+'><span class="stage-index">'+String(y+1).padStart(2,'0')+'</span>'+sliceIcon(y)+'<span class="stage-copy"><strong>Layer '+y+'</strong><small>World Y '+(spec.origin.y+y)+' · '+n+' blocks</small></span><span class="stage-status">'+(done?'✓':'→')+'</span></button><label><input type="checkbox" data-done="'+y+'" '+(done?'checked':'')+' aria-label="Mark layer '+y+' done">Done</label></div>';
  }).join('');
  $('layer-title').textContent='Layer '+layer+' · world Y '+(spec.origin.y+layer);
  $('layer-index').textContent=(layer+1)+' / '+spec.size.y;
  $('previous').disabled=layer===0;$('next').disabled=layer===spec.size.y-1;
  $('count').textContent=placed.length+' planned blocks on this layer';
  const shortage=Object.keys(active).reduce((total,key)=>total+Math.max(0,active[key]-(Number(progress.inventory[key])||0)),0);
  $('layer-readiness').textContent=placed.length===0?'No placements on this slice':'Exact placements from the selected build; no world or stock readback';
  $('layer-readiness').classList.remove('is-short');
  $('orientation').textContent=['N ↑ · X → · Z ↓','E ↑ · Z → · X ↑','S ↑ · X ← · Z ↑','W ↑ · Z ← · X ↓'][rotation];
  const w=rotation%2?spec.size.z:spec.size.x,h=rotation%2?spec.size.x:spec.size.z;
  $('measurement').textContent='VIEW '+w+' × '+h+' · canonical X 0–'+(spec.size.x-1)+' / Z 0–'+(spec.size.z-1)+' · +Y up';
  renderGrid(placed,w,h);
  drawOverview();
  renderMaterials(active,remaining);
  inspectCell();
  document.querySelectorAll('[data-layer]').forEach(b=>b.onclick=()=>chooseLayer(Number(b.dataset.layer),true));
  document.querySelectorAll('[data-done]').forEach(b=>b.onchange=()=>{const y=Number(b.dataset.done);progress.layers=b.checked?[...new Set([...progress.layers,y])]:progress.layers.filter(n=>n!==y);persist();render();document.querySelector('[data-done="'+y+'"]').focus();});
}
function chooseLayer(y,refocus){
  if(!spec||y<0||y>=spec.size.y)return;
  layer=y;selectedCell=null;render();
  persistView();
  if(refocus)document.querySelector('[data-layer="'+y+'"]').focus();
}
function renderGrid(placed,w,h){
  const at=new Map(placed.map(p=>[p.x+','+p.z,p]));
  const below=new Map(spec.placements.filter(p=>p.y===layer-1).map(p=>[p.x+','+p.z,p]));
  const palette=new Map(spec.palette.map(p=>[p.key,p]));
  const ghost=$('underlay').checked;
  let html='';
  for(let row=0;row<h;row++)for(let col=0;col<w;col++){
    let x,z;if(rotation===0){x=col;z=row;}else if(rotation===1){x=spec.size.x-1-row;z=col;}else if(rotation===2){x=spec.size.x-1-col;z=spec.size.z-1-row;}else{x=row;z=spec.size.z-1-col;}
    const p=at.get(x+','+z),under=below.get(x+','+z),isGhost=ghost&&!p&&under;
    const label=(p?p.palette:'Omitted air')+' at local '+x+', '+layer+', '+z+(isGhost?'; '+under.palette+' on layer below':'');
    html+='<button type="button" class="cell '+(p?'placed':'air')+(isGhost?' has-underlay':'')+(selectedCell?.x===x&&selectedCell?.z===z?' selected-cell':'')+'" style="--swatch:'+(p?palette.get(p.palette).swatch:'transparent')+';--below:'+(isGhost?palette.get(under.palette).swatch:'transparent')+'" data-x="'+x+'" data-z="'+z+'" aria-label="'+esc(label)+'" title="'+esc(label)+'"><span>'+(p?esc(p.palette.slice(0,3)):isGhost?'◦':'')+'</span></button>';
  }
  $('grid').style.gridTemplateColumns='repeat('+w+',var(--cell))';
  $('grid').innerHTML=html;
  $('grid').style.setProperty('--cell',$('zoom').value+'px');
  $('legend').innerHTML=spec.palette.map(p=>'<span><i style="background:'+p.swatch+'"></i><b>'+esc(p.key)+'</b><small>'+esc(p.block_id)+'</small></span>').join('')+(ghost&&layer>0?'<span class="underlay-key"><i>◦</i><small>Block below; no placement here</small></span>':'');
  document.querySelectorAll('.cell').forEach(b=>b.onclick=()=>{selectedCell={x:Number(b.dataset.x),y:layer,z:Number(b.dataset.z)};persistView();inspectCell();});
}
function inspectCell(){
  if(!selectedCell||selectedCell.y!==layer){$('inspector-title').textContent='Choose a cell';$('cell-info').innerHTML='<p>Select a square in the plan to pin its exact local and world coordinate, block ID and state.</p>';return;}
  const {x,y,z}=selectedCell,p=spec.placements.find(p=>p.x===x&&p.y===y&&p.z===z),entry=spec.palette.find(e=>e.key===p?.palette);
  $('inspector-title').textContent=entry?entry.key:'Omitted air';
  $('cell-info').innerHTML='<div class="coordinate-pair"><div><span>LOCAL X / Y / Z</span><strong>'+x+' / '+y+' / '+z+'</strong></div><div><span>WORLD X / Y / Z</span><strong>'+(spec.origin.x+x)+' / '+(spec.origin.y+y)+' / '+(spec.origin.z+z)+'</strong></div></div><p class="block-id">'+esc(entry?.block_id||'No planned placement at this coordinate')+'</p>'+(entry?'<div class="state-map"><span>STATE MAP</span><code>'+esc(JSON.stringify(entry.states))+'</code></div>':'<p>Omitted air never means remove an existing world block.</p>');
  document.querySelectorAll('.cell').forEach(b=>b.classList.toggle('selected-cell',x===Number(b.dataset.x)&&z===Number(b.dataset.z)));
}
function renderMaterials(active,remaining){
  const all=countsFor(()=>true);
  const rows=spec.palette.filter(p=>all[p.key]).map(p=>{
    const need=active[p.key]||0,rest=remaining[p.key]||0;
    return '<div class="material"><div class="material-identity"><i style="background:'+p.swatch+'"></i><div><strong>'+esc(p.key)+'</strong><small>'+esc(p.block_id)+'</small>'+(Object.keys(p.states||{}).length?'<small>'+esc(JSON.stringify(p.states))+'</small>':'')+'</div></div><div class="material-numbers"><div><span>THIS LAYER</span><strong>'+need+'</strong></div><div><span>UNCHECKED PLAN</span><strong>'+rest+'</strong></div></div><div class="material-state">'+(need===0?'Not used on this layer':'Gather '+need+' for this layer; no inventory is assumed')+'</div></div>';
  });
  $('material-table').innerHTML=rows.join('');
  $('supply-summary').textContent='Exact planned block counts only. This folio does not ask you to enter stock or infer a shortage; use an assistant-supported, sourced inventory artifact when one is available.';
}
function drawOverview(){
  const canvas=$('overview');if(!canvas||!spec)return;
  const rect=canvas.getBoundingClientRect(),dpr=Math.max(1,window.devicePixelRatio||1),W=Math.max(260,rect.width),H=Math.max(160,rect.height);
  canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
  const ctx=canvas.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,W,H);
  const availableW=Math.max(1,W-40),availableH=Math.max(1,H-44);
  const scale=Math.max(0.5,Math.min(36,availableW*2/(spec.size.x+spec.size.z),availableH/(0.26*(spec.size.x+spec.size.z)+spec.size.y*0.86)));
  const dx=scale,dy=scale*0.52,dh=scale*0.86;
  // Fit the true projected bounds, including the selected plane, inside the canvas.
  const minProjectedX=-spec.size.z*dx/2,maxProjectedX=spec.size.x*dx/2;
  const minProjectedY=-spec.size.y*dh,maxProjectedY=(spec.size.x+spec.size.z)*dy/2;
  const ox=(W-(maxProjectedX-minProjectedX))/2-minProjectedX;
  const oy=(H-(maxProjectedY-minProjectedY))/2-minProjectedY;
  const project=(x,y,z)=>({x:ox+(x-z)*dx/2,y:oy+(x+z)*dy/2-y*dh});
  const colors=new Map(spec.palette.map(item=>[item.key,item.swatch]));
  const ordered=[...spec.placements].sort((a,b)=>(a.x+a.z-a.y)-(b.x+b.z-b.y)||a.x-b.x||a.z-b.z);
  function poly(points,fill,stroke){ctx.beginPath();ctx.moveTo(points[0].x,points[0].y);for(const q of points.slice(1))ctx.lineTo(q.x,q.y);ctx.closePath();ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=.55;ctx.stroke();}}
  for(const p of ordered){
    const a=project(p.x,p.y+1,p.z),b=project(p.x+1,p.y+1,p.z),c=project(p.x+1,p.y+1,p.z+1),d=project(p.x,p.y+1,p.z+1),drop=p.y*dh;
    const tone=colors.get(p.palette)||'#87918c';
    poly([d,c,{x:c.x,y:c.y+dh},{x:d.x,y:d.y+dh}],tone+'bb','#1118');
    poly([b,c,{x:c.x,y:c.y+dh},{x:b.x,y:b.y+dh}],tone+'88','#1118');
    poly([a,b,c,d],tone,'#1119');
  }
  const y=layer+1,plane=[project(0,y,0),project(spec.size.x,y,0),project(spec.size.x,y,spec.size.z),project(0,y,spec.size.z)];
  ctx.beginPath();ctx.moveTo(plane[0].x,plane[0].y);for(const q of plane.slice(1))ctx.lineTo(q.x,q.y);ctx.closePath();ctx.strokeStyle='#ffb44e';ctx.lineWidth=2;ctx.setLineDash([5,3]);ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle=getComputedStyle(document.querySelector('.overview-panel')).getPropertyValue('--ink');ctx.font='11px Consolas,monospace';ctx.fillText('Y '+(spec.origin.y+layer)+' selected',10,18);
  $('overview-readout').textContent=spec.placements.length.toLocaleString()+' planned placements · '+spec.size.x+' × '+spec.size.y+' × '+spec.size.z+' bounds';
}
function fit(){
  if(!spec)return;
  const w=rotation%2?spec.size.z:spec.size.x;
  const width=$('grid-scroll').clientWidth-44;
  const size=Math.max(18,Math.min(100,Math.floor(width/w)-3));
  $('zoom').value=size;$('grid').style.setProperty('--cell',size+'px');
}
$('open-spec').onclick=()=>$('import').click();
$('restore-button').onclick=()=>$('restore').click();
$('example').onclick=()=>load(example,'example').catch(e=>note(e.message));
$('import').onchange=async e=>{try{const file=e.target.files?.[0];if(!file)return;const body=await file.text();let selected,kind;if(/\.html?$/i.test(file.name)||/^\s*<!doctype html|^\s*<html/i.test(body)){const doc=new DOMParser().parseFromString(body,'text/html'),payload=doc.getElementById('spec-data');if(!payload)throw Error('That HTML file has no embedded Gridmason Build Spec. Choose a compiled Build Pack HTML.');selected=JSON.parse(payload.textContent);kind=doc.querySelector('meta[name=\"gridmason-pack\"]')?.content==='gridmason-build-pack/v1'?'compiled':'imported';}else{selected=JSON.parse(body);kind='imported';}await load(selected,kind);rememberSelectedBuild(selected,kind);}catch(error){note(error.message);}e.target.value='';};
$('previous').onclick=()=>chooseLayer(layer-1,false);
$('next').onclick=()=>chooseLayer(layer+1,false);
$('jump-next').onclick=()=>chooseLayer(nextUnchecked(),false);
$('rotate-left').onclick=()=>{rotation=(rotation+3)%4;persistView();render();};
$('rotate-right').onclick=()=>{rotation=(rotation+1)%4;persistView();render();};
$('underlay').onchange=()=>{if(spec)renderGrid(spec.placements.filter(p=>p.y===layer),rotation%2?spec.size.z:spec.size.x,rotation%2?spec.size.x:spec.size.z);inspectCell();persistView();};
$('zoom').oninput=()=>{$('grid').style.setProperty('--cell',$('zoom').value+'px');persistView();};
$('fit').onclick=()=>{fit();persistView();};
$('skin').value='obsidian';try{const savedSkin=localStorage.getItem('gridmason-skin');if(['obsidian','hearth','biome'].includes(savedSkin))$('skin').value=savedSkin;}catch(e){}
document.body.dataset.skin=$('skin').value;
$('skin').onchange=()=>{document.body.dataset.skin=$('skin').value;try{localStorage.setItem('gridmason-skin',$('skin').value);}catch(e){}drawOverview();};
$('print').onclick=()=>window.print();
window.addEventListener('resize',()=>{if(spec)drawOverview();});
$('export').onclick=()=>{
  if(!spec)return note('Open a Build Spec first.');
  const payload={format:'gridmason-workspace-progress/v1',spec_fingerprint:fingerprint,artifact_id:spec.artifact_id,inventory:progress.inventory,layers:progress.layers};
  const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=spec.artifact_id+'-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
$('restore').onchange=async e=>{
  try{
    if(!spec)throw Error('Open the matching spec first.');
    if(!e.target.files?.[0])return;
    const p=JSON.parse(await e.target.files[0].text());
    if(p.format!=='gridmason-workspace-progress/v1'||p.spec_fingerprint!==fingerprint||p.artifact_id!==spec.artifact_id)throw Error('This progress does not match the exact spec.');
    progress=checkedProgress(p,spec);persist();render();note('Matching preparation state restored. Canonical placements remain unchanged.');
  }catch(error){note(error.message);}e.target.value='';
};
async function startWorkspace(){
  try{
    const embedded=JSON.parse($('spec-data').textContent),base=embedded||example,baseKind=embedded?'compiled':'example';
    // Namespace the remembered selection by this exact HTML entrypoint and its embedded source.
    // A starter selection can never replace a separate compiled pack's embedded plan.
    const entryIdentity=await sha256Text(location.href+'\n'+canonical(base));
    launcherSelectionKey='gridmason-last-selection-v1-'+entryIdentity;
    let last=null,storageWarning='';
    try{last=localStorage.getItem(launcherSelectionKey);}catch(e){storageWarning='Browser storage is unavailable; this page cannot remember the selected build after it closes.';}
    if(last){
      try{const saved=JSON.parse(last);if(saved.format!=='gridmason-last-selection/v1'||!['compiled','imported'].includes(saved.kind))throw Error('saved selection format is not recognized');await load(saved.spec,saved.kind);note('Restored the last prepared build selected from this page in this browser.');return;}
      catch(e){storageWarning='The last selected build could not be restored from browser storage. Choose it again with Open a prepared build.';}
    }
    await load(base,baseKind);
    if(storageWarning)note(storageWarning);
  }catch(error){note('Could not open this Gridmason build: '+error.message);}
}
startWorkspace();



