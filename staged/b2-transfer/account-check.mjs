// Read-only audit; requires explicitly supplied account-wide and scoped credentials.
// This does not enable uploads, alter caps, change keys, or upload/download any media.
import {authorize} from './provider.mjs';import {scanAccount,MAX_ACCOUNT} from './policy.mjs';
export async function auditAccount({inventory,writer,fetcher=fetch,maxCalls=24}){
 const full=await authorize({...inventory,accountWide:true,fetcher});const scoped=await authorize({...writer,auditPartsOnly:true,fetcher});if(full.accountId!==scoped.accountId)throw Error('account_mismatch');
 let writerBucketSeen=false;
 const checked=async(op,p)=>{const r=await full.call(op,p);if(op==='b2_list_buckets'){writerBucketSeen=Array.isArray(r.buckets)&&r.buckets.some(b=>b.bucketId===scoped.bucketId&&b.bucketName==='phoenix-flames-editor-media'&&b.bucketType==='allPrivate'&&b.accountId===full.accountId);if(!writerBucketSeen)throw Error('inventory_bucket_missing')}return r};
 const result=await scanAccount(checked,full.accountId,{maxCalls,listParts:(p,bucketId)=>{if(bucketId!==scoped.bucketId)throw Error('pending_outside_writer_scope');return scoped.listParts(p)}});return {...result,storageHeadroom:Math.max(0,MAX_ACCOUNT-result.baselineBytes),accountId:full.accountId,accountScopeVerified:true,privateBucketVerified:true,activationAllowed:false,reason:'Requires maintenance freeze, external writer exclusion, provider caps and actual B2/Supabase egress verification'};
}
// Calculates a conservative *proposal* from separately observed provider counters, never activates.
// A current average is not a guaranteed monthly minimum; caller must use a defensible lower bound.
export function proposeBudgets({audit,b2MonthlyAverageLowerBound,b2EgressUsed,supabaseUncachedUsed,b2OtherReserved=0,supabaseOtherReserved=0,marginBytes=250_000_000,capsConfirmed=false,exclusiveWriterConfirmed=false,windowEnd,now=Date.now()}){
 const zero=reason=>({storageBytes:0,b2EgressBytes:0,supabaseEgressBytes:0,activationAllowed:false,reason});
 const nums=[audit?.baselineBytes,b2MonthlyAverageLowerBound,b2EgressUsed,supabaseUncachedUsed,b2OtherReserved,supabaseOtherReserved,marginBytes];
 if(!audit?.complete||!audit.accountScopeVerified||!audit.privateBucketVerified||!capsConfirmed||!exclusiveWriterConfirmed||nums.some(n=>!Number.isSafeInteger(n)||n<0)||marginBytes<250_000_000||!Number.isFinite(Date.parse(windowEnd))||Date.parse(windowEnd)<=now)return zero('unverified_or_expired');
 const storageBytes=Math.max(0,MAX_ACCOUNT-audit.baselineBytes),b2EgressBytes=Math.max(0,Math.min(27_000_000_000,3*b2MonthlyAverageLowerBound-b2EgressUsed-b2OtherReserved-marginBytes)),supabaseEgressBytes=Math.max(0,5_000_000_000-supabaseUncachedUsed-supabaseOtherReserved-marginBytes);
 return {storageBytes,b2EgressBytes,supabaseEgressBytes,activationAllowed:false,reason:'Proposal only; requires verified live readings, exclusive writer freeze and explicit release gate'};
}
