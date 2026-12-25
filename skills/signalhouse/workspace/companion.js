'use strict';
let records=[],demo=null,current=null,selectedFamily='',selectedPiece='',activeView='piece',sourceFolderPath='',refreshNotice='',preferences={version:1,theme:'ember',source_folder:'',record_id:'',family:'',piece:'',view:'piece',scroll:0},preferenceTimer=null,preferenceWrite=Promise.resolve(),preferenceRevision=0,semanticDirty=false,leaseTimer=null,leaseClient='',leaseStopped=false;
function recordKey(r){return r?String(r._id||r.id||(r._companion_demo?'fictional-first-value':r.title||r.creator?.name||'creator')):'';}
function items(){return Array.isArray(current?.content_items)?current.content_items:[];}
function bodyOf(p){return String(p?.body??p?.publication_body??p?.text??'');}
function familyOf(p){return String(p?.family||p?._companion_family||p?.content_family||p?.series||p?.title||'Untitled family');}
function familyNames(){return [...new Set(items().map(familyOf))];}
function familyItems(){return items().filter(p=>familyOf(p)===selectedFamily);}
function selected(){return familyItems().find(p=>String(p.id||p.title)===selectedPiece)||familyItems()[0]||items()[0]||null;}
function statusLabel(p){const s=String(p?.status||'drafted');if(['approved','scheduled','published','measured','learned'].includes(s)&&!p?.human_approval)return `${s} · human approval not recorded`;if(s==='reviewed')return 'Reviewed · still needs your approval';if(s==='scheduled')return 'Human-approved local schedule';if(s==='published')return 'Human-reported publication';return s[0].toUpperCase()+s.slice(1);}
function applyTheme(theme){const safe=['studio','press','paper'].includes(theme)?theme:'ember';if(preferences.theme!==safe){preferences.theme=safe;preferenceRevision++;}document.body.dataset.theme=safe;const control=$('#theme');if(control)control.value=safe;}
const SEMANTIC_PREFERENCE_FIELDS=['theme','source_folder','record_id','family','piece','view'],PENDING_INTENT_KEY='signalhousePendingIntentV1';
function readPendingIntent(){try{const value=JSON.parse(sessionStorage.getItem(PENDING_INTENT_KEY)||'null');if(value?.version===1&&value.values&&typeof value.values==='object')return {version:1,values:Object.fromEntries(Object.entries(value.values).filter(([key])=>SEMANTIC_PREFERENCE_FIELDS.includes(key)))};}catch{}return null;}
function rememberPendingIntent(fields){const pending=readPendingIntent()||{version:1,values:{}};for(const key of fields)pending.values[key]=preferences[key];sessionStorage.setItem(PENDING_INTENT_KEY,JSON.stringify(pending));semanticDirty=true;}
function clearPendingIntent(snapshot){const pending=readPendingIntent();if(!pending)return;for(const [key,value] of Object.entries(snapshot))if(Object.hasOwn(pending.values,key)&&pending.values[key]===value)delete pending.values[key];if(Object.keys(pending.values).length)sessionStorage.setItem(PENDING_INTENT_KEY,JSON.stringify(pending));else sessionStorage.removeItem(PENDING_INTENT_KEY);semanticDirty=!!readPendingIntent();}
async function writePreferenceSnapshot(snapshot){for(let attempt=0;attempt<2;attempt++){try{return await api('preferences',snapshot);}catch(error){if(!(error instanceof TypeError)||attempt===1)throw error;await new Promise(resolve=>setTimeout(resolve,80));}}}
function showPreferenceRetry(message,error){say(`${message} ${error.message}`,true);const button=document.createElement('button');button.type='button';button.textContent='Retry saving latest choices';button.onclick=async()=>{button.disabled=true;const pending=readPendingIntent();if(!pending){button.remove();say('Latest choices are already saved.');return;}preferences={...preferences,...pending.values};try{await sendPreferences(Object.keys(pending.values));button.remove();say('Latest choices saved.');}catch(retryError){button.disabled=false;say(`Could not save the latest choices. ${retryError.message}`,true);$('#message').append(document.createTextNode(' '),button);}};$('#message').append(document.createTextNode(' '),button);}
function sendPreferences(fields=SEMANTIC_PREFERENCE_FIELDS){const snapshot=Object.fromEntries(fields.map(key=>[key,preferences[key]])),revision=preferenceRevision;preferenceWrite=preferenceWrite.catch(()=>{}).then(async()=>{const saved=await writePreferenceSnapshot(snapshot);clearPendingIntent(snapshot);if(revision===preferenceRevision)preferences={...preferences,...saved};return saved;});return preferenceWrite;}
function sendScrollPosition(){if(!current||current._companion_demo||!sourceFolderPath)return Promise.resolve();const scroll=Math.min(Math.max(Math.round(window.scrollY),0),100000);preferenceWrite=preferenceWrite.catch(()=>{}).then(async()=>{const saved=await writePreferenceSnapshot({scroll});preferences.scroll=saved.scroll;return saved;});return preferenceWrite;}
function clientLeaseId(){let id=sessionStorage.getItem('signalhouseLeaseClient')||'';if(!/^[a-f0-9]{32}$/.test(id)){id=[...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join('');sessionStorage.setItem('signalhouseLeaseClient',id);}return id;}
async function renewClientLease(){if(leaseStopped)return;try{await api('lease',{client_id:leaseClient,active:true});}catch(error){if(!leaseStopped)console.warn('Signalhouse connection lease could not be renewed.',error);}}
function startClientLease(){leaseClient=clientLeaseId();renewClientLease();leaseTimer=setInterval(renewClientLease,20000);}
function releaseClientLease(){if(leaseStopped)return;leaseStopped=true;clearInterval(leaseTimer);try{const body=new Blob([JSON.stringify({client_id:leaseClient,active:false})],{type:'application/json'});navigator.sendBeacon('/api/lease',body);}catch(error){console.debug('Lease will expire after its bounded timeout.',error);}}
window.addEventListener('pagehide',()=>{releaseClientLease();if(current&&!current._companion_demo&&sourceFolderPath){clearTimeout(preferenceTimer);const payload={scroll:Math.min(Math.max(Math.round(window.scrollY),0),100000)};const pending=readPendingIntent();if(pending)Object.assign(payload,pending.values);try{navigator.sendBeacon('/api/preferences',new Blob([JSON.stringify(payload)],{type:'application/json'}));}catch(error){console.debug('Reading position will be restored from the last saved view.',error);}}});
function saveMemory(){
 if(!current||current._companion_demo||!sourceFolderPath)return;
 preferences={...preferences,source_folder:sourceFolderPath,record_id:recordKey(current),family:selectedFamily,piece:selectedPiece,view:activeView};preferenceRevision++;
 rememberPendingIntent(['source_folder','record_id','family','piece','view']);
 clearTimeout(preferenceTimer);
 sendPreferences(['source_folder','record_id','family','piece','view']).catch(error=>showPreferenceRetry('Could not save this reading choice in the app’s data folder.',error));
 preferenceTimer=setTimeout(()=>sendScrollPosition().catch(error=>say('Could not save reading position in this app’s data folder. '+error.message,true)),250);
}
function restoreMemory(record){
 const same=preferences.source_folder===sourceFolderPath&&preferences.record_id===recordKey(record);
 if(same){selectedFamily=preferences.family||'';selectedPiece=preferences.piece||'';activeView=preferences.view||'piece';}
 else{selectedFamily='';selectedPiece='';activeView='piece';}
 return same;
}
async function persistTheme(){rememberPendingIntent(['theme']);try{await sendPreferences(['theme']);}catch(error){showPreferenceRetry('Could not save appearance in this app’s data folder.',error);}}
function sourceWarnings(result){return [...(result.warnings||[]),...(result.validation_warnings||[])];}
function announceWarnings(result){const warnings=sourceWarnings(result);if(warnings.length)refreshNotice='Some linked material needs attention: '+warnings.slice(0,3).join(' ');else refreshNotice='';}
async function loadNativeFolder(path,announce=true){
 const priorFolder=sourceFolderPath,priorRevision=current?._companion_revision||'';
 const result=await api('native-library',{path});
 sourceFolderPath=result.folder;current=result.record;records=[current];
 const restored=restoreMemory(current);
 if(priorFolder===result.folder&&priorRevision&&priorRevision!==result.revision)refreshNotice='The selected creator folder has changed since your last visit. Review the updated text and source context; Signalhouse has not written to it.';
 else announceWarnings(result);
 $('#location').textContent=sourceFolderPath;render();
 if(restored&&preferences.scroll)requestAnimationFrame(()=>window.scrollTo(0,Number(preferences.scroll)||0));
 if(announce){saveMemory();say('Opened the selected creator folder in read-only mode.');}
 return result;
}
async function refreshLibrary(announce=true){
 if(!sourceFolderPath){chooseNativeFolder();return;}
 return run(async()=>{
  const priorRevision=current?._companion_revision||'';
  const result=await api('native-library',{path:sourceFolderPath});
  current=result.record;records=[current];sourceFolderPath=result.folder;
  if(preferences.source_folder!==sourceFolderPath||preferences.record_id!==recordKey(current))restoreMemory(current);
  if(priorRevision&&priorRevision!==result.revision)refreshNotice='The selected creator folder has changed since your last visit. Review the updated text and source context; Signalhouse has not written to it.';
  else announceWarnings(result);
  $('#location').textContent=sourceFolderPath;render();
  if(announce)say(priorRevision&&priorRevision!==result.revision?'Refreshed newer source files. No source files were changed.':'Refreshed the selected creator folder.');
 });
}
function chooseNativeFolder(){
 const saved=sourceFolderPath||preferences.source_folder||'';
 dialog('Choose an existing creator folder',`<p>Choose the folder that contains <code>creator-record.yaml</code>. Signalhouse reads the record and its linked text files; it does not save to this folder.</p><label>Creator folder path<input id="native-folder-path" value="${E(saved)}" placeholder="Paste or browse to an existing folder"></label><div class="actions"><button id="browse-native-folder" type="button">Browse folders</button></div><div id="native-folder-items" class="folder-list" aria-live="polite"></div>`,[['Read this folder',async()=>{const path=$('#native-folder-path').value.trim();await loadNativeFolder(path,true);$('#dialog').close();}]]);
 $('#browse-native-folder').onclick=()=>run(async()=>{
  const path=$('#native-folder-path').value.trim();
  if(!path){say('Enter an existing parent folder path, then choose Browse folders.',true);return;}
  const result=await api('browse',{path});
  const dirs=result.items.filter(x=>x.directory);
  $('#native-folder-items').innerHTML=`<p>Folders inside <code>${E(result.path)}</code></p><button id="browse-native-parent" type="button">Open parent folder</button>${dirs.map((x,i)=>`<button type="button" data-native-dir="${i}">▸ ${E(x.name)}</button>`).join('')||'<p>No subfolders are listed here. You can read this folder directly.</p>'}`;
  $('#browse-native-parent').onclick=()=>{ $('#native-folder-path').value=result.parent; $('#browse-native-folder').click(); };
  $$('[data-native-dir]').forEach(b=>b.onclick=()=>{const item=dirs[Number(b.dataset.nativeDir)];$('#native-folder-path').value=item.path;$('#browse-native-folder').click();});
 });
}
function recordSummary(r){const n=Array.isArray(r.content_items)?r.content_items.length:0;const groups=new Set((r.content_items||[]).map(familyOf)).size;return `${groups} ${groups===1?'subject':'subjects'} · ${n} ${n===1?'piece':'pieces'}`;}
function renderLibrary(){const q=$('#search').value.trim().toLowerCase();const rows=records.filter(r=>[r.creator?.name,r.title,r.strategy?.creator_thesis,...(r.content_items||[]).flatMap(p=>[p.title,p.family,p.channel])].join(' ').toLowerCase().includes(q));$('#list').innerHTML=rows.map(r=>`<button class="project ${current&&!current._companion_demo&&recordKey(r)===recordKey(current)?'selected':''}" data-record="${E(recordKey(r))}"><strong>${E(r.creator?.name||r.title||'Untitled creator')}</strong><small>${E(recordSummary(r))}</small></button>`).join('')||'<p class="empty">No saved creator work matches that search.</p>';$$('[data-record]').forEach(b=>b.onclick=()=>{current=records.find(r=>recordKey(r)===b.dataset.record)||null;selectedFamily='';selectedPiece='';refreshNotice='';activeView='piece';render();saveMemory();});$('#example').hidden=!!(current?._companion_demo);}
function selectFamily(name){selectedFamily=name;const first=familyItems()[0];selectedPiece=String(first?.id||first?.title||'');activeView='piece';render();saveMemory();}
function selectPiece(id){selectedPiece=String(id);activeView='piece';render();saveMemory();}
function lineageValues(p){const raw=Array.isArray(p?.lineage)?p.lineage:[];return raw.map(x=>typeof x==='string'?x:(x?.source||x?.id||x?.parent_content||x?.path||JSON.stringify(x)));}
function sourceFor(record,ref){const extras=record?._companion_sources||[];let found=extras.find(x=>x.id===ref||x.path===ref||x.name===ref);if(found)return found;const inputs=record?.inputs||[];found=inputs.find(x=>x.id===ref||x.path===ref||x.name===ref||x.original===ref);if(found)return found;return null;}
function renderSources(p){
 const refs=lineageValues(p),sources=refs.map(ref=>({ref,item:sourceFor(current,ref)})),artifact=p?.artifact||'';
 const audienceWarning=sources.some(x=>x.item?.id==='src-audience')&&(current?.governance?.rights||[]).some(x=>String(x.status||'').toLowerCase()==='unclear')?'<p class="boundary-note">These notes include a weak personal message with unclear permission. Treat it as private source context, not a testimonial to reuse.</p>':'';
 return `<section class="source-list"><h3>Where this piece came from</h3>${audienceWarning}${sources.length?sources.map(({ref,item})=>`<article class="source-card"><div class="source-head"><strong>${E(item?.name||item?.title||ref)}</strong><span class="badge">${E(item?.status||item?.currentness||'source reference')}</span></div>${item?.text?`<details><summary>Read supplied source</summary><div class="source-reading">${E(item.text)}</div></details>`:`<p class="muted">${E(item?.note||item?.path||item?.original||'The creator record links this source; its body is not available.')}</p>`}</article>`).join(''):'<p class="muted">No source lineage is recorded for this piece.</p>'}${artifact?`<article class="source-card"><strong>Native artifact reference</strong><p class="muted">${E(p._companion_read_note||artifact)}</p></article>`:''}</section>`;
}
function previewBody(p){
 const text=bodyOf(p);
 if(!text)return `<p class="muted">No readable linked text is available. See Source context for the recorded path and any access note.</p>`;
 const chunks=text.trim().split(/\n\s*\n/).filter(Boolean),format=String(p.format||p.channel||'').toLowerCase();
 if(/thread|sequence/.test(format))return `<div class="thread-preview">${chunks.map((t,i)=>`<article class="thread-card"><small>Part ${i+1} of ${chunks.length}</small><p>${E(t)}</p></article>`).join('')}</div>`;
 return `<div class="reading piece-reading">${E(text)}</div>`;
}
function contentLinks(p){const list=[];if(p?.assets){const xs=Array.isArray(p.assets)?p.assets:String(p.assets).split(/\n/).filter(Boolean);for(const x of xs)list.push(String(x));}if(Array.isArray(p?.links))for(const x of p.links)list.push(typeof x==='string'?x:(x.url||x.label||''));return list.filter(Boolean);}
function compareSourceNames(p){const refs=lineageValues(p);return refs.length?refs.map(ref=>sourceFor(current,ref)?.name||ref).join(' · '):'No source lineage recorded';}
function compareSourceNames(p){const refs=lineageValues(p);return refs.length?refs.map(ref=>sourceFor(current,ref)?.name||ref).join(' · '):'No source lineage recorded';}
function compareSourceNames(p){const refs=lineageValues(p);return refs.length?refs.map(ref=>sourceFor(current,ref)?.name||ref).join(' · '):'No source lineage recorded';}
function renderPiece(p){
 const siblings=familyItems();
 return `<section class="comparison"><div class="comparison-heading"><div><p class="eyebrow">${E(selectedFamily)}</p><h2>Compare prepared versions</h2><p class="muted">Each column shows the complete native text and its recorded status and source lineage.</p></div></div><div class="comparison-grid">${siblings.map(x=>{const id=String(x.id||x.title),text=bodyOf(x);return `<article class="comparison-card ${x===p?'chosen':''}" data-compare-piece="${E(id)}"><header class="comparison-card-head"><div><h3>${E(x.title||'Untitled piece')}</h3><p>${E(x.channel||x.format||'Context not recorded')}</p></div><span class="badge">${E(statusLabel(x))}</span></header><p class="comparison-sources"><strong>Recorded source:</strong> ${E(compareSourceNames(x))}</p><div class="comparison-reading reading">${text?E(text):'<span class="muted">No readable linked text is available.</span>'}</div>${x.disclosure?`<p class="disclosure">${E(x.disclosure)}</p>`:''}<div class="actions comparison-actions"><button ${x===p?'id="copy-piece"':''} data-copy-piece="${E(id)}" ${text?'':'disabled'}>Copy exact text</button><button ${x===p?'id="download-piece"':''} data-download-piece="${E(id)}" ${text?'':'disabled'}>Download Markdown</button><button data-piece="${E(id)}" ${x===p?'aria-current="true"':''}>Use this version’s context</button></div></article>`;}).join('')||'<p class="empty">No prepared versions are recorded for this subject.</p>'}</div><p class="muted boundary-note">Previewing or copying does not change approval, schedule, publication, or result fields.</p></section><aside class="comparison-context"><section class="panel"><h3>Creator direction</h3><p>${E(current.strategy?.creator_thesis||current.creator?.point_of_view||'No creator thesis is recorded yet.')}</p><p class="muted">${E(current.creator?.niche||'Audience context not recorded')}</p></section>${renderSources(p)}</aside>`;
}
function renderLearning(){const a=current.audience||{},pl=current.platform||{},m=current.measurement||{};const observations=[...(a.evidence||[]),...(pl.observations||[]),...(m.results||[])];const assumptions=pl.assumptions||[];const interpretations=[...(m.interpretations||[]),...(current.work_learning?.interpretation?[current.work_learning.interpretation]:[])];const weak=(current.governance?.rights||[]).some(x=>String(x.status||'').toLowerCase()==='unclear');return `<div class="learning-grid"><section class="panel"><p class="eyebrow">Observed material</p><h2>What people actually did</h2>${observations.length?observations.map(x=>`<article class="evidence-card"><span class="badge">${E(x.status||'observed')}${x.as_of?' · '+E(x.as_of):''}</span><p>${E(x.observation||x.claim||x.value||JSON.stringify(x))}</p>${x.source?`<small>Source: ${E(x.source)}</small>`:''}</article>`).join(''):'<p>No supplied audience results are recorded. Counts and response text will appear here only when provided.</p>'}</section><section class="panel"><p class="eyebrow">Interpretations and questions</p><h2>What it may mean</h2>${interpretations.length?interpretations.map(x=>`<p>${E(typeof x==='string'?x:x.claim||JSON.stringify(x))}</p>`).join(''):'<p>No interpretation is recorded separately from observation.</p>'}${(a.hypotheses||[]).map(x=>`<article class="evidence-card"><span class="badge">${E(x.status||'hypothesis')}</span><p>${E(x.claim||x)}</p></article>`).join('')}${assumptions.map(x=>`<article class="evidence-card stale"><span class="badge">${E(x.status||'unknown')}${x.as_of?' · '+E(x.as_of):''}</span><p>${E(x.claim||x)}</p><small>${E(x.use||'Treat as unverified until refreshed.')}</small></article>`).join('')}${weak?'<p class="boundary-note">A weak personal message is recorded, but usage permission is unclear. It is not shown as social proof.</p>':''}</section></div>`;}
function validReplies(){const part=current.participation||{};const responses=[...(part.responses||[]),...(current.responses||[])];const replies=[...(part.prepared_replies||[]),...(part.reply_options||[])];return replies.map(r=>({reply:r,response:responses.find(x=>x.id===r.response_id||x.id===r.source_response_id)})).filter(x=>x.response&&bodyOf(x.response)&&bodyOf(x.reply));}
function renderParticipation(){const replies=validReplies();const plan=current.participation?.plan||[];return `<section class="panel"><p class="eyebrow">Join a real conversation</p><h2>Participate with care</h2>${replies.length?replies.map(({reply,response},i)=>`<article class="reply-card"><p class="muted">Supplied response · ${E(response.source||response.thread||response.title||'source context recorded')}</p><blockquote>${E(bodyOf(response))}</blockquote><h3>Prepared reply ${i+1}</h3><p>${E(bodyOf(reply))}</p><div class="actions"><button data-copy-reply="${i}">Copy reply</button>${response.url?`<a class="button-link" href="${E(response.url)}" target="_blank" rel="noopener noreferrer">Open the exact source</a>`:''}</div></article>`).join(''):'<p>No actual response thread with a linked prepared reply is supplied. Signalhouse will not invent comments or testimonials. You can review the creator’s participation plan below.</p>'}${plan.length?`<h3>Creator’s local participation plan</h3><ul>${plan.map(x=>`<li>${E(x)}</li>`).join('')}</ul>`:''}<p class="boundary-note">Replies are copied for your review. Nothing is sent or scheduled.</p></section>`;}
function renderRhythm(){const rhythm=current.strategy?.two_week_rhythm||[];const planned=items().filter(p=>p.scheduled_for);return `<div class="learning-grid"><section class="panel"><p class="eyebrow">Local rhythm</p><h2>Where the work could fit</h2>${rhythm.length?rhythm.map(x=>`<article class="rhythm-card"><strong>${E(x.day||x.date||'Flexible')}</strong><p>${E(x.type||x.channel||'Prepared work')}${x.effort?' · '+E(x.effort)+' effort':''}</p>${x.purpose?`<small>${E(x.purpose)}</small>`:''}</article>`).join(''):'<p>No local rhythm is recorded yet.</p>'}${planned.length?`<h3>Dates in the creator record</h3>${planned.map(p=>`<p>${E(p.title||'Untitled')} · ${E(p.scheduled_for)} · ${E(p.status||'draft')}</p>`).join('')}`:''}</section><section class="panel"><h2>Still in your hands</h2><p>These dates describe a local plan. They do not schedule a social account or change the piece’s approval state.</p><p class="muted">Ask Signalhouse in chat to create or revise work; this view displays the saved plan without changing it.</p></section></div>`;}
function render(){
 renderLibrary();
 if(!current){
  $('#work').innerHTML=`<section class="welcome"><p class="eyebrow">YOUR WORK, READY TO EXPERIENCE</p><h2>Open an existing creator folder.</h2><p>Signalhouse reads its native creator record and linked text files without changing approval, schedule, publication, or result state.</p><div class="actions"><button id="choose-native-folder" class="primary">Choose creator folder</button><button id="open-example">Read the fictional worked example</button></div><p class="muted">The example is synthetic and stays inside the companion; it is never saved to your creator folder.</p></section>`;
  $('#choose-native-folder').onclick=chooseNativeFolder;$('#open-example').onclick=()=>run(openExample);return;
 }
 const names=familyNames();if(!names.includes(selectedFamily))selectedFamily=names[0]||'';
 const fitems=familyItems();if(!fitems.some(p=>String(p.id||p.title)===selectedPiece))selectedPiece=String(fitems[0]?.id||fitems[0]?.title||'');
 const creator=current.creator?.name||current.title||'Creator work';
 const demoLabel=current._companion_demo?`<div class="demo-banner"><strong>Fictional first-value example</strong><span>This creator and audience are synthetic. Nothing here is saved to your work folder.</span></div>`:'';
 const notice=refreshNotice?`<div class="refresh-note" role="status">${E(refreshNotice)}</div>`:'';const familyBasis=Object.entries(current._companion_family_basis||{}).map(([name,basis])=>`<p class="family-note"><strong>${E(name)}</strong>: ${E(basis)}</p>`).join('');
 $('#work').innerHTML=`${demoLabel}${notice}<section class="creator-intro"><p class="eyebrow">${E(creator)}</p><h2>${E(current.strategy?.creator_thesis||current.creator?.point_of_view||'Choose a subject to explore.')}</h2><p>${E(current.creator?.niche||'Audience context not recorded')}</p></section><nav class="family-tabs" aria-label="Content subjects">${names.map(n=>`<button data-family="${E(n)}" aria-current="${n===selectedFamily?'page':'false'}">${E(n)}</button>`).join('')||'<p class="muted">No pieces are recorded in this creator folder yet.</p>'}</nav>${familyBasis}<nav class="view-tabs" aria-label="Creator companion views">${[['piece','Read & compare'],['sources','Source context'],['learning','Audience learning'],['participation','Participation'],['rhythm','Local rhythm']].map(([k,label])=>`<button data-view="${k}" aria-current="${k===activeView?'page':'false'}">${label}</button>`).join('')}</nav><section id="companion-stage"></section>`;
 if(activeView==='piece'&&selected())$('#companion-stage').innerHTML=renderPiece(selected());
 else if(activeView==='sources'&&selected())$('#companion-stage').innerHTML=renderSources(selected());
 else if(activeView==='learning')$('#companion-stage').innerHTML=renderLearning();
 else if(activeView==='participation')$('#companion-stage').innerHTML=renderParticipation();
 else if(activeView==='rhythm')$('#companion-stage').innerHTML=renderRhythm();
 else $('#companion-stage').innerHTML='<p class="empty">This creator record has no readable pieces to browse.</p>';
 $$('[data-family]').forEach(b=>b.onclick=()=>selectFamily(b.dataset.family));
 $$('[data-view]').forEach(b=>b.onclick=()=>{activeView=b.dataset.view;render();saveMemory();});
 $$('[data-piece]').forEach(b=>b.onclick=()=>selectPiece(b.dataset.piece));
 $$('[data-copy-piece]').forEach(b=>b.onclick=()=>{const piece=items().find(x=>String(x.id||x.title)===b.dataset.copyPiece);if(piece)copy(bodyOf(piece));});
 $$('[data-download-piece]').forEach(b=>b.onclick=()=>{const piece=items().find(x=>String(x.id||x.title)===b.dataset.downloadPiece);if(piece)download((String(piece.title||'signalhouse-piece').replace(/[^\w-]+/g,'-').replace(/^-|-$/g,'')||'signalhouse-piece')+'.md',bodyOf(piece),'text/markdown');});
 $$('[data-copy-reply]').forEach(b=>b.onclick=()=>{const x=validReplies()[Number(b.dataset.copyReply)];if(x)copy(bodyOf(x.reply));});
}
async function openExample(){if(!demo){const response=await fetch('examples/first-value.json',{cache:'no-store'});if(!response.ok)throw Error('The worked example could not be opened. Your saved work is unchanged.');demo=await response.json();}current=demo;selectedFamily='';selectedPiece='';activeView='piece';refreshNotice='';render();say('Opened the fictional example. Copying it will not save it to your creator folder.');}
async function start(){
 const pending=readPendingIntent();if(pending){preferences=await writePreferenceSnapshot(pending.values);clearPendingIntent(pending.values);}else preferences=await api('preferences',null,'GET');applyTheme(preferences.theme);sourceFolderPath=preferences.source_folder||'';$('#location').textContent=sourceFolderPath||'No creator folder selected';
 const response=await fetch('examples/first-value.json',{cache:'no-store'});if(response.ok)demo=await response.json();
 if(sourceFolderPath){try{await loadNativeFolder(sourceFolderPath,false);}catch(error){records=[];current=null;render();say('Could not reopen the saved creator folder. Its path is still remembered; choose the correct folder or repair its linked files. '+error.message,true);}}
 else render();
}
function exitSignalhouse(){return run(async()=>{clearTimeout(preferenceTimer);try{await sendPreferences(SEMANTIC_PREFERENCE_FIELDS);await sendScrollPosition();}catch(error){showPreferenceRetry('Your latest choices could not be saved, so Signalhouse is still open.',error);return;}const result=await api('exit',{});leaseStopped=true;clearInterval(leaseTimer);$('.companion-shell').inert=true;document.querySelector('header').inert=true;$('#message').textContent=`Signalhouse has closed (process ${result.pid}). You can close this tab.`;$('#message').dataset.error='false';$('#message').hidden=false;});}

$('#search').oninput=renderLibrary;$('#example').onclick=()=>run(openExample);$('#refresh').onclick=()=>refreshLibrary(true);$('#storage').onclick=chooseNativeFolder;$('#exit').onclick=exitSignalhouse;$('#theme').onchange=()=>{applyTheme($('#theme').value);persistTheme();};startClientLease();startup(start);window.addEventListener('scroll',()=>{if(current&&!current._companion_demo&&sourceFolderPath){clearTimeout(preferenceTimer);preferenceTimer=setTimeout(()=>sendScrollPosition().catch(error=>say('Could not save reading position in this app’s data folder. '+error.message,true)),250);}},{passive:true});
