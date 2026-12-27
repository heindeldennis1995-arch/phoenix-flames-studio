const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const code=html.slice(html.indexOf("const transferNoticeHost="),html.indexOf(" const check=r=>",html.indexOf("const transferNoticeHost=")));
const host='https://qgonbhgryxfdzwiuwolj.supabase.co',site='https://heindeldennis1995-arch.github.io';
const mail={setAttribute(k,v){this[k]=v},title:''},badge={hidden:true,textContent:''};
const store=new Map();let calls=[],payload,ok=true,status=200,wait=null;
const ctx={document:{hidden:false,body:{classList:{contains:()=>true}},getElementById:id=>id==='pfDashboardMail'?mail:id==='pfDashboardMailBadge'?badge:null,addEventListener(){}},location:{origin:site},localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)},AbortController,URL,setTimeout,clearTimeout,client:{supabaseUrl:host,auth:{getSession:async()=>({data:{session:{access_token:'test-token'}}})}},user:{id:'test-owner'},member:null,epoch:1,recoveryPending:false,fetch:async(url,opts)=>{calls.push({url,opts});if(wait)await wait;return {ok,status,json:async()=>payload}}};
vm.createContext(ctx);vm.runInContext(code,ctx);
const run=x=>vm.runInContext(x,ctx),resetTime=()=>run('transferNoticeLast=0');
const c=(id,second)=>({id:String(id),date:'2026-12-27T15:00:'+String(second).padStart(2,'0')+'.000Z',proof:{private:'not displayed'}});
(async()=>{
 await run('pollTransferNotice()');assert.equal(calls.length,0);
 ctx.member={name:'test'};ctx.recoveryPending=true;await run('pollTransferNotice()');assert.equal(calls.length,0);ctx.recoveryPending=false;
 ctx.location.origin='https://wrong.example';await run('pollTransferNotice()');assert.equal(calls.length,0);ctx.location.origin=site;
 payload={clips:[c(1,1),c(2,2)],reserved:3};await run('pollTransferNotice()');assert.equal(badge.textContent,'2');assert.equal(badge.hidden,false);assert.equal(calls[0].url,host+'/functions/v1/pf-transfer-dec26?a=list-all');assert.equal(calls[0].opts.headers.Authorization,'Bearer test-token');
 await run('pollTransferNotice()');assert.equal(calls.length,1); // rate limit
 ctx.payload=payload;run('transferInboxOpened(payload,client,epoch,user.id)');assert.equal(badge.hidden,true);assert.equal(store.size,1);assert(![...store.values()][0].includes('private'));
 resetTime();payload={clips:[c(1,1),c(2,2),c(3,3)],reserved:5};await run('pollTransferNotice()');assert.equal(badge.textContent,'1');
 resetTime();ok=false;status=403;await run('pollTransferNotice()');assert.equal(badge.hidden,true);assert.equal(badge.textContent,'');assert(!mail['aria-label'].includes('0'));
 ok=true;status=200;resetTime();let release;wait=new Promise(r=>release=r);const pending=run('pollTransferNotice()');await new Promise(r=>setImmediate(r));ctx.epoch++;run('resetTransferNotice()');release();await pending;wait=null;assert.equal(badge.hidden,true);
 resetTime();payload={clips:[c(1,1),c(2,2),c(3,3)]};await run('pollTransferNotice()');assert.equal(badge.textContent,'1');
 assert.equal(run("new Set(transferClipKeys({clips:[{id:'1',date:'2026-12-27T15:00:00Z',event:'a'.repeat(32)},{id:'1',date:'2026-12-27T15:00:00Z',event:'b'.repeat(32)}]})).size"),2);
 assert.throws(()=>run("transferClipKeys({clips:[{id:'bad',date:'invalid'}]})"),/Ungültiger/);
 assert.ok(html.includes("action==='list-all'")&&html.includes("transferInboxOpened(payload,connection,stamp,account)"));assert.ok(html.includes("mail.onclick=openTransfer"));
 console.log('PASS: no anonymous/wrong-origin/recovery polling, authenticated list only, unread completed uploads, rate limit, private metadata not stored, mark-read, new upload after reading, permission failure and stale-session guard.');
})().catch(e=>{console.error(e);process.exit(1)});
