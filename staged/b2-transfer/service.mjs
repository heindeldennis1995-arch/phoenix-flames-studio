import {MAX_FILE,PART,plan,digest,isHex,detect} from './policy.mjs';
const version='PF-2026-12-26-R1';
export function createTransfer({ledger,provider,enabled=false,terms}){
 const status=async()=>{if(!enabled)return {enabled:false,limit:0,remaining:0};const s=await ledger.status();if(!s?.enabled||!s.accountId||!Number.isSafeInteger(s.remaining)||!Number.isSafeInteger(s.left)||s.remaining<0||s.remaining>9_000_000_000||s.left<0||s.left>10)return {enabled:false,limit:0,remaining:0};return {...s,limit:MAX_FILE,chunk:PART}};
 return {async status(){const {accountId,...s}=await status();return s},async part({event,key,size,index,bytes,accepted,legacy=[]}){
  const st=await status();if(!st.enabled)throw Error('b2_disabled');
  if(!event||!isHex(key,64)||!Number.isInteger(index)||!bytes||!accepted||accepted.rights!==true||accepted.license!==true||accepted.consent!==true||typeof accepted.personal!=='boolean'||accepted.version!==version)throw Error('invalid_request');
  const parts=plan(size);if(index<0||index>=parts.length||bytes.byteLength!==parts[index])throw Error('invalid_part');
  const signature=await digest(new TextEncoder().encode(key));const sha=await digest(bytes,'SHA-1');
  let row=await ledger.find(event,signature);
  const mime=index===0?detect(bytes):row?.mime;if(!mime)throw Error('invalid_video');
  if(!row){if(index!==0)throw Error('missing_first_part');const proof={terms,acceptedAt:new Date().toISOString(),clipId:'PF-B2-'+crypto.randomUUID(),accepted:{rights:true,license:true,consent:true,personal:accepted.personal}};row=await ledger.reserve({event,signature,size,proof,mime,account:st.accountId,legacy});}
  if(row.size!==size||row.mime!==mime||row.proof?.terms?.version!==version||row.proof?.accepted?.personal!==accepted.personal)throw Error('changed');
  const lock=crypto.randomUUID();row=await ledger.claim({id:row.id,event,signature,index,sha,lock,account:st.accountId});
  if(row.replayed)return {ok:true,slot:row.id,complete:row.complete,version};
  const name='transfer-v3/'+event+'/'+row.id;let fileId=row.file_id;
  try{
   await ledger.chargeUpload({id:row.id,index,lock});
   const b2=await provider();if(b2.accountId!==st.accountId)throw Error('account_mismatch');
   if(!fileId){fileId=await b2.start(name,mime);await ledger.save({id:row.id,lock,file:fileId,commit:false,complete:false});}
   const last=index===parts.length-1;
   try{await b2.part(fileId,index+1,bytes,sha)}catch(e){if(!last)throw e;/* A previous finish may have succeeded. Confirm via finish/info below. */}
   if(last)await b2.finish(fileId,[...row.shas,sha],size,name);
   const saved=await ledger.save({id:row.id,lock,file:fileId,commit:true,complete:last});
   return {ok:true,slot:saved.id,complete:saved.complete,version};
  }catch(e){if(fileId)await ledger.retry({id:row.id,lock}).catch(()=>{});throw e;}
 }};
}
export function supabaseLedger(s){const rpc=async(name,args={})=>{const {data,error}=await s.rpc('pf_b2_'+name+'_v3',args);if(error||data===null)throw Error('ledger_refused');return data};return {
 status:()=>rpc('status'),async find(event,signature){const {data,error}=await s.from('pf_b2_upload_v3').select('*').eq('event_id',event).eq('signature',signature).maybeSingle();if(error)throw Error('ledger_refused');return data},
 reserve:x=>rpc('reserve',{p_event:x.event,p_signature:x.signature,p_size:x.size,p_proof:x.proof,p_mime:x.mime,p_account:x.account,p_legacy:x.legacy}),claim:x=>rpc('claim',{p_id:x.id,p_event:x.event,p_signature:x.signature,p_i:x.index,p_sha:x.sha,p_lock:x.lock,p_account:x.account}),save:x=>rpc('save',{p_id:x.id,p_lock:x.lock,p_file:x.file,p_commit:x.commit,p_complete:x.complete}),retry:x=>rpc('retry',{p_id:x.id,p_lock:x.lock}),async chargeUpload(x){const {data,error}=await s.rpc('pf_b2_charge_upload_v4',{p_id:x.id,p_i:x.index,p_lock:x.lock});if(error||data!==true)throw Error('edge_budget')}};}
