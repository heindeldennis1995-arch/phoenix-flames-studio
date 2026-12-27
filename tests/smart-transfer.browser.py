"""Non-destructive integration: actual app and video, fake owner API/storage only."""
from pathlib import Path
import tempfile, subprocess, json, hashlib, re, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
HOOK=r"""
 window.__pfTestAuth=()=>{
  const uid='00000000-0000-4000-8000-000000000001', db=[], blobs=new Map();
  window.__pfTestStats={uploads:0, inserts:0, db, capacity:0};
  const query=(table)=>{
   let filter=[];
   const q={select:()=>q,order:()=>q,eq:(key,value)=>{filter.push([key,value]);return q;},
    range:async(a,b)=>{const all=(table==='pf_videos'?db:[]).filter(r=>filter.every(([k,v])=>r[k]===v));return {data:all.slice(a,b+1),count:all.length,error:null};},
    insert:async(row)=>{if(table==='pf70_posters')return {data:null,error:null};window.__pfTestStats.inserts++;
     if(window.__pfTestStats.race){window.__pfTestStats.race=false;const winner={...row,id:'00000000-0000-4000-8000-000000000099',path:'winner.webm',created_at:new Date().toISOString()};blobs.set(winner.path,blobs.get(row.path));db.push(winner);return {data:null,error:{code:'23505',message:'duplicate key'}};}
     db.push({...row,created_at:new Date().toISOString()});return {data:row,error:null};},
    single:async()=>({data:null,error:null})};
   return q;
  };
  window.__pfTestClearSession=()=>{epoch++;user=null;member=null;};
  user={id:uid};member={name:'Test'};
  client={supabaseUrl:'https://qgonbhgryxfdzwiuwolj.supabase.co',
   auth:{getSession:async()=>({data:{session:{user:{id:uid},access_token:'TEST-OWNER-ONLY'}}}),getUser:async()=>({data:{user:{id:uid}}})},
   rpc:async(name,params)=>{if(name==='pf_media_capacity'){window.__pfTestStats.capacity++;return {data:params?{expires_at:new Date(Date.now()+60000).toISOString()}:{used_bytes:db.reduce((a,r)=>a+r.size,0),reserved_bytes:0,limit_bytes:950000000},error:null}}return {data:null,error:null}},
   from:query,
   storage:{from:()=>({upload:async(path,file)=>{window.__pfTestStats.uploads++;if(window.pfSmartDashboard18){window.__pf18UploadSeen=document.getElementById('pf18Ops').textContent.includes('Übertragung');}blobs.set(path,file);return {data:{path},error:null}},
    download:async(path)=>({data:blobs.get(path),error:null}),remove:async(paths)=>{paths.forEach(p=>blobs.delete(p));return {data:[],error:null}}})}
  };
 };
 window.__pfTestProject=()=>({media:media.map(x=>({name:x.name,hash:x.cacheHash,id:x.id,url:!!x.url})),segments:segments.map(x=>x.assetId)});
"""
def run():
  with tempfile.TemporaryDirectory() as tmp:
    video=Path(tmp)/'test.webm'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','color=c=orange:s=160x240:r=24','-t','1','-c:v','libvpx-vp9','-b:v','100k','-an','-y',str(video)],check=True)
    data=video.read_bytes()
    second=Path(tmp)/'second.webm'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','color=c=blue:s=160x240:r=24','-t','1','-c:v','libvpx-vp9','-b:v','100k','-an','-y',str(second)],check=True)
    data2=second.read_bytes()
    date='2026-12-27T15:00:00.000Z'
    eventid='a'*32
    event2='b'*32
    events=[{'id':'legacy','name':'Feuerabend · 26.12.2026','createdAt':'2026-12-26T00:00:00Z','end':'2027-01-03T11:10:00Z','disabled':False,'stopped':False},{'id':eventid,'name':'Event Automatik','createdAt':date,'end':'2030-01-04T15:00:00Z','disabled':False,'stopped':False},{'id':event2,'name':'Vergangenes Event','createdAt':date,'end':'2026-12-26T15:00:00Z','disabled':False,'stopped':True}]
    proof={'terms':{'version':'PF-2026-12-26-R1'},'acceptedAt':date,'clipId':'TEST-A','accepted':{'rights':True,'license':True,'consent':True,'personal':False}}
    clips=[{'id':'1','date':date,'size':len(data),'proof':proof},{'id':'2','date':date,'size':len(data),'proof':{**proof,'clipId':'TEST-B'}},{'id':'3','date':date,'size':len(data)},{'id':'1','event':eventid,'eventName':'Event Automatik','date':date,'size':len(data2),'proof':{**proof,'clipId':'TEST-D'}}]
    index=(ROOT/'index.html').read_text()
    anchor=" document.addEventListener('pf-transfer-ready',ev=>{"
    assert index.count(anchor)==1
    index=index.replace(anchor,HOOK+anchor)
    mode={'deny':False,'bad_size':False,'gets':0}
    with sync_playwright() as pw:
      browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH","/usr/bin/chromium"),headless=True,args=['--no-sandbox'])
      context=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
      page=context.new_page()
      errors=[]
      page.on('pageerror',lambda e: errors.append(str(e)))
      dialog_mode={'cancel':False}
      page.on('dialog',lambda d:d.accept('Testevent') if d.type=='prompt' else d.dismiss() if dialog_mode['cancel'] else d.accept())
      def route(r):
        req=r.request;url=req.url
        if url.startswith(SITE):
          name=url[len(SITE):].split('?')[0].split('#')[0]
          if name in ('','index.html'): return r.fulfill(status=200,content_type='text/html',body=index)
          if name=='abend.html':return r.fulfill(status=200,content_type='text/html',body=(ROOT/'abend.html').read_text())
          if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
        if '/functions/v1/pf-transfer-dec26?' in url:
          from urllib.parse import urlparse,parse_qs
          params=parse_qs(urlparse(url).query);a=params.get('a',[''])[0]
          auth=req.headers.get('authorization')=='Bearer TEST-OWNER-ONLY'
          headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-expose-headers':'x-ext','cache-control':'no-store'}
          if req.method=='OPTIONS':return r.fulfill(status=204,headers=headers)
          if a=='status' and req.headers.get('x-ticket')=='f'*64:return r.fulfill(status=200,headers=headers,json={'event':events[1],'left':6,'remaining':149999999,'version':'PF-2026-12-26-R1'})
          if not auth or mode['deny']:return r.fulfill(status=403,headers=headers,json={'error':'Nicht berechtigt'})
          if a=='list-all':return r.fulfill(status=200,headers=headers,json={'events':events,'clips':clips,'reserved':4,'remaining':150000000-len(data)*3-len(data2),'left':6})
          if a=='create-event':
            event={'id':'c'*32,'name':params['name'][0],'createdAt':date,'end':'2030-01-03T15:00:00Z','disabled':False,'stopped':False}
            assert params['days']==['7'];events.append(event)
            return r.fulfill(status=200,headers=headers,json={'event':event})
          if a=='event':
            e=next(x for x in events if x['id']==params['event'][0])
            return r.fulfill(status=200,headers=headers,json={'event':e,'guest':'f'*64})
          if a=='stop':
            e=next(x for x in events if x['id']==params['event'][0]);e['disabled']=e['stopped']=True
            return r.fulfill(status=200,headers=headers,json={'ok':True})
          if a=='get':
            mode['gets']+=1
            payload=data2 if params.get('event')==[eventid] else data
            return r.fulfill(status=200,headers={**headers,'x-ext':'webm'},content_type='application/octet-stream',body=payload[:-1] if mode['bad_size'] else payload)
        return r.abort()
      context.route('**/*',route)
      page.goto(SITE,wait_until='domcontentloaded')
      page.wait_for_function("typeof window.pfUnified?.transferEvents==='function'")
      # Real signed-out path: no data or owner bridge.
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame')
      f.locator('#login').wait_for(state='visible')
      assert f.locator('#box').is_hidden()
      page.evaluate("document.getElementById('pfTransferWindow').close()")
      assert 'anmelden' in page.locator('#pf18Notice').text_content()
      assert page.locator('#pf18Ops').is_hidden()
      print('PASS signed-out inbox hidden')
      # Test-only identity, not a production login. Create a real local event using existing manager.
      page.evaluate("window.__pfTestAuth();document.getElementById('uNewEvent').click()")
      page.wait_for_function("window.pfUnified.transferEvents().some(e=>e.name==='Testevent')")
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame')
      f.locator('#box').wait_for(state='visible')
      cards=f.locator('.inboxClip')
      assert cards.count()==4
      page.wait_for_function("document.getElementById('pf18Latest').textContent.includes('Clip 01')")
      assert 'Reel Transfer' in page.locator('#pf18Latest').text_content()
      assert 'Keine ungelesenen' in page.locator('#pf18Notice').text_content()
      f.locator('#eventSettings summary').click()
      assert f.locator('#eventDays').input_value()=='7'
      f.locator('#eventName').fill('Neuer Feuerabend')
      f.locator('#createQR').click()
      f.locator('#eventQR img').wait_for(state='visible',timeout=20000)
      assert f.locator('#eventSelect').input_value()=='c'*32
      assert page.evaluate("window.pfUnified.transferEvents().some(e=>e.name==='Neuer Feuerabend')")
      with page.expect_download() as downloaded:
        f.locator('#saveCard').click()
      assert downloaded.value.suggested_filename.endswith('-QR.png')
      assert downloaded.value.path().stat().st_size>10000
      f.locator('#stop').click()
      f.locator('#eventTime').get_by_text('Deaktiviert',exact=False).wait_for()
      assert f.locator('#showCard').is_disabled()
      assert not events[1]['disabled']
      f.locator('#eventFilter').select_option(eventid)
      assert cards.count()==1
      assert cards.nth(0).locator('select').input_value()=='__transfer_auto__'
      f.locator('#eventFilter').select_option('all')
      assert cards.count()==4
      print('PASS create 7-day event, actual QR PNG download, disable only selected event, active/expired management and event filtering')
      card=cards.nth(0)
      card.get_by_role('button',name='Vorschau ▶').click()
      card.locator('video').wait_for(state='visible')
      card.locator('video').evaluate("(v)=>new Promise((res,rej)=>{if(v.readyState>=1)res();else {v.addEventListener('loadedmetadata',res,{once:true});v.addEventListener('error',()=>rej(Error('video decode')),{once:true});}})")
      assert card.locator('video').evaluate("v=>v.duration")>0
      assert card.locator('video').get_attribute('src').startswith('blob:')
      if os.environ.get('PF_SCREENSHOT'):
        card.locator('h2').scroll_into_view_if_needed();page.screenshot(path=os.environ['PF_SCREENSHOT'])
      cards.nth(1).get_by_role('button',name='Vorschau ▶').click()
      assert card.locator('video').is_hidden()
      assert card.locator('video').get_attribute('src') is None
      print('PASS actual protected video decode, single preview and revoked previous URL')
      mode['bad_size']=True
      card.get_by_role('button',name='Vorschau ▶').click()
      card.get_by_text('Videodatei unvollständig oder ungültig.').wait_for()
      assert card.locator('video').is_hidden()
      mode['bad_size']=False
      print('PASS truncated preview fails closed')
      card.locator('select').select_option(label='Testevent')
      card.get_by_role('button',name='Ins Schnittstudio übernehmen').click()
      page.locator('#pfTransferWindow').wait_for(state='hidden',timeout=90000)
      project=page.evaluate("window.__pfTestProject()")
      assert len(project['media'])==1 and len(project['segments'])==1,project
      assert project['media'][0]['hash']==hashlib.sha256(data).hexdigest()
      assert page.evaluate("window.__pfTestStats.uploads")==0
      event_id=page.evaluate("window.pfUnified.transferEvents()[0].id")
      assert page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1')).mediaEvents")['hash:'+project['media'][0]['hash']]==event_id
      print('PASS real editor import and timeline, persisted event mapping; no cloud writes')
      # Real local WebM export (silent generated clip; no network or cloud upload).
      page.evaluate("""()=>{
        window.pfFoundation.go('export');
        const format=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>o.value==='precise_mp4'));
        format.value='precise';format.dispatchEvent(new Event('change',{bubbles:true}));
        for(const [id,value] of [['resolution','720'],['fps','24'],['quality','5000000']]){
          const input=document.getElementById(id);input.value=value;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));}
        const sound=document.getElementById('sound');sound.checked=false;sound.dispatchEvent(new Event('input',{bubbles:true}));
        window.__pf18ExportSeen=false;
        new MutationObserver(()=>{if(document.getElementById('pf18Ops').textContent.includes('Export'))window.__pf18ExportSeen=true;}).observe(document.getElementById('pf18Ops'),{childList:true,subtree:true});
        document.getElementById('export').click();
      }""")
      try:
        page.wait_for_function("!document.getElementById('result').hidden && document.getElementById('download').href.startsWith('blob:')",timeout=90000)
      except Exception:
        print('EXPORT STATUS:',page.locator('#status').text_content())
        raise
      exported=page.evaluate("async()=>{const r=await fetch(document.getElementById('download').href);const b=await r.blob();return {size:b.size,type:b.type,head:[...new Uint8Array(await b.slice(0,4).arrayBuffer())]}}")
      assert exported['size']>100 and exported['head']==[26,69,223,163],exported
      assert page.evaluate("window.__pf18ExportSeen")
      page.wait_for_function("document.getElementById('pf18Ops').hidden")
      print('PASS real local WebM export produced valid container and unchanged engine; live export shown and cleared')
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame');cards=f.locator('.inboxClip')
      card=cards.nth(0);card.get_by_text('✓ Im aktiven Schnitt',exact=False).wait_for()
      assert card.locator('select').input_value()
      # Two distinct transfer slots with identical content: reuse existing asset and clip.
      cards.nth(1).get_by_role('button',name='Ins Schnittstudio übernehmen').click()
      page.locator('#pfTransferWindow').wait_for(state='hidden',timeout=90000)
      assert len(page.evaluate("window.__pfTestProject().segments"))==1
      print('PASS duplicate source and timeline clip prevented')
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame');cards=f.locator('.inboxClip')
      card=cards.nth(0)
      assert cards.nth(2).get_by_role('button',name='In Team Cloud übernehmen').is_disabled()
      dialog_mode['cancel']=True
      card.get_by_role('button',name='In Team Cloud übernehmen').click()
      assert page.evaluate("window.__pfTestStats.uploads")==0
      dialog_mode['cancel']=False
      card.get_by_role('button',name='In Team Cloud übernehmen').click()
      card.get_by_role('button',name='✓ In Team Cloud übernommen').wait_for(timeout=90000)
      assert page.evaluate("window.__pfTestStats.uploads")==1 and page.evaluate("window.__pfTestStats.inserts")==1
      assert page.evaluate("window.__pfTestStats.capacity")>=2
      assert page.evaluate("window.__pf18UploadSeen")
      page.wait_for_function("document.getElementById('pf18Ops').hidden")
      print('PASS authenticated cloud upload actual phase display and cleanup')
      page.evaluate("""()=>{document.getElementById('pfTransferWindow').close();window.pfFoundation.go('dashboard');
        document.querySelector('#uHomeEvents button').click();window.pfFoundation.go('dashboard');
        window.pfDashboardCloudStats={count:1,used:800000000,reserved:100000000,limit:950000000};
        window.pfDashboardCacheStats={count:2,bytes:850,limit:1000};
        window.dispatchEvent(new Event('pfDashboardStorage'));
        }""")
      page.wait_for_function("document.getElementById('pf18ActiveEvent').textContent.includes('Testevent')")
      assert 'Team Cloud · Kritisch' in page.locator('#pf18Notice').text_content()
      assert 'Schnittspeicher · Speicherwarnung' in page.locator('#pf18Notice').text_content()
      assert 'Team Cloud' in page.locator('#pf18Latest').text_content()
      page.evaluate("""()=>{window.pfDashboardCloudStats={count:1,used:1,reserved:0,limit:950000000};
        window.pfDashboardCacheStats={count:0,bytes:0,limit:1000};window.dispatchEvent(new Event('pfDashboardStorage'))}""")
      assert 'Kritisch' not in page.locator('#pf18Notice').text_content()
      assert page.locator('#pf18Latest').evaluate("e=>e.open")
      page.locator('#pf18Latest summary').click()
      page.evaluate("window.pfSmartDashboard18.refresh()")
      assert not page.locator('#pf18Latest').evaluate("e=>e.open")
      print('PASS active event, recent cloud upload, warning thresholds/reservations, collapse persistence and cleared warnings')
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame');cards=f.locator('.inboxClip')
      cards.nth(0).wait_for()

      cloud_id=page.evaluate("window.__pfTestStats.db[0].id")
      assert page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1')).mediaEvents")['cloud:'+cloud_id]==event_id
      print('PASS optional cloud adoption via existing quota/reservation and upload engine; legacy proof blocked')
      # Same content second slot now recognized as same cloud original.
      page.locator('#pfTransferWindow').evaluate("d=>d.close()")
      page.evaluate("document.getElementById('pfDashboardMail').click()")
      f=page.frame_locator('#pfTransferFrame');cards=f.locator('.inboxClip')
      assert cards.nth(1).get_by_role('button',name='✓ In Team Cloud übernommen').is_disabled()
      assert page.evaluate("window.__pfTestStats.uploads")==1
      print('PASS cloud duplicate recognized after reopen')
      page.evaluate("window.__pfTestStats.race=true")
      cards.nth(3).get_by_role('button',name='In Team Cloud übernehmen').click()
      cards.nth(3).get_by_role('button',name='✓ In Team Cloud übernommen').wait_for(timeout=90000)
      assert page.evaluate("window.__pfTestStats.db.length")==2
      assert page.evaluate("window.__pfTestStats.db.some(r=>r.path==='winner.webm')")
      assert page.evaluate("window.pfUnified.transferEvents().some(e=>e.name==='Event Automatik')")
      auto_id=page.evaluate("window.pfUnified.transferEvents().find(e=>e.name==='Event Automatik').id")
      assert page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1')).mediaEvents")['cloud:00000000-0000-4000-8000-000000000099']==auto_id
      print('PASS simultaneous cloud race: verify existing winner, no duplicate database row')
      # Expired/changed studio session invalidates preview and hides inbox.
      cards.nth(0).get_by_role('button',name='Vorschau ▶').click()
      cards.nth(0).locator('video').wait_for(state='visible')
      page.evaluate("window.__pfTestClearSession()")
      f.locator('#box').wait_for(state='hidden',timeout=5000)
      assert cards.nth(0).locator('video').get_attribute('src') is None
      print('PASS session invalidation removes preview and hides inbox')
      guest=context.new_page();guest.goto(SITE+'abend.html?v=16#g='+'f'*64,wait_until='domcontentloaded')
      guest.locator('#info').get_by_text('Event Automatik',exact=True).wait_for()
      assert '2030' in guest.locator('#guestDeadline').inner_text()
      assert guest.locator('#send').is_enabled()
      assert guest.locator('#admin').is_hidden()
      print('PASS guest screen receives authoritative event name and expiry')
      assert not errors,errors
      print('PASS no page errors')
      browser.close()
if __name__=='__main__':run()
