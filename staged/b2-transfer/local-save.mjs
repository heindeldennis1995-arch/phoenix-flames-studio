import {downloadB2} from './client.mjs';
import {MAX_FILE,validSize} from './policy.mjs';
const safeName=clip=>'Phoenix-'+String(clip.id).replace(/[^a-zA-Z0-9-]/g,'').slice(0,64)+'.'+(clip.mime==='video/quicktime'?'mov':clip.mime==='video/webm'?'webm':'mp4');
export async function prepareTarget({clip,picker=globalThis.showSaveFilePicker?.bind(globalThis),storage=globalThis.navigator?.storage,allowPrivateDisk=false}){
 if(!validSize(clip.size)||clip.size>MAX_FILE)throw Error('Ungültige Dateigröße');
 if(picker){const handle=await picker({suggestedName:safeName(clip)});return {handle,writer:await handle.createWritable(),privateDisk:false,dispose:async()=>{}}}
 if(!allowPrivateDisk||typeof storage?.getDirectory!=='function'||typeof storage?.estimate!=='function')throw Error('Kein kompatibler Dateispeicher verfügbar');
 const estimate=await storage.estimate();if(!Number.isFinite(estimate.quota)||!Number.isFinite(estimate.usage)||estimate.quota-estimate.usage<clip.size+50_000_000)throw Error('Nicht genug lokaler Speicher');
 const root=await storage.getDirectory(),dir=await root.getDirectoryHandle('phoenix-b2-temp',{create:true});
 const name=crypto.randomUUID()+'-'+safeName(clip),handle=await dir.getFileHandle(name,{create:true});
 let writer;try{writer=await handle.createWritable()}catch(e){await dir.removeEntry(name).catch(()=>{});throw e}
 return {handle,writer,privateDisk:true,dispose:async()=>dir.removeEntry(name)};
}
export async function receiveTarget({clip,api,target,session=null,current=()=>true,progress=()=>{},action='b2-get-part'}){
 const wrapped=(query,body,ticket)=>api(query.startsWith('b2-get-part')?query.replace('b2-get-part',action):query,body,ticket);
 try{await downloadB2({clip,api:wrapped,writer:target.writer,session,current,progress});return target}catch(e){await target.dispose().catch(()=>{});throw e}
}
