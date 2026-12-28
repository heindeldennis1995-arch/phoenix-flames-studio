export const MAX_FILE=2_000_000_000, MAX_ACCOUNT=9_000_000_000, PART=10_000_000, MAX_CLIPS=10;
export const MIN_FILE=5_000_001; // B2 large files require two parts; smaller clips stay in existing transfer.
export const validSize=n=>Number.isSafeInteger(n)&&n>=MIN_FILE&&n<=MAX_FILE;
export const partSize=(size,i)=>{if(!validSize(size)||!Number.isInteger(i)||i<0||i>=Math.ceil(size/PART))throw Error('invalid_part');return Math.min(PART,size-i*PART)};
// A small B2 upload still needs two parts, the first must be at least 5 MB.
export const plan=size=>{if(!validSize(size))throw Error('invalid_size');return size<=PART?[5_000_000,size-5_000_000]:Array.from({length:Math.ceil(size/PART)},(_,i)=>partSize(size,i))};
export const hex=bytes=>Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('');
export const digest=async(bytes,algorithm='SHA-256')=>hex(await crypto.subtle.digest(algorithm,bytes));
export const isHex=(s,n)=>typeof s==='string'&&s.length===n&&/^[a-f0-9]+$/.test(s);
export function detect(bytes){const str=i=>String.fromCharCode(...bytes.slice(i,i+4));return str(4)==='ftyp'?(str(8)==='qt  '?'video/quicktime':'video/mp4'):str(0)==='\x1aE\xdf\xa3'?'video/webm':null}
export function capacity(state){
 if(!state||state.enabled!==true||state.accountVerified!==true||state.capsVerified!==true||state.exclusiveWriter!==true||!Number.isSafeInteger(state.baselineBytes)||state.baselineBytes<0||!Number.isSafeInteger(state.reservedBytes)||state.reservedBytes<0)return 0;
 return Math.max(0,MAX_ACCOUNT-state.baselineBytes-state.reservedBytes);
}
// All buckets, all file versions, unfinished parts. Fail closed on incomplete scans.
export async function scanAccount(call,accountId,{maxCalls=100,listParts=(p,_bucketId)=>call('b2_list_parts',p)}={}){
 let calls=0,total=0;const checked=async(op,p,bucketId)=>{if(++calls>maxCalls)throw Error('scan_limit');const r=await (op==='b2_list_parts'?listParts(p,bucketId):call(op,p));if(!r||typeof r!=='object')throw Error('invalid_response');return r};
 const add=n=>{if(!Number.isSafeInteger(n)||n<0||!Number.isSafeInteger(total+n))throw Error('invalid_size');total+=n};
 const id=s=>typeof s==='string'&&s.length>0&&s.length<=1024;
 const buckets=await checked('b2_list_buckets',{accountId});if(!Array.isArray(buckets.buckets))throw Error('invalid_buckets');
 const bucketIds=new Set(),fileIds=new Set();
 for(const b of buckets.buckets){
  if(!id(b.bucketId)||b.accountId!==accountId||bucketIds.has(b.bucketId))throw Error('invalid_bucket');bucketIds.add(b.bucketId);
  let cursor={},seen=new Set(),starts=new Set();
  while(true){const r=await checked('b2_list_file_versions',{bucketId:b.bucketId,maxFileCount:1000,...cursor});if(!Array.isArray(r.files))throw Error('invalid_versions');
   for(const f of r.files){if(f.bucketId!==b.bucketId||!id(f.fileId)||fileIds.has(f.fileId))throw Error('invalid_version');fileIds.add(f.fileId);if(f.action==='upload')add(f.contentLength);else if(f.action==='start')starts.add(f.fileId);else if(f.action!=='hide')throw Error('unknown_action')}
   if(r.nextFileName===null&&r.nextFileId===null)break;if(!id(r.nextFileName)||!id(r.nextFileId))throw Error('invalid_cursor');const k=JSON.stringify([r.nextFileName,r.nextFileId]);if(seen.has(k))throw Error('cursor_loop');seen.add(k);cursor={startFileName:r.nextFileName,startFileId:r.nextFileId};
  }
  cursor={};seen=new Set();const pending=new Set();
  while(true){const r=await checked('b2_list_unfinished_large_files',{bucketId:b.bucketId,maxFileCount:100,...cursor});if(!Array.isArray(r.files))throw Error('invalid_pending');
   for(const f of r.files){if(f.bucketId!==b.bucketId||!id(f.fileId)||pending.has(f.fileId)||(fileIds.has(f.fileId)&&!starts.has(f.fileId)))throw Error('invalid_pending');pending.add(f.fileId);let p={},pseen=new Set(),numbers=new Set();
    while(true){const r=await checked('b2_list_parts',{fileId:f.fileId,maxPartCount:1000,...p},b.bucketId);if(!Array.isArray(r.parts))throw Error('invalid_parts');for(const z of r.parts){if(z.fileId!==f.fileId||!Number.isInteger(z.partNumber)||z.partNumber<1||numbers.has(z.partNumber))throw Error('invalid_part');numbers.add(z.partNumber);add(z.contentLength)}if(r.nextPartNumber===null)break;if(!Number.isInteger(r.nextPartNumber)||r.nextPartNumber<1||pseen.has(r.nextPartNumber))throw Error('invalid_cursor');pseen.add(r.nextPartNumber);p={startPartNumber:r.nextPartNumber};}
   }
   if(r.nextFileId===null)break;if(!id(r.nextFileId)||seen.has(r.nextFileId))throw Error('invalid_cursor');seen.add(r.nextFileId);cursor={startFileId:r.nextFileId};
  }
  for(const f of starts)if(!pending.has(f))throw Error('inventory_changed');
 }
 return {baselineBytes:total,buckets:bucketIds.size,calls,complete:true};
}
