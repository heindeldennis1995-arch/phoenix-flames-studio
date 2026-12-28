const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const code=html.match(/<script id="pfNavigationFocusJS">([\s\S]*?)<\/script>/)[1];
function setup(){
 const classes=new Set(),handlers={},nodes={};
 function node(id){return {id,hidden:false,attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,v){this.events[k]=v},append(...children){for(const c of children)nodes[c.id]=c},focus(){this.focused=true}}}
 for(const id of ['fMonitorBar','fNav','fFocus','fSettings'])nodes[id]=node(id);
 const body={dataset:{pf16View:'studio'},classList:{contains:k=>classes.has(k),toggle(k,v){if(v===undefined)v=!classes.has(k);v?classes.add(k):classes.delete(k);return v},remove(...keys){keys.forEach(k=>classes.delete(k))}}};
 let sync,dialog=false;const doc={body,getElementById:id=>nodes[id],createElement:()=>node(''),querySelector:()=>dialog?{}:null,addEventListener:(k,v)=>handlers[k]=v};
 class MO{constructor(fn){sync=fn}observe(){}}
 vm.runInNewContext(code,{document:doc,MutationObserver:MO});
 return {body,classes,nodes,sync:()=>sync(),focus:()=>nodes.pfNavigationFocus.events.click(),escape:()=>handlers.keydown({key:'Escape',defaultPrevented:false}),modal:v=>dialog=v};
}
test('focus changes only navigation; cinema remains separate; original collapsed preference survives',()=>{
 let h=setup();h.classes.add('fCollapsed');h.focus();assert.deepEqual([...h.classes],['fCollapsed','pfNavFocus']);assert.equal(h.nodes.pfNavigationFocus.attrs['aria-pressed'],'true');assert.equal(h.nodes.fFocus.attrs['aria-pressed'],'false');h.classes.add('fFocus');h.sync();assert.equal(h.nodes.fFocus.attrs['aria-pressed'],'true');h.classes.delete('fFocus');h.sync();assert(h.classes.has('pfNavFocus'));h.focus();assert.deepEqual([...h.classes],['fCollapsed']);
});
test('escape and route exit clear focus; dialog escape does not clear nav focus',()=>{
 let h=setup();h.focus();h.modal(true);h.escape();assert(h.classes.has('pfNavFocus'));h.modal(false);h.escape();assert(!h.classes.has('pfNavFocus'));assert(h.nodes.pfNavigationFocus.focused);h.focus();h.body.dataset.pf16View='cloud';h.sync();assert(!h.classes.has('pfNavFocus'));assert(h.nodes.pfNavigationFocus.hidden);h.body.dataset.pf16View='studio';h.sync();assert(!h.nodes.pfNavigationFocus.hidden);
});
test('CSS does not hide library/editor/timeline in navigation-only mode',()=>{let style=html.match(/<style id="pfNavigationFocusCSS">([\s\S]*?)<\/style>/)[1];assert.match(style,/\.pfNavFocus #fNav\{display:none!important\}/);assert(!/\.pfNavFocus[^{}]*(?:\.library|\.editor|timelineDock)/.test(style));});
