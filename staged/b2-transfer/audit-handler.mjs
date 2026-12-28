// Isolated admin diagnostic. Never changes storage, database, caps, or deployment gates.
import {auditAccount} from './account-check.mjs';
const blocked={activationAllowed:false,mediaEnabled:false,allocatableBytes:0,downloadBudgetBytes:0};
const reply=(status,body)=>Response.json({...blocked,...body},{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
const codes=new Set(['configuration','provider_error','scope','account_scope','inventory_not_read_only','bucket_scope','private_bucket','account_mismatch','inventory_bucket_missing','pending_outside_writer_scope','scan_limit','invalid_response','invalid_buckets','invalid_bucket','invalid_versions','invalid_version','invalid_size','unknown_action','invalid_cursor','cursor_loop','invalid_pending','invalid_parts','invalid_part','inventory_changed']);
export function makeAuditHandler({env,fetcher=fetch,audit=auditAccount}){
 return async req=>{
  if(req.method!=='POST')return reply(405,{ok:false,code:'method'});
  // Only the existing project service-role credential may invoke via the project dashboard.
  // Never authorize from a decoded, unverified JWT or from request payload.
  const key=env('SUPABASE_SERVICE_ROLE_KEY');
  if(!key||req.headers.get('authorization')!=='Bearer '+key)return reply(403,{ok:false,code:'admin_only'});
  try{
   const signal=AbortSignal.timeout(20_000);
   const result=await audit({inventory:{keyId:env('B2_AUDIT_KEY_ID'),key:env('B2_AUDIT_APPLICATION_KEY')},writer:{keyId:env('B2_KEY_ID'),key:env('B2_APPLICATION_KEY')},fetcher:(url,init)=>fetcher(url,{...init,signal}),maxCalls:24});
   return reply(200,{ok:true,complete:result.complete,accountScopeVerified:result.accountScopeVerified,privateBucketVerified:result.privateBucketVerified,baselineBytes:result.baselineBytes,storageHeadroom:result.storageHeadroom,buckets:result.buckets,inventoryCalls:result.calls,observedAt:new Date().toISOString(),snapshotAtomic:false});
  }catch(e){return reply(502,{ok:false,complete:false,accountScopeVerified:false,code:codes.has(e?.message)?e.message:'audit_failed'});}
 };
}
