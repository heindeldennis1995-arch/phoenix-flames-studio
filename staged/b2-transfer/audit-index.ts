import {makeAuditHandler} from './audit-handler.mjs'
Deno.serve(makeAuditHandler({env:(name:string)=>Deno.env.get(name)||''}))
