// Read-only audit; requires explicitly supplied account-wide and scoped credentials.
// This does not enable uploads, alter caps, change keys, or upload/download any media.
import {authorize} from './provider.mjs';import {scanAccount,MAX_ACCOUNT} from './policy.mjs';
export async function auditAccount({inventory,writer,fetcher=fetch}){
 const full=await authorize({...inventory,accountWide:true,fetcher});const scoped=await authorize({...writer,fetcher});if(full.accountId!==scoped.accountId)throw Error('account_mismatch');
 const result=await scanAccount(full.call,full.accountId);return {...result,storageHeadroom:Math.max(0,MAX_ACCOUNT-result.baselineBytes),accountId:full.accountId,accountScopeVerified:true,privateBucketVerified:true,activationAllowed:false,reason:'Requires maintenance freeze, external writer exclusion, provider caps and actual B2/Supabase egress verification'};
}
