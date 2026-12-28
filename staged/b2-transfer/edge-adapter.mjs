import {createTransfer,supabaseLedger} from './service.mjs';
import {authorize} from './provider.mjs';
import {PART} from './policy.mjs';
// Called only AFTER the original QR/event/consent checks. No new public credential.
export function attachB2({s,terms,env,reply,fail}){
 const enabled=env('PF_B2_STAGING_ENABLED')==='true'&&env('PF_B2_OWNER_WORKFLOW_VERIFIED')==='true';
 const transfer=createTransfer({ledger:supabaseLedger(s),provider:()=>authorize({keyId:env('B2_KEY_ID'),key:env('B2_APPLICATION_KEY')}),enabled,terms});
 return async(req,q,event)=>{
  const action=q.get('a');if(!['b2-status','b2-part'].includes(action))return null;
  if(action==='b2-status'){try{return reply(await transfer.status())}catch{return fail('B2 nicht verfügbar.',503)}}
  if(!(await transfer.status().catch(()=>({enabled:false}))).enabled)return fail('B2 nicht freigegeben.',503);
  if(q.get('terms')!==terms.version||['rights','license','consent'].some(k=>q.get(k)!=='yes')||!['yes','no'].includes(q.get('personal')))return fail('Nutzungsfreigabe fehlt.',428);
  const len=Number(req.headers.get('content-length'));if(!Number.isInteger(len)||len<1||len>PART)return fail('Dateiabschnitt ungültig.',413);
  // Read no more than the declared limit, even with a dishonest content-length.
  const bytes=new Uint8Array(len);let offset=0;const reader=req.body?.getReader();if(!reader)return fail('Dateiabschnitt fehlt.',400);
  try{while(true){const {value,done}=await reader.read();if(done)break;if(offset+value.length>len){await reader.cancel();return fail('Dateiabschnitt zu groß.',413)}bytes.set(value,offset);offset+=value.length}}catch{return fail('Übertragung unterbrochen.',400)}
  if(offset!==len)return fail('Übertragung unvollständig.',400);
  try{return reply(await transfer.part({event:event.id,key:q.get('key'),size:Number(q.get('size')),index:Number(q.get('i')),bytes,accepted:{version:terms.version,rights:true,license:true,consent:true,personal:q.get('personal')==='yes'}}))}catch{return fail('B2-Abschnitt nicht bestätigt. Kein weiterer Speicher freigegeben.',409)}
 };
}
