import {plan,digest} from './policy.mjs';
// Bounded memory fingerprint, including order and total size; no media leaves the browser here.
export async function fingerprint(file){const hashes=[];let offset=0;for(const length of plan(file.size)){hashes.push(await digest(await file.slice(offset,offset+length).arrayBuffer()));offset+=length}return digest(new TextEncoder().encode(JSON.stringify([file.size,...hashes])))}
export async function uploadB2({file,event,api,storage,accepted,progress=()=>{}}){
 if(!accepted||accepted.rights!==true||accepted.license!==true||accepted.consent!==true||typeof accepted.personal!=='boolean')throw Error('Nutzungsfreigabe fehlt');
 const personal=accepted.personal;
 const status=await api('b2-status');if(!status.enabled||file.size>status.limit)throw Error('B2 nicht freigegeben');
 const id='pf-b2-v3:'+event+':'+await fingerprint(file);let key=storage.getItem(id);if(!key){key=Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('');storage.setItem(id,key)}
 const parts=plan(file.size);let offset=0,result;
 // Server confirms or replays each part; never trust a local offset alone.
 for(let i=0;i<parts.length;i++){const bytes=file.slice(offset,offset+parts[i],'application/octet-stream');result=await api('b2-part&i='+i+'&size='+file.size+'&key='+key+'&terms=PF-2026-12-26-R1&rights=yes&license=yes&consent=yes&personal='+(personal?'yes':'no'),bytes);if(!result.ok||result.version!=='PF-2026-12-26-R1')throw Error('Bestätigung fehlt');offset+=parts[i];progress(offset,file.size);if(result.complete){progress(file.size,file.size);return result}}
 throw Error('Vollständigkeit nicht bestätigt');
}
// Use a disk-backed writer for large videos; no full 2 GB Blob is assembled.
export async function downloadB2({clip,api,writer,session=null,progress=()=>{},current=()=>true}){
 const parts=plan(clip.size);let offset=0;
 try{for(let i=0;i<parts.length;i++){
  if(!current())throw Error('Studio-Sitzung beendet');
  const r=await api((session?'b2-redeem-part':'b2-get-part')+'&id='+encodeURIComponent(clip.id)+'&i='+i,null,session??undefined);
  if(!current()||r.headers.get('x-part-offset')!==String(offset)||Number(r.headers.get('content-length'))!==parts[i])throw Error('Ungültiger Downloadabschnitt');
  const bytes=new Uint8Array(await r.arrayBuffer());if(!current()||bytes.length!==parts[i])throw Error('Download unvollständig');
  await writer.write(bytes);offset+=bytes.length;progress(offset,clip.size);
 }await writer.close();return offset}catch(e){await writer.abort?.().catch(()=>{});throw e}
}

export async function verifyLocalB2(file,clip,current=()=>true){
 if(file.size!==clip.size||!Array.isArray(clip.partHashes))throw Error('Original stimmt nicht überein');
 const parts=plan(clip.size);if(parts.length!==clip.partHashes.length)throw Error('Prüfsummen fehlen');let offset=0;
 for(let i=0;i<parts.length;i++){if(!current())throw Error('Studio-Sitzung beendet');const hash=await digest(await file.slice(offset,offset+parts[i]).arrayBuffer(),'SHA-1');if(hash!==clip.partHashes[i])throw Error('Original stimmt nicht überein');offset+=parts[i]}
 if(!current())throw Error('Studio-Sitzung beendet');return true;
}
