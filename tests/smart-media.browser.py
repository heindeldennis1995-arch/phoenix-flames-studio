"""Actual browser and IndexedDB, test-only authenticated cloud listing; no live data."""
from pathlib import Path
import tempfile, subprocess, base64, hashlib, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp:
    files=[]
    for color in ['orange','blue','red']:
      f=Path(tmp)/(color+'.webm')
      subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','color=c='+color+':s=160x240:r=24','-t','1','-c:v','libvpx-vp9','-an','-y',str(f)],check=True)
      b=f.read_bytes();files.append({'hash':hashlib.sha256(b).hexdigest(),'data':base64.b64encode(b).decode(),'size':len(b),'name':f.name})
    with sync_playwright() as pw:
      browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
      context=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
      page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.on('dialog',lambda a:a.accept('Smart Media Test') if a.type=='prompt' else a.accept())
      def route(r):
        if r.request.url.startswith(SITE):
          name=r.request.url[len(SITE):].split('?')[0]
          if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
          if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
        return r.abort()
      context.route('**/*',route);page.goto(SITE,wait_until='domcontentloaded')
      page.wait_for_function("!!window.pfSmartMedia17")
      page.evaluate("window.pfFoundation.go('cloud');document.getElementById('uNewEvent').click()")
      page.wait_for_function("window.pfUnified.transferEvents().some(e=>e.name==='Smart Media Test')")
      ids=['00000000-0000-4000-8000-00000000000'+str(i) for i in [1,2,3,4]]
      account='00000000-0000-4000-8000-000000000099'
      page.evaluate("""({ids,account,files})=>{
        const area=document.getElementById('pcArea');area.hidden=false;
        window.pf251Account=account;const now=new Date().toISOString();
        window.pf17CloudRows=ids.map((id,i)=>({id,name:'Clip '+i,originalName:'Clip '+i,size:i<2?5000000:i===2?26000000:5000000,created_at:i===3?'2020-01-01T00:00:00Z':now,media_kind:'source'}));
        const picker=document.getElementById('pcVideos');picker.replaceChildren(...window.pf17CloudRows.map(r=>new Option(r.name,r.id)));
        localStorage.setItem('test-project-backup',JSON.stringify({media:[{pf71id:ids[0],name:ids[0]+'_clip.webm',size:5000000},{id:'protected',name:'orange.webm',cacheHash:files[0].hash,size:files[0].size}]}));
        localStorage.setItem('pf-smart-media17-fingerprints:'+account,JSON.stringify(Object.fromEntries(ids.slice(0,2).map(id=>[id,{size:5000000,hash:'a'.repeat(64)}]))));
        window.pfSmartMediaRender();
      }""",{'ids':ids,'account':account,'files':files})
      page.evaluate("()=>{const p=document.getElementById('uCompactEvent');p.value='';p.dispatchEvent(new Event('change',{bubbles:true}));window.pfSmartMediaRender()}")
      cloud=page.locator('#pfSmartCloud17');cloud.locator('summary').click()
      cards=page.locator('.pf17cloudgrid .pf17cloudcard')
      assert cards.count()==4,(cards.count(),page.locator('.pf17cloudgrid').inner_text(),page.evaluate("({account:window.pf251Account,area:document.getElementById('pcArea').hidden,opts:[...document.getElementById('pcVideos').options].map(x=>x.value),active:window.pfUnifiedCloudFilter.active})"))
      assert 'Lokal referenziert' in cards.nth(0).inner_text()
      assert page.locator('.smCardInfo17').filter(has_text='Bytegleich').count()==2
      cloud.get_by_label('Datum',exact=True).select_option('7');assert cards.count()==3
      cloud.get_by_label('Dateigröße',exact=True).select_option('large');assert cards.count()==1
      cloud.get_by_role('button',name='Filter zurücksetzen').click();assert cards.count()==4
      cloud.get_by_label('Verwendung',exact=True).select_option('unused');assert cards.count()==3
      cloud.get_by_label('Verwendung',exact=True).select_option('duplicates');assert cards.count()==3
      cloud.get_by_role('button',name='Filter zurücksetzen').click()
      cloud.get_by_role('button',name='Mehrfachauswahl').click()
      cloud.get_by_role('button',name='Sichtbare auswählen').click()
      assert cards.locator('input[type=checkbox]:checked').count()==4
      event=page.evaluate("window.pfUnified.transferEvents().find(e=>e.name==='Smart Media Test').id")
      cloud.locator('select').last.select_option(event)
      cloud.get_by_role('button',name='Event zuordnen').click()
      assert page.evaluate("ids=>ids.every(id=>window.pfUnified.smartMediaEvents({id}).some(e=>e.name==='Smart Media Test'))",ids)
      assert page.evaluate("ids=>ids.every(id=>JSON.parse(localStorage.getItem('pf-unified-projects-v1')).mediaEvents['cloud:'+id])",ids)
      page.evaluate("e=>{const p=document.getElementById('uCompactEvent');p.value=e;p.dispatchEvent(new Event('change',{bubbles:true}));window.pfSmartMediaRender()}",event)
      assert cards.count()==4
      assert cloud.locator('.smFields').evaluate("e=>e.scrollWidth<=e.clientWidth+1")
      if os.environ.get('PF_SCREENSHOT'):cloud.screenshot(path=os.environ['PF_SCREENSHOT']+'/cloud.png')

      print('PASS cloud date/size filters, protected/unused and confirmed/candidate duplicate badges, bulk event assignment')
      # Actual existing cache database. Protected hash, unreferenced hash, aliased hash and legacy duplicate.
      page.evaluate("""async files=>{
       const blob=f=>new File([Uint8Array.from(atob(f.data),c=>c.charCodeAt(0))],f.name,{type:'video/webm'});
       const db=await new Promise((ok,no)=>{const r=indexedDB.open('phoenix-flames-originals-v1',1);r.onsuccess=()=>ok(r.result);r.onerror=no;r.onupgradeneeded=()=>r.result.createObjectStore('originals',{keyPath:'key'});});
       await new Promise((ok,no)=>{const tx=db.transaction('originals','readwrite');const st=tx.objectStore('originals');const t=Date.now();
        for(const f of files)st.put({key:'sha256:'+f.hash,blob:blob(f),digest:f.hash,createdAt:t});
        st.put({key:'["legacy-alias"]',target:'sha256:'+files[2].hash,createdAt:t});
        st.put({key:'["legacy-duplicate"]',blob:blob(files[0]),createdAt:t});tx.oncomplete=ok;tx.onerror=no;});db.close();
      }""",files)
      page.evaluate("document.getElementById('pf212Cache').querySelector('details').open=true;document.getElementById('pfSmartLocal17').open=true")
      local=page.locator('#pfSmartLocal17')
      local.get_by_text('4 Dateien',exact=False).wait_for(timeout=15000)
      cachecards=local.locator('.smCacheCard')
      assert cachecards.count()==4
      assert cachecards.filter(has_text='Nicht lokal referenziert').count()==1
      # Automatic local thumbnail uses actual decoded frame without any network.
      cachecards.first.scroll_into_view_if_needed()
      local.locator('img[alt="Lokales Videovorschaubild"]').first.wait_for(timeout=15000)
      local.get_by_role('button',name='Duplikate bytegenau prüfen').click()
      local.get_by_text('2 bytegleiche Dateien',exact=False).wait_for(timeout=15000)
      assert local.locator('.smCacheCard').filter(has_text='Bytegleich').count()==2
      assert local.locator('.smCacheList').evaluate("e=>e.scrollWidth<=e.clientWidth+1")
      if os.environ.get('PF_SCREENSHOT'):local.screenshot(path=os.environ['PF_SCREENSHOT']+'/cache.png')

      print('PASS real local thumbnail, byte-exact legacy duplicate detection, protected aliases and checkpoint references')
      local.get_by_role('button',name='Sichere Auswahl markieren').click()
      local.get_by_text('Andere Studio-Tabs geschlossen.',exact=False).locator('..').locator('input').check()
      # Simulate a project reference added after preview: actual atomic deletion must reject.
      page.evaluate("f=>localStorage.setItem('late-checkpoint-test',JSON.stringify({media:[{cacheHash:f.hash,name:f.name,size:f.size}]}))",files[1])
      local.get_by_role('button',name='Cache-Kopien löschen',exact=False).click()
      local.get_by_text('Bereinigung gestoppt:',exact=False).wait_for()
      assert page.evaluate("async()=> (await window.pfSmartCache17.inventory()).filter(r=>r.size>0).length")==4
      page.evaluate("localStorage.removeItem('late-checkpoint-test')")
      local.get_by_role('button',name='Medienbestand prüfen').click()
      local.get_by_text('4 Dateien',exact=False).wait_for()
      local.get_by_role('button',name='Sichere Auswahl markieren').click()
      local.get_by_text('Andere Studio-Tabs geschlossen.',exact=False).locator('..').locator('input').check()
      local.get_by_role('button',name='Cache-Kopien löschen',exact=False).click()
      local.get_by_text('1 Cache-Kopie(n) entfernt',exact=False).wait_for()
      remaining=page.evaluate("async()=> (await window.pfSmartCache17.inventory()).map(r=>r.key)")
      assert 'sha256:'+files[1]['hash'] not in remaining
      assert all(x in remaining for x in ['sha256:'+files[0]['hash'],'sha256:'+files[2]['hash'],'["legacy-alias"]','["legacy-duplicate"]'])
      print('PASS real IndexedDB safe cleanup, late reference rejected, 1 orphan removed, all protected records retained')
      # Fresh upload metadata uses actual file fingerprint & decoded poster, no live request.
      page.evaluate("""({f,account,id})=>{const file=new File([Uint8Array.from(atob(f.data),c=>c.charCodeAt(0))],f.name,{type:'video/webm'});window.__smartPoster=null;
        window.pfSmartMedia17.recordUpload({id,file,account,guard:()=>{},poster:async image=>{window.__smartPoster=image}})}""",{'f':files[0],'account':account,'id':ids[3]})
      page.wait_for_function("typeof window.__smartPoster==='string' && window.__smartPoster.startsWith('data:image/jpeg;base64,')",timeout=20000)
      assert page.evaluate("({a,id,h})=>JSON.parse(localStorage.getItem('pf-smart-media17-fingerprints:'+a))[id].hash===h",{'a':account,'id':ids[3],'h':files[0]['hash']})
      print('PASS automatic upload poster and verified account-scoped fingerprint')
      page.evaluate("window.pf251Account=null;document.getElementById('pcArea').hidden=true;window.pfSmartMediaRender()")
      assert cloud.is_hidden()
      assert not errors,errors
      print('PASS signed-out cloud hidden and no page errors')
      browser.close()
if __name__=='__main__':run()
