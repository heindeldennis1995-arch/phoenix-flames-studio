const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),{webcrypto}=require('node:crypto');
const html=fs.readFileSync(require('node:path').join(__dirname,'../abend.html'),'utf8');
const code=html.slice(html.indexOf('const chunk=5000000,MAX_TRANSFER_FILE='),html.indexOf("if(location.hash.startsWith('#g=')){$('guest').hidden=false;"));
const f=(name,size=24)=>{const b=new Blob([new Uint8Array(size).fill(name.charCodeAt(0))]);Object.defineProperty(b,'name',{value:name});return b};
function setup(){
 const nodes={},store=new Map(),parts=[],receipts=[],texts=[];
 const node=()=>({files:[],value:'',checked:false,disabled:false,hidden:false,children:[],attrs:{},classList:{add(){},remove(){}},pause(){},scrollIntoView(){},replaceChildren(){this.children=[]},append(...x){this.children.push(...x)},getAttribute(k){return this.attrs[k]},setAttribute(k,v){this.attrs[k]=v}});
 const $=id=>nodes[id]??(nodes[id]=node());
 let fail=null,slots=new Map();
 const ctx={$,document:{createElement:node},crypto:webcrypto,Uint8Array,URL:{createObjectURL:()=> 'blob:test'},sessionStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},resetPreview(){},setPersonal(v){$('personal').attrs['aria-pressed']=String(v)},say:t=>texts.push(t),setTimeout:fn=>{fn()},reduced:{matches:true},localURL:'',legacyPoster:{name:'Example',end:'2030-01-01'},guestEvent:null,localDate:x=>x,celebrate:x=>receipts.push(x),api:async(q,body)=>{
  if(q==='status')return {event:{id:'e',name:'Test',end:'2030'},left:10,remaining:150000000};
  const p=new URLSearchParams(q); const key=p.get('key');const i=Number(p.get('i'));parts.push({key,i,personal:p.get('personal'),rights:p.get('rights'),license:p.get('license'),consent:p.get('consent'),size:body.size});
  if(fail&&fail({key,i,parts}))throw Error('Failed to fetch');
  if(!slots.has(key))slots.set(key,slots.size+1);
  return {ok:true,slot:slots.get(key),version:'PF-2026-12-26-R1',complete:i===Math.ceil(Number(p.get('size'))/5000000)-1};
 }};
 vm.createContext(ctx);vm.runInContext(code,ctx);const select=files=>{$('clip').files=files;$('clip').onchange()};const consent=()=>{$('ok').checked=$('consent').checked=true};
 return {$,select,consent,parts,receipts,texts,store,fail:fn=>fail=fn,start:()=>vm.runInContext('statusCheck()',ctx),send:()=>$('send').onclick()};
}
test('multiple selection attribute and original backend size guard remain',()=>{assert.match(html,/id="clip" type="file" multiple/);assert.match(code,/MAX_TRANSFER_FILE=45000000/);});
test('sequential queue sends exactly original bytes and required consent',async()=>{
 const h=setup();await h.start();h.select([f('a.mp4'),f('b.mov')]);await h.send();assert.equal(h.parts.length,0);h.consent();await h.send();assert.equal(h.parts.length,2);assert.notEqual(h.parts[0].key,h.parts[1].key);assert(h.parts.every(p=>p.size===24&&p.personal==='no'&&p.rights==='yes'&&p.license==='yes'&&p.consent==='yes'));assert.equal(h.receipts[0].length,2);
});
test('interrupted second clip resumes confirmed part and never resends completed first clip',async()=>{
 const h=setup();await h.start();h.select([f('a.mp4'),f('b.mp4',5000100)]);h.consent();h.fail(({i})=>i===1);await h.send();assert.equal(h.receipts.length,0);assert(h.parts.some(p=>p.i===1));assert.equal(h.$('uploadQueue').children.length,2);
 const prev=h.parts.length,second=h.parts[1].key;h.fail(null);await h.send();assert.equal(h.parts.length,prev+1);assert.equal(h.parts.at(-1).key,second);assert.equal(h.parts.at(-1).i,1);assert.equal(h.receipts[0].length,2);
});
test('invalid file prevents whole batch before API, and over-count is rejected',async()=>{
 const h=setup();await h.start();h.select([f('a.mp4'),{name:'large.mp4',size:45000001}]);h.consent();await h.send();assert.equal(h.parts.length,0);
 h.select(Array.from({length:11},()=>f('a.mp4')));h.consent();await h.send();assert.equal(h.parts.length,0);
});
test('optional personal consent cannot silently change on interrupted upload',async()=>{
 const h=setup();await h.start();h.select([f('a.mp4')]);h.consent();h.fail(()=>true);await h.send();const previous=h.parts.length;h.$('personal').setAttribute('aria-pressed','true');h.fail(null);await h.send();assert.equal(h.parts.length,previous);assert(h.texts.at(-1).includes('dieselbe'));
});
