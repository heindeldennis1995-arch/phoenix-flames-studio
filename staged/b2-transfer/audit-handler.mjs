// Isolated admin diagnostic. Never changes storage, database, caps, or deployment gates.
import {auditAccount} from './account-check.mjs';
const blocked={activationAllowed:false,mediaEnabled:false,allocatableBytes:0,downloadBudgetBytes:0};
const reply=(status,body)=>Response.json({...blocked,...body},{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
const codes=new Set(['configuration','provider_error','scope','account_scope','inventory_not_read_only','bucket_scope','private_bucket','account_mismatch','inventory_bucket_missing','pending_outside_writer_scope','scan_limit','invalid_response','invalid_buckets','invalid_bucket','invalid_versions','invalid_version','invalid_size','unknown_action','invalid_cursor','cursor_loop','invalid_pending','invalid_parts','invalid_part','inventory_changed']);
// The diagnostic-only token cannot authorize any other route. The gateway still verifies JWTs.
const tokenExpiry=Date.parse('2026-12-30T08:00:00Z');
const tokenFormat=/^[!-~]{32,128}$/;
async function equalSecret(expected,provided){
 if(!tokenFormat.test(expected||'')||!tokenFormat.test(provided||''))return false;
 const enc=new TextEncoder();
 const [a,b]=await Promise.all([expected,provided].map(x=>crypto.subtle.digest('SHA-256',enc.encode(x))));
 const x=new Uint8Array(a),y=new Uint8Array(b);let difference=0;
 for(let i=0;i<x.length;i++)difference|=x[i]^y[i];return difference===0;
}
const safeProviderCodes=new Set(['bad_request','bad_auth_token','expired_auth_token','unauthorized','invalid_auth_token','invalid_application_key','bad_bucket_id','invalid_bucket_id','cap_exceeded','storage_cap_exceeded','transaction_cap_exceeded','download_cap_exceeded','too_many_requests','service_unavailable','internal_error','not_found','payment_required','method_not_allowed','unsupported']);
const safeOps=new Set(['b2_list_buckets','b2_list_file_versions','b2_list_unfinished_large_files','b2_list_parts']);
export function makeAuditHandler({env,fetcher=fetch,audit=auditAccount,now=Date.now}){
 return async req=>{
  if(req.method!=='POST')return reply(405,{ok:false,code:'method'});
  // Never authorize from a decoded, unverified JWT or from request payload.
  // Retain service-role compatibility, or use a short-lived diagnostic-only token.
  const key=env('SUPABASE_SERVICE_ROLE_KEY');
  const service=!!key&&req.headers.get('authorization')==='Bearer '+key;
  const scoped=now()<tokenExpiry&&await equalSecret(env('B2_AUDIT_TEST_TOKEN'),req.headers.get('x-pf-audit-token'));
  if(!service&&!scoped)return reply(403,{ok:false,code:'admin_only'});
  let providerFailure=null,authCalls=0,bucketCalls=0;
  try{
   const signal=AbortSignal.timeout(20_000);
   const tracedFetch=async(url,init)=>{
    const op=new URL(url).pathname.split('/').pop();
    const step=op==='b2_authorize_account'?(++authCalls===1?'audit_authorize':'writer_authorize'):op==='b2_list_buckets'?(++bucketCalls===1?'writer_bucket_check':'account_bucket_list'):safeOps.has(op)?op:'other';
    const r=await fetcher(url,{...init,signal});
    if(!r.ok){
     let reason='unclassified';
     try{const j=await r.json();if(safeProviderCodes.has(j?.code))reason=j.code}catch{}
     providerFailure={providerStep:step,providerStatus:r.status,providerCode:reason};
    }
    return r;
   };
   const result=await audit({inventory:{keyId:env('B2_AUDIT_KEY_ID'),key:env('B2_AUDIT_APPLICATION_KEY')},writer:{keyId:env('B2_TRANSFER_KEY_ID'),key:env('B2_TRANSFER_APPLICATION_KEY')},fetcher:tracedFetch,maxCalls:24});
   return reply(200,{ok:true,complete:result.complete,accountScopeVerified:result.accountScopeVerified,privateBucketVerified:result.privateBucketVerified,baselineBytes:result.baselineBytes,storageHeadroom:result.storageHeadroom,buckets:result.buckets,inventoryCalls:result.calls,observedAt:new Date().toISOString(),snapshotAtomic:false});
  }catch(e){return reply(502,{ok:false,complete:false,accountScopeVerified:false,code:codes.has(e?.message)?e.message:'audit_failed',...(e?.message==='provider_error'&&providerFailure?providerFailure:{})});}
 };
}
