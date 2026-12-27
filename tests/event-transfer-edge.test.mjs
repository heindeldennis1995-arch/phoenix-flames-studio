import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const legacy='a'.repeat(64), owner='test-owner', origin='https://heindeldennis1995-arch.github.io';
const events=[],alloc=[],objects=new Map(),storage={
 async list(folder){const prefix=folder?folder+'/':'';return {data:[...objects].filter(([k])=>k.startsWith(prefix)&&!k.slice(prefix.length).includes('/')).map(([k,b])=>({name:k.slice(prefix.length),metadata:{size:b.size},created_at:'2026-12-27T12:00:00Z'})),error:null}},
 async upload(k,v){if(objects.has(k))return {error:{message:'conflict'}};objects.set(k,v instanceof Blob?v:new Blob([v]));return {error:null}},
 async download(k){return {data:objects.get(k),error:objects.has(k)?null:new Error('missing')}}
};
const client={storage:{from:()=>storage},auth:{getUser:async token=>({data:{user:token==='owner-jwt'?{id:owner}:{id:'other'}},error:null})},
 from(table){let rows=table.includes('events')?events:alloc;let result=rows,cols;
  const q={select(c){cols=c;return q},eq(k,v){result=result.filter(x=>x[k]===v);return q},order(){return q},limit(){return q},maybeSingle:async()=>({data:result[0]||null,error:null}),then(resolve){resolve({data:result,error:null})}};return q},
 async rpc(name,p){
  if(name==='pf_transfer_event_create_v2'){const e={id:p.p_id,name:p.p_name,guest_token:p.p_token,guest_hash:p.p_hash,created_at:new Date().toISOString(),expires_at:new Date(Date.now()+p.p_days*864e5).toISOString(),disabled_at:null};events.push(e);return {data:{id:e.id,name:e.name,createdAt:e.created_at,end:e.expires_at,disabled:false},error:null}}
  if(name==='pf_transfer_event_stop_v2'){const e=events.find(x=>x.id===p.p_id);if(e)e.disabled_at=new Date().toISOString();return {data:!!e,error:null}}
  if(name==='pf_transfer_reserve_v2'){
   const old=alloc.find(a=>a.event_id===p.p_event&&a.signature===p.p_signature);if(old)return {data:old.entry,error:null};
   const legacyOnly=p.p_legacy.filter(x=>!alloc.some(a=>a.event_id==='legacy'&&a.slot===x.id));
   if(alloc.length+legacyOnly.length>=10||[...alloc,...legacyOnly].reduce((n,x)=>n+x.size,0)+p.p_size>150e6)return {data:null,error:null};
   const slot=Array.from({length:10},(_,i)=>String(i+1)).find(n=>!alloc.some(a=>a.event_id===p.p_event&&a.slot===n)&&(p.p_event!=='legacy'||!legacyOnly.some(x=>x.id===n)));
   const entry={...p.p_candidate,id:slot,size:p.p_size,key:p.p_signature};alloc.push({event_id:p.p_event,slot,signature:p.p_signature,size:p.p_size,entry});return {data:entry,error:null}
  }throw Error(name);
 }};
let handler;globalThis.Deno={env:{get:k=>({PF_TRANSFER_LEGACY_GUEST:legacy,PF_TRANSFER_OWNER_ID:owner,SUPABASE_URL:'https://test',SUPABASE_SERVICE_ROLE_KEY:'fake'})[k]},serve:f=>{handler=f}};
globalThis.__fakeClient=client;
const temp=await fs.mkdtemp(path.join(os.tmpdir(),'pf16-test-'));
try{
 const source=await fs.readFile(new URL('../docs/Live-1.16-Event-Transfer-edge.template.ts',import.meta.url),'utf8');
 await fs.writeFile(path.join(temp,'edge.mts'),source.replace(/^import .*\n/,"const createClient=()=>globalThis.__fakeClient;\n"));
 await import(pathToFileURL(path.join(temp,'edge.mts')));
 const call=async(a,{ticket='',owner=false,body=null,ori=origin}={})=>handler(new Request('https://test/functions/v1/pf-transfer-dec26?a='+a,{method:'POST',headers:{origin:ori,'x-ticket':ticket,...(owner?{authorization:'Bearer owner-jwt'}:{}),...(body?{'content-length':String(body.length)}:{})},body}));
 const j=async(a,options)=>{const r=await call(a,options);return {status:r.status,...await r.json()}};
 const v=new Uint8Array(24);v.set([0x1a,0x45,0xdf,0xa3]);v[5]=12;
 const part=(key,extra='')=>'part&i=0&size='+v.length+'&key='+key+'&terms=PF-2026-12-26-R1&rights=yes&license=yes&consent=yes&personal=no'+extra;
 assert.equal((await j('create-event&name=A&days=7')).status,403);
 assert.equal((await j('list-all',{ticket:legacy})).status,403);
 assert.equal((await j('status',{ticket:'invalid'})).status,403);
 // Legacy is valid until its historical deadline; no forced extension in tests.
 const l=await j('status',{ticket:legacy});assert.ok(l.status===200||l.status===410);
 assert.equal((await j('create-event&name=Invalid&days=31',{owner:true})).status,400);
 const a=(await j('create-event&name=Event%20A&days=7',{owner:true})).event,b=(await j('create-event&name=Event%20B&days=2',{owner:true})).event;
 assert.notEqual(a.id,b.id);assert.equal(Date.parse(a.end)-Date.parse(a.createdAt),7*864e5);
 const g1=(await j('event&event='+a.id,{owner:true})).guest,g2=(await j('event&event='+b.id,{owner:true})).guest;assert.notEqual(g1,g2);
 assert.equal((await j('event&event='+a.id,{ticket:g1})).status,403);
 assert.equal((await j('status',{ticket:g1})).event.name,'Event A');
 assert.equal((await j('status',{ticket:g2})).event.name,'Event B');
 assert.equal((await j(part('1'.repeat(64)).replace('license=yes','license=no'),{ticket:g1,body:v})).status,428);
 assert.equal((await j(part('1'.repeat(64)),{ticket:g1,body:v})).slot,'1');
 v[5]=99;
 assert.equal((await j(part('2'.repeat(64)),{ticket:g2,body:v})).slot,'1');
 const all=await j('list-all',{owner:true});assert.equal(all.clips.length,2);assert.equal(all.remaining,150e6-48);
 assert.ok(!JSON.stringify(all).includes(g1)&&!JSON.stringify(all).includes(g2));
 const one=await call('get&id=1&event='+a.id,{owner:true}),two=await call('get&id=1&event='+b.id,{owner:true});
 assert.equal(new Uint8Array(await one.arrayBuffer())[5],12);assert.equal(new Uint8Array(await two.arrayBuffer())[5],99);
 assert.equal((await call('get&id=1&event='+a.id,{ticket:g1})).status,403);
 assert.equal((await j('list',{owner:true})).clips.length,0);
 const share=(await j('share&id=1&event='+b.id,{owner:true})).secret;
 assert.equal(new Uint8Array(await (await call('redeem',{ticket:share})).arrayBuffer())[5],99);
 assert.equal((await call('redeem',{ticket:share})).status,410);
 assert.equal((await j('stop&event='+a.id,{owner:true})).ok,true);
 assert.equal((await j('status',{ticket:g1})).status,410);
 assert.equal((await j('status',{ticket:g2})).status,200);
 assert.equal((await call('get&id=1&event='+a.id,{owner:true})).status,200);
 events.find(e=>e.id===b.id).expires_at=new Date(Date.now()-1000).toISOString();
 assert.equal((await j('status',{ticket:g2})).status,410);
 assert.equal((await j('event&event='+b.id,{owner:true})).status,410);
 assert.equal((await j('status',{ticket:g1,ori:'https://evil.invalid'})).status,403);
 console.log('PASS event backend: owner-only registry/QR, unique guest, expiry, consent, two same-number clips isolated, shared quota, protected download, one-use links, disable/retention, origin.');
}finally{await fs.rm(temp,{recursive:true,force:true})}
