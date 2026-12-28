import {createTeam,supabaseTeam} from './team.mjs';
import {createTransfer,supabaseLedger} from './service.mjs';
import {authorize} from './provider.mjs';
import {createDownloads,supabaseDownloads} from './download.mjs';
import {PART} from './policy.mjs';
// Called only AFTER the original QR/event/consent checks. No new public credential.
export function attachB2({s,terms,env,reply,fail}){
 const enabled=env('PF_B2_STAGING_ENABLED')==='true'&&env('PF_B2_OWNER_WORKFLOW_VERIFIED')==='true';
 const provider=()=>authorize({keyId:env('B2_TRANSFER_KEY_ID'),key:env('B2_TRANSFER_APPLICATION_KEY')});
 const transfer=createTransfer({ledger:supabaseLedger(s),provider,enabled,terms});
 const downloads=createDownloads({ledger:supabaseDownloads(s),provider,enabled});
 const team=createTeam({ledger:supabaseTeam(s),provider,enabled});
 const guest=async(req,q,event,legacy=[])=>{
  const action=q.get('a');if(!['b2-status','b2-part'].includes(action))return null;
  if(action==='b2-status'){try{return reply(await transfer.status())}catch{return fail('B2 nicht verfügbar.',503)}}
  if(!(await transfer.status().catch(()=>({enabled:false}))).enabled)return fail('B2 nicht freigegeben.',503);
  if(q.get('terms')!==terms.version||['rights','license','consent'].some(k=>q.get(k)!=='yes')||!['yes','no'].includes(q.get('personal')))return fail('Nutzungsfreigabe fehlt.',428);
  const len=Number(req.headers.get('content-length'));if(!Number.isInteger(len)||len<1||len>PART)return fail('Dateiabschnitt ungültig.',413);
  // Read no more than the declared limit, even with a dishonest content-length.
  const bytes=new Uint8Array(len);let offset=0;const reader=req.body?.getReader();if(!reader)return fail('Dateiabschnitt fehlt.',400);
  try{while(true){const {value,done}=await reader.read();if(done)break;if(offset+value.length>len){await reader.cancel();return fail('Dateiabschnitt zu groß.',413)}bytes.set(value,offset);offset+=value.length}}catch{return fail('Übertragung unterbrochen.',400)}
  if(offset!==len)return fail('Übertragung unvollständig.',400);
  try{return reply(await transfer.part({event:event.id,key:q.get('key'),size:Number(q.get('size')),index:Number(q.get('i')),bytes,legacy,accepted:{version:terms.version,rights:true,license:true,consent:true,personal:q.get('personal')==='yes'}}))}catch{return fail('B2-Abschnitt nicht bestätigt. Kein weiterer Speicher freigegeben.',409)}
 };
 const binary=r=>new Response(r.bytes,{status:200,headers:{'Content-Type':'application/octet-stream','Content-Length':String(r.length),'x-ext':r.mime==='video/quicktime'?'mov':r.mime==='video/webm'?'webm':'mp4','x-part-offset':String(r.start),'Access-Control-Allow-Origin':'https://heindeldennis1995-arch.github.io','Access-Control-Expose-Headers':'x-ext,x-part-offset,content-length','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
 return {guest,async team(q,actor,owner){const a=q.get('a'),id=q.get('id');try{if(a==='b2-team-list')return reply({clips:await team.list(actor),owner});if(a==='b2-team-adopt')return reply(await team.adopt(actor,id,q.get('confirm')==='yes',owner));if(a==='b2-team-revoke')return reply({ok:await team.revoke(actor,id,owner)});if(a==='b2-team-part')return binary(await team.range(actor,id,Number(q.get('i'))));return null}catch{return fail('B2-Teamzugriff oder Downloadbudget gesperrt.',403)}},status:()=>transfer.status(),async owner(q,ticket){const a=q.get('a'),id=q.get('id');try{if(a==='b2-list')return reply({clips:await downloads.list()});if(a==='b2-share')return reply(await downloads.share(id));if(a==='b2-revoke')return reply({ok:await downloads.revoke(ticket)});if(a==='b2-get-part')return binary(await downloads.range({id,index:Number(q.get('i'))}));return null}catch{return fail('B2-Download nicht bestätigt oder Speicherbudget gesperrt.',409)}},async redeem(q,ticket){try{if(q.get('a')==='b2-redeem')return reply(await downloads.redeem(ticket));if(q.get('a')==='b2-redeem-part')return binary(await downloads.range({id:q.get('id'),index:Number(q.get('i')),session:ticket}));return null}catch{return fail('Freigabe ungültig oder Downloadbudget gesperrt.',409)}}};
}
