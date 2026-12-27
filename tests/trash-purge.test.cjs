const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const source=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
const make=()=>({projects:[{id:'one',name:'A',deletedAt:1,versions:[{id:'v'}]},{id:'two',name:'B',deletedAt:2,versions:[]},{id:'live',name:'C',versions:[{id:'keep'}]}],events:[{id:'e'}],mediaEvents:{hash:'e'},active:'live'});
const el=(tag,text,cls)=>({tag,text,cls,children:[],style:{},setAttribute(){},append(...a){this.children.push(...a)},replaceChildren(...a){this.children=a}});
const pane=el('div');let writes=0,confirmResult=true,conflict=false;
const ctx={db:make(),trashPane:pane,el,button:(text,fn)=>({...el('button',text),onclick:fn}),confirm:()=>confirmResult,working:false,busy:false,playing:false,sourceImport:false,pf2214RestoreGate:{held:false},bound:'live',clone:x=>JSON.parse(JSON.stringify(x)),persist(n){if(conflict)throw Error('storage conflict');writes++;ctx.db=n},render(){},Date};vm.createContext(ctx);
vm.runInContext(source('function getSavedProject(','function renameSavedProject(')+source('function purgeTrashProjects(','function projectInScope(')+source('function renderTrash(message=','const storageStats=el('),ctx);
function render(){vm.runInContext('renderTrash()',ctx);}
function find(p,t){if(p.text===t)return p;for(const c of p.children){const found=find(c,t);if(found)return found}}
render();assert(find(pane,'Papierkorb leeren · 2'));assert(find(pane,'Wiederherstellen'));assert(find(pane,'Endgültig löschen'));
confirmResult=false;find(pane,'Endgültig löschen').onclick();assert.equal(writes,0);confirmResult=true;
conflict=true;find(pane,'Endgültig löschen').onclick();assert.equal(writes,0);assert.equal(ctx.db.projects.length,3);conflict=false;
find(pane,'Endgültig löschen').onclick();assert.equal(writes,1);assert.deepEqual(ctx.db.projects.map(p=>p.id),['two','live']);
assert.deepEqual(ctx.db.events,[{id:'e'}]);assert.equal(ctx.db.mediaEvents.hash,'e');assert.equal(ctx.db.projects[1].versions[0].id,'keep');
find(pane,'Papierkorb leeren · 1').onclick();assert.equal(writes,2);assert.deepEqual(ctx.db.projects.map(p=>p.id),['live']);
assert(find(pane,'Keine gelöschten lokalen Projekte.'));assert(!find(pane,'Endgültig löschen'));
ctx.db=make();render();find(pane,'Wiederherstellen').onclick();assert.equal(ctx.db.projects[0].deletedAt,undefined);
ctx.db=make();assert.throws(()=>vm.runInContext("purgeTrashProjects(db,['one','live'],bound)",ctx),/Nur inaktive/);assert.equal(ctx.db.projects.length,3);
ctx.bound='one';assert.throws(()=>vm.runInContext("purgeTrashProjects(db,['one'],bound)",ctx),/Nur inaktive/);
console.log('PASS: individual and bulk purge, cancel, storage conflict, restore, live and bound project protection, unchanged events and unrelated checkpoints.');
