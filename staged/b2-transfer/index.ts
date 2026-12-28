import {attachB2} from './edge-adapter.mjs'
import {createClient} from 'npm:@supabase/supabase-js@2.90.1'
const root=Deno.env.get('SUPABASE_URL')!
const s=createClient(root,Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!,{auth:{persistSession:false,autoRefreshToken:false}})
const bucket='pf-guest-dec26'
const b=s.storage.from(bucket)
const origin='https://heindeldennis1995-arch.github.io'
const headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'x-ticket,content-type,authorization','Access-Control-Allow-Methods':'POST, OPTIONS','Cache-Control':'no-store','Access-Control-Expose-Headers':'x-ext','X-Content-Type-Options':'nosniff'}
const end=Date.parse('2027-01-03T11:10:00Z')
const max=15000000
const json=(obj:unknown,status=200)=>Response.json(obj,{status,headers})
const fail=(msg:string,status=403)=>json({error:msg},status)
const hash=async (v:string)=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v))),n=>n.toString(16).padStart(2,'0')).join('')
async function list(folder:string){
 const {data,error}=await b.list(folder,{limit:100})
 if(error)throw error
 return data.filter(x=>x.name!=='.emptyFolderPlaceholder')
}
async function flag(path:string,value:string){
 const {error}=await b.upload(path,new TextEncoder().encode(value),{contentType:'application/octet-stream',upsert:false})
 return !error
}
async function read(path:string){
 const {data,error}=await b.download(path)
 if(error||!data)throw Error('missing')
 return data
}

const chunk=5000000, limit=45000000, budget=150000000
const legacyGuest=Deno.env.get('PF_TRANSFER_LEGACY_GUEST');if(!legacyGuest||!Deno.env.get('PF_TRANSFER_OWNER_ID'))throw Error('Transfer configuration missing');
const guestHash=await hash(legacyGuest)
const terms={"version": "PF-2026-12-26-R1", "rights": "Ich bin volljährig und darf diese Rechte an Bild und Ton einräumen. Alle weiteren erkennbaren Personen sind volljährig und mit der Übermittlung und den beschriebenen Nutzungen einschließlich Werbung einverstanden.", "license": "Ich räume Phoenix Flames ein einfaches, weltweites, zeitlich unbefristetes Nutzungsrecht für die hier genannten Zwecke ein, einschließlich Bearbeitung, Veröffentlichung, Social Media und kommerzieller Werbung für Phoenix Flames.", "scope": "Phoenix Flames darf das Video im Original und in Ausschnitten herunterladen, archivieren, kopieren, schneiden, das Format und die Farben ändern, es mit anderen Aufnahmen, Text, Effekten und rechtmäßig verwendeter Musik kombinieren und die so bearbeiteten Fassungen nutzen. Erlaubt sind die öffentliche Wiedergabe, Vorführung, Verbreitung und Online-Bereitstellung für die Öffentlichkeitsarbeit und kommerzielle Eigenwerbung von Phoenix Flames. Dazu gehören die Website, Instagram, TikTok, YouTube, Showreels, bezahlte Anzeigen, Präsentationen und Kundenakquise. Phoenix Flames darf den eingesetzten Plattformen die für diese Veröffentlichungen erforderlichen Rechte einräumen. Kein eigenständiger Weiterverkauf des Rohmaterials. Die Rechte der Urheber bleiben bestehen. Für die Einsendung ist kein Honorar vereinbart. Zwingende gesetzliche Ansprüche bleiben unberührt.", "consent": "Ich willige in die Verarbeitung meiner Daten für Empfang, Sichtung und Verwaltung der Freigabe ein. Ich kann diese Einwilligung jederzeit für die Zukunft widerrufen.", "personal": "Optional · Bin ich selbst erkennbar, darf Phoenix Flames mein Bild und meine Stimme für die hier beschriebenen öffentlichen und kommerziellen Zwecke einschließlich Werbung nutzen. Diese Einwilligung kann ich jederzeit für die Zukunft widerrufen."} as const
type Proof={terms:typeof terms,acceptedAt:string,clipId:string,accepted:{rights:boolean,license:boolean,consent:boolean,personal:boolean}}
type Entry={proof?:Proof,id:string,size:number,key?:string,type?:string,date:string}
const ext=(type:string)=>type.includes('webm')?'webm':type.includes('quicktime')?'mov':'mp4'
function detect(data:Uint8Array){
 const str=(i:number)=>String.fromCharCode(...data.slice(i,i+4))
 return str(4)==='ftyp'?(str(8)==='qt  '?'video/quicktime':'video/mp4'):str(0)==='\x1aE\xdf\xa3'?'video/webm':''
}
async function entries(prefix:string):Promise<Entry[]>{
 const legacy=await list(prefix+'clips')
 const records=await list(prefix+'reserve')
 return [...legacy.map(x=>({id:x.name,size:Number(x.metadata.size),date:x.created_at})),...await Promise.all(records.map(async x=>JSON.parse(await (await read(prefix+'reserve/'+x.name)).text())))]
}
// V1.16 event registry. Existing legacy storage and authorization are unchanged.
type EventInfo={id:string,name:string,createdAt:string,end:string,disabled:boolean}
type Allocation={event_id:string,slot:string,signature:string,size:number,entry:Entry}
const eventIdValid=(v:string)=>v==='legacy'||/^[a-f0-9]{32}$/.test(v)
const legacyEvent=():EventInfo=>({id:'legacy',name:'Feuerabend · 26.12.2026',createdAt:'2026-12-26T00:00:00+01:00',end:new Date(end).toISOString(),disabled:false})
const prefixFor=(id:string)=>id==='legacy'?'':'events-data/'+id+'/'
const eventPublic=(e:any):EventInfo=>({id:e.id,name:e.name,createdAt:e.created_at,end:e.expires_at,disabled:!!e.disabled_at})
async function eventById(id:string):Promise<EventInfo|null>{
 if(id==='legacy')return {...legacyEvent(),disabled:(await list('control')).some(x=>x.name==='stop')}
 if(!eventIdValid(id))return null
 const {data,error}=await s.from('pf_transfer_events_v2').select('id,name,created_at,expires_at,disabled_at').eq('id',id).maybeSingle()
 if(error)throw error
 return data?eventPublic(data):null
}
async function eventByGuest(ticket:string,h:string):Promise<EventInfo|null>{
 if(h===guestHash)return eventById('legacy')
 if(!/^[a-f0-9]{64}$/.test(ticket))return null
 const {data,error}=await s.from('pf_transfer_events_v2').select('id,name,created_at,expires_at,disabled_at').eq('guest_hash',h).maybeSingle()
 if(error)throw error
 return data?eventPublic(data):null
}
const inactive=(e:EventInfo)=>e.disabled||Date.now()>=Date.parse(e.end)
async function stopped(id:string){const e=await eventById(id);return !e||inactive(e)}
async function allEvents():Promise<EventInfo[]>{
 const {data,error}=await s.from('pf_transfer_events_v2').select('id,name,created_at,expires_at,disabled_at').order('created_at',{ascending:false}).limit(101)
 if(error||!data||data.length>100)throw Error('events')
 return [await eventById('legacy') as EventInfo,...data.map(eventPublic)]
}
async function allocations():Promise<Allocation[]>{
 const {data,error}=await s.from('pf_transfer_allocations_v2').select('event_id,slot,signature,size,entry').limit(11)
 if(error||!data||data.length>10)throw Error('allocations')
 for(const x of data){if(!eventIdValid(x.event_id)||!(/^(10|[1-9])$/).test(x.slot)||x.entry?.id!==x.slot||x.entry?.key!==x.signature||x.entry?.size!==x.size||!Number.isSafeInteger(x.size)||x.size<16||x.size>limit)throw Error('allocation metadata')}
 return data
}
async function snapshot(){
 const [raw,ledger]=await Promise.all([entries(''),allocations()])
 const map=new Map<string,Entry[]>()
 map.set('legacy',raw.slice())
 for(const row of ledger){
  const items=map.get(row.event_id)||[]
  const old=items.find(x=>x.id===row.slot)
  if(old){if(old.size!==row.size||old.key!==row.signature)throw Error('reservation mismatch')}
  else items.push(row.entry)
  map.set(row.event_id,items)
 }
 const all=[...map.values()].flat()
 if(all.some(x=>!(/^(10|[1-9])$/).test(x.id)||!Number.isSafeInteger(x.size)||x.size<16||x.size>limit))throw Error('entry metadata')
 const used=all.reduce((n,x)=>n+x.size,0)
 return {raw,map,reserved:all.length,left:Math.max(0,10-all.length),remaining:Math.max(0,budget-used)}
}
async function completed(id:string,items:Entry[]){
 if(!items.length)return []
 const done=await list(prefixFor(id)+'done')
 return items.filter(x=>!x.key||done.some(d=>d.name===x.id)).map(({id,size,date,proof})=>({id,size,date,proof}))
}
async function getFile(id:string,event:string){
 const snap=await snapshot(),e=snap.map.get(event)?.find(x=>x.id===id)
 if(!e)return fail('Clip fehlt.',404)
 const prefix=prefixFor(event)
 if(!e.key){
  const data=await read(prefix+'clips/'+id)
  return new Response(data,{headers:{...headers,'Content-Type':'application/octet-stream','x-ext':ext(data.type)}})
 }
 if(!(await list(prefix+'done')).some(x=>x.name===id))return fail('Noch nicht vollständig.',409)
 const parts:Blob[]=[]
 for(let i=0;i<Math.ceil(e.size/chunk);i++)parts.push(await read(prefix+'p'+id+'/'+i))
 const data=new Blob(parts)
 if(data.size!==e.size)return fail('Unvollständig.',409)
 return new Response(data,{headers:{...headers,'Content-Type':'application/octet-stream','x-ext':ext(e.type!)}})
}
const b2Stage=attachB2({s,terms,env:(k:string)=>Deno.env.get(k)||'',reply:json,fail})
Deno.serve(async req=>{
 if(req.method==='OPTIONS')return new Response(null,{headers})
 if(req.method!=='POST'||(req.headers.has('origin')&&req.headers.get('origin')!==origin))return fail('Zugriff gesperrt')
 try{
 const u=new URL(req.url),q=u.searchParams,a=q.get('a'),id=q.get('id')||''
 const ticket=req.headers.get('x-ticket')||'', h=await hash(ticket)
 if(['status','upload','part','b2-status','b2-part'].includes(a||'')){
  const event=await eventByGuest(ticket,h)
  if(!event)return fail('Bitte den vollständigen QR-Link öffnen.')
  if(inactive(event))return fail('Die Annahme ist beendet.',410)
  if(a==='b2-status'||a==='b2-part')return await b2Stage.guest(req,q,event,(await snapshot()).raw.map(x=>({id:x.id,size:x.size})))
  if(a!=='status'&&(a!=='part'||q.get('terms')!==terms.version||['rights','license','consent'].some(k=>q.get(k)!=='yes')||!['yes','no'].includes(q.get('personal')||'')))return fail('Nutzungsfreigabe fehlt. Bitte Seite neu laden.',428)
  const snap=await snapshot(),all=snap.map.get(event.id)||[],prefix=prefixFor(event.id)
  if(a==='status'){const b2=event.id==='legacy'?{enabled:false}:await b2Stage.status().catch(()=>({enabled:false}));const left=b2.enabled?Math.max(0,snap.left-(10-b2.left)):snap.left;return json({left,remaining:snap.remaining,limit,b2,version:terms.version,event:{id:event.id,name:event.name,createdAt:event.createdAt,end:event.end}})}
  const personal=q.get('personal')==='yes',len=Number(req.headers.get('content-length')),key=q.get('key')||'',idx=Number(q.get('i')||0),size=Number(q.get('size'))
  if(!Number.isInteger(len)||len<1||len>chunk)return fail('Dateiabschnitt zu groß.',413)
  if(!/^[a-f0-9]{64}$/.test(key)||!Number.isInteger(idx)||idx<0||idx>=Math.ceil(size/chunk)||!Number.isInteger(size)||size<16||size>limit||len!==Math.min(chunk,size-idx*chunk))return fail('Ungültiger Abschnitt.',400)
  const signature=await hash(key)
  let entry=all.find(x=>x.key===signature)
  if(!entry&&(snap.left<=0||size>snap.remaining))return fail('Nicht mehr genug Platz.',409)
  if(!entry&&idx!==0)return fail('Erster Abschnitt fehlt.',409)
  const data=new Uint8Array(await req.arrayBuffer())
  if(data.length!==len)return fail('Übertragung unvollständig.',400)
  const type=idx===0?detect(data):''
  if(idx===0&&!type)return fail('Bitte MP4, MOV oder WebM auswählen.',415)
  if(await stopped(event.id))return fail('Annahme beendet.',410)
  if(!entry){
   const date=new Date().toISOString()
   const candidate={date,type,proof:{terms,acceptedAt:date,clipId:'PF-'+(event.id==='legacy'?'20261226':event.id)+'-'+crypto.randomUUID(),accepted:{rights:true,license:true,consent:true,personal}}}
   const {data:reserved,error}=await s.rpc('pf_transfer_reserve_v2',{p_event:event.id,p_signature:signature,p_size:size,p_candidate:candidate,p_legacy:snap.raw.map(x=>({id:x.id,size:x.size}))})
   if(error)return fail('Platz wird neu geprüft oder Annahme beendet.',409)
   if(!reserved)return fail('Nicht mehr genug Platz.',409)
   entry=reserved as Entry
  }
  if(!entry.proof||entry.proof.terms.version!==terms.version||entry.proof.accepted.personal!==personal)return fail('Freigabe weicht vom begonnenen Upload ab. Bitte ursprüngliche Auswahl prüfen oder Kontakt aufnehmen.',409)
  if(entry.size!==size||(idx===0&&entry.type!==type))return fail('Datei geändert.',400)
  if(await stopped(event.id))return fail('Annahme beendet.',410)
  // Keep old storage reservation layout, so legacy rollback can see the same clip.
  const path=prefix+'reserve/'+entry.id
  if(!await flag(path,JSON.stringify(entry))){
   const saved:Entry=JSON.parse(await (await read(path)).text())
   if(saved.key!==entry.key||saved.size!==entry.size||saved.proof?.clipId!==entry.proof.clipId)return fail('Platz wird neu geprüft.',409)
  }
  const folder=prefix+'p'+entry.id,count=Math.ceil(size/chunk)
  const {error}=await b.upload(folder+'/'+idx,data,{contentType:'application/octet-stream',upsert:false})
  if(error&&!(await list(folder)).some(x=>x.name===String(idx)&&Number(x.metadata.size)===data.length))return fail('Abschnitt nicht gespeichert.',503)
  const last=idx===count-1
  if(last){
   const parts=await list(folder)
   if(parts.length!==count||parts.reduce((n,x)=>n+Number(x.metadata.size),0)!==size)return fail('Abschnitte fehlen.',409)
   if(!await flag(prefix+'done/'+entry.id,'ok')&&!(await list(prefix+'done')).some(x=>x.name===entry!.id))return fail('Bestätigung fehlt.',503)
  }
  return json({ok:true,slot:entry.id,complete:last,version:entry.proof.terms.version,event:event.id})
 }
 if(a==='b2-redeem'||a==='b2-redeem-part')return await b2Stage.redeem(q,ticket)
 if(a==='redeem'){
  if(!/^[a-f0-9]{64}$/.test(ticket))return fail('Link ungültig.')
  const meta=JSON.parse(await (await read('share/'+h)).text()),event=meta.event||'legacy'
  if(!eventIdValid(event)||Date.now()>=meta.end)return fail('Freigabe abgelaufen.',410)
  const result=await getFile(meta.id,event)
  if(!await flag('used/'+h,'used'))return fail('Link bereits verwendet oder gesperrt.',410)
  return result
 }
 // Separate team actions: current authenticated member, never a guest ticket or client-supplied actor.
 if(['b2-team-list','b2-team-adopt','b2-team-revoke','b2-team-part'].includes(a||'')){
  const bearer=req.headers.get('authorization')||'';if(!bearer.startsWith('Bearer '))return fail('Bitte anmelden.')
  const {data,error}=await s.auth.getUser(bearer.slice(7));if(error||!data.user?.id)return fail('Kein Zugriff.')
  const actor=data.user.id;return await b2Stage.team(q,actor,actor===Deno.env.get('PF_TRANSFER_OWNER_ID'))
 }
 // Owner authorization exactly as before; tokens never leave owner actions.
  {
 const bearer=req.headers.get('authorization')||''
 if(!bearer.startsWith('Bearer '))return fail('Bitte anmelden.')
 const {data,error}=await s.auth.getUser(bearer.slice(7))
 if(error||data.user?.id!==Deno.env.get('PF_TRANSFER_OWNER_ID'))return fail('Kein Zugriff.')
 }
 if(['b2-list','b2-share','b2-revoke','b2-get-part'].includes(a||''))return await b2Stage.owner(q,ticket)
 if(a==='create-event'){
  const name=(q.get('name')||'').trim(),days=Number(q.get('days'))
  if(!name||name.length>100||/[\x00-\x1f\x7f]/.test(name)||!Number.isInteger(days)||days<1||days>30)return fail('Name und Gültigkeit (1–30 Tage) prüfen.',400)
  const guest=crypto.randomUUID().replaceAll('-','')+crypto.randomUUID().replaceAll('-',''),eid=crypto.randomUUID().replaceAll('-','')
  const {data,error}=await s.rpc('pf_transfer_event_create_v2',{p_id:eid,p_name:name,p_token:guest,p_hash:await hash(guest),p_days:days})
  if(error||!data)return fail('Veranstaltung konnte nicht erstellt werden (maximal 100).',409)
  return json({event:data})
 }
 if(a==='list-all'){
  const [events,snap]=await Promise.all([allEvents(),snapshot()])
  const clips=(await Promise.all(events.map(async e=>(await completed(e.id,snap.map.get(e.id)||[])).map(x=>({...x,event:e.id,eventName:e.name}))))).flat()
  if(clips.length>10)return fail('Speicherstatus nicht eindeutig.',503)
  const b2=await b2Stage.status().catch(()=>({enabled:false}));return json({events:events.map(e=>({...e,stopped:inactive(e)})),clips,reserved:snap.reserved,remaining:snap.remaining,left:snap.left,b2})
 }
 const eventId=q.get('event')||'legacy'
 if(!eventIdValid(eventId))return fail('Veranstaltung fehlt.',400)
 if(a==='event'){
  const e=await eventById(eventId)
  if(!e||inactive(e))return fail('Annahme beendet.',410)
  if(eventId==='legacy'){
   const guest=Deno.env.get('PF_TRANSFER_LEGACY_GUEST')||''
   if(await hash(guest)!==guestHash)return fail('Gastlink nicht verfügbar.',503)
   return json({guest,event:e})
  }
  const {data,error}=await s.from('pf_transfer_events_v2').select('guest_token,guest_hash').eq('id',eventId).maybeSingle()
  if(error||!data||await hash(data.guest_token)!==data.guest_hash)return fail('Gastlink nicht verfügbar.',503)
  return json({guest:data.guest_token,event:e})
 }
 if(a==='list'){
  const e=await eventById(eventId)
  if(!e)return fail('Veranstaltung fehlt.',404)
  const snap=await snapshot(),all=snap.map.get(eventId)||[],clips=await completed(eventId,all)
  return json({clips,reserved:all.length,remaining:snap.remaining,stopped:inactive(e)})
 }
 if(a==='stop'){
  if(eventId==='legacy')return json({ok:await flag('control/stop','stop')})
  const {data,error}=await s.rpc('pf_transfer_event_stop_v2',{p_id:eventId})
  return error||!data?fail('Veranstaltung fehlt.',404):json({ok:true})
 }
 if(a==='revoke'&&/^[a-f0-9]{64}$/.test(ticket))return json({ok:await flag('used/'+h,'revoked')})
 if(!/^(10|[1-9])$/.test(id))return fail('Clip fehlt.',400)
 if(a==='get')return getFile(id,eventId)
 if(a==='share'){
  const snap=await snapshot()
  if(!(await completed(eventId,snap.map.get(eventId)||[])).some(x=>x.id===id))return fail('Clip fehlt.',404)
  const secret=crypto.randomUUID().replaceAll('-','')+crypto.randomUUID().replaceAll('-','')
  if(await flag('share/'+await hash(secret),JSON.stringify({id,event:eventId,end:Date.now()+3600000})))return json({secret})
 }
 return fail('Aktion nicht verfügbar.',400)
 }catch{return fail('Datei oder Dienst nicht verfügbar.',503)}
})
