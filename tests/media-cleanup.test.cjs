const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('crypto');
const root=require('node:path').join(__dirname,'..');
const next=fs.readFileSync(root+'/index.html','utf8');
const script=next.match(/<script id="pf15-media-cleanup">([\s\S]*?)<\/script>/)[1];
class El {
 constructor(tag){this.tagName=tag;this.children=[];this.attrs={};this.events={};this.open=false;this.checked=false;this.disabled=false;this.text=''}
 set textContent(t){this.text=String(t);this.children=[]}
 get textContent(){return this.text+this.children.map(c=>c.textContent).join('')}
 append(...ch){this.children.push(...ch)}replaceChildren(...ch){this.children=ch;this.text=''}
 before(el){doc.body.append(el)}setAttribute(k,v){this.attrs[k]=v}addEventListener(k,f){this.events[k]=f}focus(){}
 showModal(){this.open=true}close(){this.open=false;this.events.close?.()}
 removeAttribute(){}load(){}
}
let doc;
const walk=(n,fn)=>fn(n)?n:n.children.map(c=>walk(c,fn)).find(Boolean);
function setup({used=[],extra=[],music=null,allow=true,saveError=false,locked=false}={}){
 doc={body:new El('body'),createElement:t=>new El(t),getElementById:id=>walk(doc.body,e=>e.id===id)};
 for(const id of ['mediaList','empty','fileMeta']){const el=new El('div');el.id=id;doc.body.append(el)}
 const media=[{id:'a',name:'A.mp4',width:320,size:100,url:'blob:a'},{id:'b',name:'B.mp4',width:320,size:200,url:'blob:b'},{id:'c',name:'C.wav',width:0,size:300,url:'blob:c'}];
 const events={revoked:[],saved:[],history:0,recovery:[],status:[],confirm:[]};
 const context={document:doc,window:{pfUnified:{saveMediaCleanup(){if(saveError)throw Error('conflict');events.saved.push(context.media.map(a=>a.id))},refreshMediaCleanup(){}}},media,segments:used.map(assetId=>({assetId})),musicSource:music,activeAssetId:'b',activeClip:null,fileURL:'blob:b',video:new El('video'),busy:locked,playing:false,restoring:false,sourceImport:null,pf2214RestoreGate:{held:false},recoveryPending:false,recoveryDirty:false,recoveryTimer:0,history:['prior'],historyPosition:0,playhead:0,totalDuration:()=>1,mediaFor:id=>context.media.find(a=>a.id===id),showAt:async()=>{},stopPreview(){},renderLibrary(){},renderTimeline(){},lock(){},saveHistory(){events.history++},clearTimeout(){},persistRecovery(force){events.recovery.push({force,media:context.media.map(a=>a.id)});context.recoveryDirty=false},status:(t)=>events.status.push(t),confirm:t=>{events.confirm.push(t);return allow},$:(id)=>doc.getElementById(id),URL:{revokeObjectURL:url=>events.revoked.push(url)},projectData:()=>({media:context.media,clips:context.segments,settings:{multiTrack:{items:extra}},musicSource:music}),storedMusicReference:p=>p.musicSource,validateProject:p=>{for(const c of [...p.clips,...p.settings.multiTrack.items])assert(p.media.some(a=>a.id===c.assetId));return p}}
 vm.createContext(context);vm.runInContext(script,context);
 const manage=doc.getElementById('pf15MediaManage');manage.onclick();
 const dialog=doc.getElementById('pf15MediaDialog');
 const button=(txt)=>walk(dialog,e=>e.tagName==='button'&&e.textContent===txt);
 const row=id=>walk(dialog,e=>e.tagName==='button'&&(e.attrs['aria-label']==='Entfernen: '+id||e.attrs['aria-label']==='Geschützt: '+id));
 return{context,events,dialog,button,row}
}
(async()=>{
 let t=setup({used:['a']});
 assert(t.row('A.mp4').disabled);assert(!t.row('B.mp4').disabled);
 t.row('B.mp4').onclick();await new Promise(r=>setImmediate(r));
 assert.deepEqual(t.context.media.map(a=>a.id),['a','c']);assert.deepEqual(t.events.revoked,['blob:b']);assert.deepEqual(t.events.saved,[['a','c']]);assert.equal(t.context.activeAssetId,null);assert.equal(t.events.history,1);console.log('PASS single removal, protected V1/A1, retained active timeline, revoke only removed object URL');
 t=setup({extra:[{assetId:'c',track:'A3'}],used:['a']});assert(t.row('C.wav').disabled);t.button('Alle unbenutzten auswählen').onclick();t.button('1 ausgewählte entfernen').onclick();assert.deepEqual(t.context.media.map(a=>a.id),['a','c']);console.log('PASS additional audio and multi-track protection');
 t=setup({music:{name:'C.wav',size:300}});assert(t.row('C.wav').disabled);t.button('Alle unbenutzten auswählen').onclick();t.button('2 ausgewählte entfernen').onclick();assert.deepEqual(t.context.media.map(a=>a.id),['c']);console.log('PASS classic music protected');
 t=setup();t.button('Alle unbenutzten auswählen').onclick();t.button('3 ausgewählte entfernen').onclick();assert.equal(t.context.media.length,0);assert(t.events.recovery[0].force);assert.equal(t.events.recovery[0].media.length,0);console.log('PASS bulk cleanup including empty recovery persistence request');
 t=setup({allow:false});t.row('B.mp4').onclick();assert.equal(t.context.media.length,3);assert.equal(t.events.revoked.length,0);console.log('PASS cancellation');
 t=setup({saveError:true});t.row('B.mp4').onclick();assert.equal(t.context.media.length,3);assert.equal(t.events.revoked.length,0);assert.match(t.events.status.at(-1),/conflict/);console.log('PASS rollback on persistence conflict');
 t=setup({locked:true});assert(t.row('B.mp4').disabled);assert(t.button('Alle unbenutzten auswählen').disabled);console.log('PASS editing/import/recovery lock');
})().catch(e=>{console.error(e);process.exitCode=1})
