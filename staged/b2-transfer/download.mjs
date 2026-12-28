import {plan,digest,isHex} from './policy.mjs';
const uuid=/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/;
const hexKey=()=>Array.from(crypto.getRandomValues(new Uint8Array(32)),n=>n.toString(16).padStart(2,'0')).join('');
const hashKey=key=>{if(!isHex(key,64))throw Error('invalid_ticket');return digest(new TextEncoder().encode(key))};
export const publicClip=r=>({id:r.id,event:r.event_id,date:r.created_at,size:r.size,proof:r.proof,mime:r.mime,storage:'b2'});
export function createDownloads({ledger,provider,enabled=false}){
 const ready=()=>{if(!enabled)throw Error('b2_disabled')};
 return {async list(){ready();return (await ledger.list()).map(r=>({...publicClip(r),partHashes:r.shas}))},async share(id){ready();if(!uuid.test(id))throw Error('invalid_clip');const key=hexKey();await ledger.share(id,await hashKey(key));return {secret:key}},async redeem(ticket){ready();const session=hexKey();const clip=await ledger.redeem(await hashKey(ticket),await hashKey(session));return {session,clip:publicClip(clip)}},async revoke(ticket){ready();return ledger.revoke(await hashKey(ticket))},async range({id,index,session=null}){
  ready();if(!uuid.test(id)||!Number.isInteger(index)||index<0||index>=200)throw Error('invalid_range');
  // Charge BEFORE any provider operation. Failed/repeated requests are never refunded.
  const row=await ledger.charge(id,index,session===null?null:await hashKey(session));
  if(!row?.complete||row.id!==id||!Array.isArray(row.shas)||!isHex(row.shas[index],40))throw Error('invalid_ledger');
  const parts=plan(row.size),length=parts[index],start=parts.slice(0,index).reduce((a,b)=>a+b,0);if(!length)throw Error('invalid_range');
  const b2=await provider();if(b2.accountId!==row.accountId)throw Error('account_mismatch');
  const bytes=await b2.download(row.file_id,start,length,row.size);if(bytes.byteLength!==length||await digest(bytes,'SHA-1')!==row.shas[index])throw Error('checksum');
  return {bytes,start,length,size:row.size,mime:row.mime};
 }};
}
export function supabaseDownloads(s){const rpc=async(name,args)=>{const {data,error}=await s.rpc('pf_b2_'+name+'_v4',args);if(error||data===null)throw Error('download_refused');return data};return {
 async list(){const {data,error}=await s.from('pf_b2_upload_v3').select('id,event_id,created_at,size,proof,mime,shas').eq('complete',true).limit(11);if(error||!Array.isArray(data)||data.length>10)throw Error('list_refused');return data},
 share:(id,hash)=>rpc('share',{p_id:id,p_hash:hash}),redeem:(hash,session)=>rpc('redeem',{p_hash:hash,p_session:session}),revoke:hash=>rpc('revoke',{p_hash:hash}),charge:(id,index,session)=>rpc('charge',{p_id:id,p_i:index,p_session:session})};}
