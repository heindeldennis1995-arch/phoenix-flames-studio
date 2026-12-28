import test from 'node:test';
import assert from 'node:assert/strict';
import {auditAccount} from '../staged/b2-transfer/account-check.mjs';
import {authorize} from '../staged/b2-transfer/provider.mjs';
import {makeAuditHandler} from '../staged/b2-transfer/audit-handler.mjs';
const main={bucketId:'b',bucketName:'phoenix-flames-editor-media',bucketType:'allPrivate',accountId:'acct'};
const extra={bucketId:'x',bucketName:'extra',bucketType:'allPrivate',accountId:'acct'};
function fixture({scope=null,readCaps=['listBuckets','listFiles','readFiles'],buckets=[main,extra],pending='b',same=true}={}){
 const calls=[];
 const fetcher=async(url,init)=>{
  const op=url.split('/').pop(),a=init.headers.Authorization;
  if(op==='b2_authorize_account'){
   const read=a==='Basic '+btoa('audit:secret');
   calls.push([op,read?'read':'writer']);
   return Response.json({accountId:read||same?'acct':'wrong',authorizationToken:read?'read':'writer',apiInfo:{storageApi:{apiUrl:'https://api003.backblazeb2.com',allowed:{buckets:read?scope:[{name:main.bucketName,id:main.bucketId}],namePrefix:null,capabilities:read?readCaps:['listBuckets','listFiles','writeFiles','readFiles']}}}});
  }
  const p=JSON.parse(init.body);calls.push([op,a,p]);
  if(op==='b2_list_buckets')return Response.json({buckets:a==='writer'?[main]:buckets});
  if(op==='b2_list_file_versions')return Response.json({files:[{bucketId:p.bucketId,fileId:'stored-'+p.bucketId,action:'upload',contentLength:100}],nextFileName:null,nextFileId:null});
  if(op==='b2_list_unfinished_large_files')return Response.json({files:p.bucketId===pending?[{bucketId:p.bucketId,fileId:'pending'}]:[],nextFileId:null});
  if(op==='b2_list_parts'){assert.equal(a,'writer');return Response.json({parts:[{fileId:p.fileId,partNumber:1,contentLength:30}],nextPartNumber:null});}
  throw Error('unexpected operation');
 };
 return {calls,args:{inventory:{keyId:'audit',key:'secret'},writer:{keyId:'write',key:'secret'},fetcher}};
}
test('read-only all-bucket inventory, scoped parts only, historic bytes still included',async()=>{
 const f=fixture(),r=await auditAccount(f.args);assert.equal(r.baselineBytes,230);assert.equal(r.buckets,2);assert.equal(r.activationAllowed,false);
 assert.equal(f.calls.filter(c=>c[0]==='b2_list_parts').length,1);assert(f.calls.filter(c=>['b2_list_file_versions','b2_list_unfinished_large_files'].includes(c[0])).every(c=>c[1]==='read'));
});
test('unfinished upload outside writer scope blocks audit without requesting its parts',async()=>{const f=fixture({pending:'x'});await assert.rejects(auditAccount(f.args),/pending_outside_writer_scope/);assert(!f.calls.some(c=>c[0]==='b2_list_parts'))});
test('account-wide privileged or restricted audit key rejected before inventory',async()=>{for(const opts of [{readCaps:['listBuckets','listFiles','writeFiles']},{readCaps:['listBuckets','listFiles','deleteFiles']},{scope:[{name:main.bucketName,id:'b'}]}]){const f=fixture(opts);await assert.rejects(auditAccount(f.args),/inventory_not_read_only|account_scope/);assert.equal(f.calls.length,1)}});
test('cannot use read credentials to request parts, scoped audit authorization exposes no write or download methods',async()=>{const f=fixture();const ro=await authorize({...f.args.inventory,fetcher:f.args.fetcher,accountWide:true});assert.throws(()=>ro.call('b2_list_parts',{fileId:'x'}),/operation/);const w=await authorize({...f.args.writer,fetcher:f.args.fetcher,auditPartsOnly:true});for(const op of ['start','part','finish','download','call'])assert.equal(w[op],undefined)});
test('inventory mismatch and audit cap fail closed',async()=>{for(const [opts,pattern] of [[{same:false},/account_mismatch/],[{buckets:[extra]},/inventory_bucket_missing/]]){const f=fixture(opts);await assert.rejects(auditAccount(f.args),pattern)}const f=fixture();await assert.rejects(auditAccount({...f.args,maxCalls:1}),/scan_limit/)});
test('diagnostic authenticates before reading B2 or exposing metadata, denies GET',async()=>{let calls=0;const h=makeAuditHandler({env:k=>k==='SUPABASE_SERVICE_ROLE_KEY'?'test-secret':'',audit:async()=>{calls++;return {}}});for(const r of [new Request('https://test.local'),new Request('https://test.local',{method:'POST'}),new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer bad'}})]){assert([403,405].includes((await h(r)).status))}assert.equal(calls,0)});
test('diagnostic accepts exact project credential, reads separate secrets, outputs only aggregate, never enables',async()=>{const f=fixture();const env={SUPABASE_SERVICE_ROLE_KEY:'service',B2_AUDIT_KEY_ID:'audit',B2_AUDIT_APPLICATION_KEY:'secret',B2_TRANSFER_KEY_ID:'write',B2_TRANSFER_APPLICATION_KEY:'secret'};const h=makeAuditHandler({env:k=>env[k],fetcher:f.args.fetcher});const r=await h(new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer service'}}));assert.equal(r.status,200);const j=await r.json();assert.equal(j.baselineBytes,230);assert.equal(j.activationAllowed,false);assert.equal(j.allocatableBytes,0);assert.equal(j.snapshotAtomic,false);assert.equal(j.accountId,undefined);assert(!JSON.stringify(j).includes('secret'));assert.equal(r.headers.get('cache-control'),'no-store')});
test('diagnostic never leaks exception contents or creates headroom on error',async()=>{const h=makeAuditHandler({env:()=> 'service',audit:async()=>{throw Error('sensitive raw data')}});const r=await h(new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer service'}}));assert.equal(r.status,502);const j=await r.json();assert.equal(j.code,'audit_failed');assert.equal(j.allocatableBytes,0);assert.equal(j.accountScopeVerified,false)});
test('diagnostic-only high-entropy header authorizes without service-role but still never enables',async()=>{
 const token='test-only-example-not-a-real-token-1234567';let calls=0;
 const env={SUPABASE_SERVICE_ROLE_KEY:'service',B2_AUDIT_TEST_TOKEN:token};
 const h=makeAuditHandler({env:k=>env[k],now:()=>Date.parse('2026-12-28T08:00:00Z'),audit:async()=>{calls++;return {complete:true,baselineBytes:0}}});
 const request=new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer unrelated-gateway-jwt','x-pf-audit-token':token}});
 const r=await h(request);assert.equal(r.status,200);assert.equal(calls,1);assert.equal((await r.json()).activationAllowed,false);
});
test('diagnostic token fails closed if absent, incorrect, short, supplied in body or expired',async()=>{
 const token='test-only-example-not-a-real-token-1234567';let calls=0;
 const build=(secret,now)=>makeAuditHandler({env:k=>k==='B2_AUDIT_TEST_TOKEN'?secret:'',now:()=>Date.parse(now),audit:async()=>{calls++;return {}}});
 const before='2026-12-28T08:00:00Z',after='2026-12-30T08:00:00Z';
 for(const [h,opts] of [[build('',before),{headers:{'x-pf-audit-token':token}}],[build(token,before),{headers:{'x-pf-audit-token':token+'x'}}],[build('short',before),{headers:{'x-pf-audit-token':'short'}}],[build(token,before),{body:JSON.stringify({token})}],[build(token,after),{headers:{'x-pf-audit-token':token}}]]){const r=await h(new Request('https://test.local',{method:'POST',...opts}));assert.equal(r.status,403)}assert.equal(calls,0);
});
test('live diagnostic attributes provider authorization refusal to the correct key without leaking provider message',async()=>{
 for(const bad of ['audit','writer']){
  const f=fixture(),base=f.args.fetcher,env={SUPABASE_SERVICE_ROLE_KEY:'service',B2_AUDIT_KEY_ID:'audit',B2_AUDIT_APPLICATION_KEY:'secret',B2_TRANSFER_KEY_ID:'write',B2_TRANSFER_APPLICATION_KEY:'secret'};
  const h=makeAuditHandler({env:k=>env[k],fetcher:async(url,init)=>url.includes('authorize_account')&&init.headers.Authorization==='Basic '+btoa((bad==='audit'?'audit':'write')+':secret')?Response.json({code:'unauthorized',message:'private key and file data'}, {status:401}):base(url,init)});
  const res=await h(new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer service'}}));assert.equal(res.status,502);const j=await res.json();assert.equal(j.providerStep,bad+'_authorize');assert.equal(j.providerStatus,401);assert.equal(j.providerCode,'unauthorized');assert(!JSON.stringify(j).includes('private key'));assert.equal(j.allocatableBytes,0);
 }
});
test('diagnostic reports safe provider operation and status but suppresses unknown response codes',async()=>{
 const f=fixture(),env={SUPABASE_SERVICE_ROLE_KEY:'service',B2_AUDIT_KEY_ID:'audit',B2_AUDIT_APPLICATION_KEY:'secret',B2_TRANSFER_KEY_ID:'write',B2_TRANSFER_APPLICATION_KEY:'secret'};
 const h=makeAuditHandler({env:k=>env[k],fetcher:async(url,init)=>url.endsWith('b2_list_file_versions')?Response.json({code:'private-secret',message:'file metadata'}, {status:400}):f.args.fetcher(url,init)});
 const j=await (await h(new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer service'}}))).json();
 assert.equal(j.providerStep,'b2_list_file_versions');assert.equal(j.providerStatus,400);assert.equal(j.providerCode,'unclassified');assert(!JSON.stringify(j).includes('private-secret'));assert.equal(j.accountScopeVerified,false);
});
test('new writer credentials are required; old production secret names are never used as fallback',async()=>{
 const f=fixture(),env={SUPABASE_SERVICE_ROLE_KEY:'service',B2_AUDIT_KEY_ID:'audit',B2_AUDIT_APPLICATION_KEY:'secret',B2_KEY_ID:'legacy-key',B2_APPLICATION_KEY:'legacy-secret'};
 const h=makeAuditHandler({env:k=>env[k],fetcher:f.args.fetcher});
 const res=await h(new Request('https://test.local',{method:'POST',headers:{authorization:'Bearer service'}}));assert.equal(res.status,502);assert.equal((await res.json()).code,'configuration');
 assert.equal(f.calls.length,1);assert.deepEqual(f.calls[0],['b2_authorize_account','read']);
});
