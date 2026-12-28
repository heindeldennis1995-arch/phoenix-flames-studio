import {createDownloads} from './download.mjs';
const uuid=/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/;
export function createTeam({ledger,provider,enabled=false}){
 const ready=actor=>{if(!enabled||!uuid.test(actor||''))throw Error('team_disabled')};
 return {async list(actor){ready(actor);return ledger.list(actor)},async adopt(actor,id,confirmed,owner){ready(actor);if(!owner||!uuid.test(id)||confirmed!==true)throw Error('owner_only');return ledger.adopt(actor,id,confirmed)},async revoke(actor,id,owner){ready(actor);if(!owner||!uuid.test(id))throw Error('owner_only');return ledger.revoke(actor,id)},async range(actor,id,index){ready(actor);const download=createDownloads({enabled,provider,ledger:{charge:(clip,i)=>ledger.charge(actor,clip,i)}});return download.range({id,index})}};
}
export function supabaseTeam(s){const rpc=async(name,args)=>{const {data,error}=await s.rpc('pf_b2_team_'+name+'_v5',args);if(error||data===null)throw Error('team_refused');return data};return {list:actor=>rpc('list',{p_actor:actor}),adopt:(actor,id,confirmed)=>rpc('adopt',{p_actor:actor,p_id:id,p_confirm:confirmed}),revoke:(actor,id)=>rpc('revoke',{p_actor:actor,p_id:id}),charge:(actor,id,index)=>rpc('charge',{p_actor:actor,p_id:id,p_i:index})};}
