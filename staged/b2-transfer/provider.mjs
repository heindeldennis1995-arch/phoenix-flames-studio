import {digest} from './policy.mjs';
const apiHost=/^https:\/\/api[0-9]+\.backblazeb2\.com$/;
const uploadHost=/^pod-[a-z0-9-]+\.backblazeb2\.com$/;
export async function authorize({keyId,key,fetcher=fetch,accountWide=false,auditPartsOnly=false,bucketName='phoenix-flames-editor-media'}){
 if(!keyId||!key)throw Error('configuration');
 const request=async(url,init)=>{const r=await fetcher(url,{...init,redirect:'error',signal:AbortSignal.timeout(35_000)});if(!r.ok)throw Error('provider_error');return r.json()};
 const a=await request('https://api.backblazeb2.com/b2api/v4/b2_authorize_account',{headers:{Authorization:'Basic '+btoa(keyId+':'+key)}});
 const s=a.apiInfo?.storageApi,allowed=s?.allowed;
 if(!apiHost.test(s?.apiUrl)||typeof a.authorizationToken!=='string'||typeof a.accountId!=='string'||!Array.isArray(allowed?.capabilities)||allowed.namePrefix)throw Error('scope');
 if(accountWide){if(auditPartsOnly||allowed.buckets!==null||!['listBuckets','listFiles'].every(c=>allowed.capabilities.includes(c)))throw Error('account_scope');if(allowed.capabilities.some(c=>typeof c!=='string'||/^(write|delete|bypass)/i.test(c)))throw Error('inventory_not_read_only');}
 else if(!Array.isArray(allowed.buckets)||allowed.buckets.length!==1||allowed.buckets[0].name!==bucketName||!['listBuckets','listFiles','writeFiles'].every(c=>allowed.capabilities.includes(c)))throw Error('bucket_scope');
 const permitted=new Set(accountWide?['b2_list_buckets','b2_list_file_versions','b2_list_unfinished_large_files']:auditPartsOnly?['b2_list_buckets','b2_list_parts']:['b2_list_buckets','b2_start_large_file','b2_get_upload_part_url','b2_finish_large_file','b2_get_file_info','b2_list_parts']);
 const call=(op,body)=>{if(!permitted.has(op))throw Error('operation');return request(s.apiUrl+'/b2api/v4/'+op,{method:'POST',headers:{Authorization:a.authorizationToken,'Content-Type':'application/json'},body:JSON.stringify(body)})};
 if(accountWide)return {accountId:a.accountId,call};
 const bucketId=allowed.buckets[0].id;if(typeof bucketId!=='string'||!bucketId)throw Error('bucket_scope');
 const b=await call('b2_list_buckets',{accountId:a.accountId,bucketId});if(b.buckets?.length!==1||b.buckets[0].bucketId!==bucketId||b.buckets[0].bucketName!==bucketName||b.buckets[0].bucketType!=='allPrivate')throw Error('private_bucket');
 if(auditPartsOnly)return {accountId:a.accountId,bucketId,listParts:(p)=>call('b2_list_parts',p)};
 return {accountId:a.accountId,bucketId,async start(name,type){const r=await call('b2_start_large_file',{bucketId,fileName:name,contentType:type,serverSideEncryption:{mode:'SSE-B2',algorithm:'AES256'}});if(r.bucketId!==bucketId||r.fileName!==name||typeof r.fileId!=='string'||!r.fileId)throw Error('start_response');return r.fileId},async part(fileId,number,bytes,sha){
  if(await digest(bytes,'SHA-1')!==sha)throw Error('checksum');const u=await call('b2_get_upload_part_url',{fileId});const url=new URL(u.uploadUrl);if(url.protocol!=='https:'||url.port||url.username||url.password||!uploadHost.test(url.hostname)||!url.pathname.startsWith('/b2api/')||typeof u.authorizationToken!=='string')throw Error('upload_url');
  const r=await request(url.href,{method:'POST',headers:{Authorization:u.authorizationToken,'X-Bz-Part-Number':String(number),'X-Bz-Content-Sha1':sha,'Content-Length':String(bytes.byteLength)},body:bytes});if(r.fileId!==fileId||r.partNumber!==number||r.contentLength!==bytes.byteLength||r.contentSha1!==sha)throw Error('part_response');return sha;
 },async finish(fileId,shas,size,name){let r;try{r=await call('b2_finish_large_file',{fileId,partSha1Array:shas})}catch{r=await call('b2_get_file_info',{fileId})}if(r.fileId!==fileId||r.bucketId!==bucketId||r.fileName!==name||r.contentLength!==size||r.action!=='upload')throw Error('finish_response');return r.fileId},async download(fileId,start,length,size){
  if(!allowed.capabilities.includes('readFiles')||!/^https:\/\/f[0-9]+\.backblazeb2\.com$/.test(s.downloadUrl)||typeof fileId!=='string'||!Number.isSafeInteger(start)||!Number.isSafeInteger(length)||!Number.isSafeInteger(size)||start<0||length<1||length>10_000_000||start+length>size)throw Error('download_scope');
  const end=start+length-1,url=s.downloadUrl+'/b2api/v4/b2_download_file_by_id?fileId='+encodeURIComponent(fileId);
  const r=await fetcher(url,{headers:{Authorization:a.authorizationToken,Range:`bytes=${start}-${end}`},redirect:'error',signal:AbortSignal.timeout(35_000)});
  if(r.status!==206||r.headers.get('content-range')!==`bytes ${start}-${end}/${size}`||Number(r.headers.get('content-length'))!==length||r.headers.get('x-bz-file-id')!==fileId){await r.body?.cancel();throw Error('download_response')}
  const reader=r.body?.getReader();if(!reader)throw Error('download_body');const bytes=new Uint8Array(length);let offset=0;
  try{while(true){const {value,done}=await reader.read();if(done)break;if(offset+value.length>length){await reader.cancel();throw Error('download_overflow')}bytes.set(value,offset);offset+=value.length}}finally{reader.releaseLock()}
  if(offset!==length)throw Error('download_truncated');return bytes;
 }};
}
