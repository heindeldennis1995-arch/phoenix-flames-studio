"""Actual Chromium editing workflow; generated silent test footage, no external requests."""
from pathlib import Path
import tempfile, subprocess, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp:
    files=[]
    for i,src in enumerate(['testsrc2=size=240x160:rate=24','color=c=orange:s=240x160:r=24']):
      file=Path(tmp)/f'test-{i}.webm'
      subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i',src,'-t','2','-c:v','libvpx-vp9','-an','-y',str(file)],check=True)
      files.append(str(file))
    with sync_playwright() as pw:
      browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
      context=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
      page=context.new_page();errors=[];external=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.on('dialog',lambda a:a.accept())
      def route(r):
        if r.request.url.startswith(SITE):
          name=r.request.url[len(SITE):].split('?')[0]
          if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
          if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
        external.append(r.request.url)
        return r.abort()
      context.route('**/*',route);page.goto(SITE,wait_until='domcontentloaded')
      page.wait_for_function("!!document.getElementById('pf19Workflow')")
      page.evaluate("window.pfFoundation.go('edit')")
      assert page.locator('#pf19Workflow').is_hidden()
      assert page.locator('#pf19WorkflowToggle').is_visible()
      assert page.locator('#pf19Workflow').evaluate('e=>e.getBoundingClientRect().height===0')
      assert page.locator('#pf19WorkflowToggle').evaluate("e=>e.closest('.pf181bar')!==null")
      page.locator('#file').set_input_files(files)
      page.wait_for_function("media.length===2&&!busy&&!sourceImport",timeout=30000)
      page.evaluate("()=>{if(!segments.length)addAsset(media[0].id);if(segments.length===1)addAsset(media[1].id)}")
      page.wait_for_function("segments.length===2&&document.getElementById('pf19ClipSelect').options.length===3")
      page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
      page.locator('#pf19WorkflowToggle').click()
      assert page.locator('#pf19Workflow').is_visible()
      ids=page.evaluate("segments.map(c=>c.id)")
      page.locator('#pf19ClipSelect').select_option(ids[1]);page.wait_for_function("selectedClip===1&&pf2241Target==='main-clip:'+segments[1].id")
      assert 'Länge' in page.locator('#pf19ClipInfo').text_content()
      assert page.locator('#pf19ClipSelect').evaluate("e=>e.getBoundingClientRect().width <= innerWidth")
      assert page.locator('.timelineDock .pf181bar button:visible').first.evaluate('e=>e.getBoundingClientRect().height>=44')
      print('PASS mobile clip navigator, actual timeline focus and clip duration')
      # Local recovery writes to actual browser storage, then named project and checkpoint
      page.wait_for_function("window.pfUnified.editingStatus().recovered",timeout=20000)
      page.locator('#pf19Workflow').get_by_role('button',name='Jetzt sichern').click()
      page.wait_for_function("window.pfUnified.editingStatus().saved")
      original=page.evaluate("window.pfUnified.editingStatus().bound")
      page.locator('#pf19Versions summary').click()
      page.locator('#pf19VersionName').fill('Rohschnitt')
      page.locator('#pf19VersionSave').click()
      page.wait_for_function("window.pfUnified.editingStatus().versions.some(v=>v.label==='Rohschnitt')")
      before=page.evaluate("window.pfUnified.current()")
      # Actual template and preserved clip/audio data
      page.locator('#pf19Templates summary').click()
      page.locator('#pf19Preset').select_option('story');page.locator('#pf19PresetApply').click()
      page.wait_for_function("document.getElementById('resolution').value==='720'&&document.getElementById('quality').value==='5000000'")
      after=page.evaluate("window.pfUnified.current()")
      assert before['clips']==after['clips'] and before['media']==after['media']
      assert after['settings']['values']['aspect']=='9:16'
      page.wait_for_function("window.pfUnified.editingStatus().saved",timeout=15000)
      stored=page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1'))")
      p=next(p for p in stored['projects'] if p['id']==original)
      assert len(p['versions'])==1 and p['versions'][0]['label']=='Rohschnitt'
      assert p['snapshot']['settings']['values']['resolution']=='720'
      print('PASS real recovery, named checkpoint and automatic persisted project update; template retains media and clips')
      # Open checkpoint as independent copy using real operation and actual stored data
      page.wait_for_function("document.querySelector('#pf19VersionList button')&&!document.querySelector('#pf19VersionList button').disabled")
      page.locator('#pf19VersionList button').click()
      page.wait_for_function("window.pfUnified.editingStatus().bound!=="+repr(original)+"&&!busy",timeout=30000)
      copy=page.evaluate("window.pfUnified.editingStatus().bound")
      assert copy and copy!=original
      assert page.evaluate("document.getElementById('resolution').value")==before['settings']['values']['resolution']
      assert page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1')).projects.find(p=>p.id==="+repr(original)+").versions.length")==1
      page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
      assert page.locator('#pf19Workflow').is_hidden()
      page.locator('#pf19WorkflowToggle').click()
      print('PASS checkpoint opened as independent copy; original snapshot and checkpoint retained')
      # Tracking uses existing local heuristic, actual videos and no model request.
      page.locator('#pf19Tracking summary').click()
      page.locator('#pf19TrackOpen').click()
      assert page.locator('#pf19Workflow').is_hidden()
      page.wait_for_function("!document.querySelector('.pf191-panel').hidden")
      assert not page.locator('.pf191-panel input[type=checkbox]').is_checked()
      network_mark=len(external)
      page.evaluate("window.pf194Tracking.analyze()")
      page.wait_for_function("!window.pf194Tracking.status().working&&!busy",timeout=60000)
      tracks=page.evaluate("segments.map(c=>c.focus)")
      assert all(f and f.get('fireTrack') and len(f.get('points',[]))>=3 for f in tracks),tracks
      assert not any('model' in u.lower() or 'tensorflow' in u.lower() for u in external[network_mark:]),external[network_mark:]
      print('PASS actual local tracking analysis on generated moving patterns; no model download')
      page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
      # Verify conflict protection: external write must not be overwritten by autosave.
      page.evaluate("""()=>{const key='pf-unified-projects-v1',db=JSON.parse(localStorage.getItem(key));db.testExternal=true;localStorage.setItem(key,JSON.stringify(db));document.getElementById('projectName').value=' Konflikt-Test';document.getElementById('projectName').dispatchEvent(new Event('input',{bubbles:true}));}""")
      page.wait_for_function("window.pfUnified.editingStatus().conflict")
      page.wait_for_function("document.getElementById('pf19SaveState').dataset.state==='error'")
      page.wait_for_timeout(3500)
      assert page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1')).testExternal===true")
      assert page.locator('#pf19WorkflowToggle').get_attribute('data-state')=='error'
      page.locator('#pf19WorkflowToggle').click()
      assert page.locator('#pf19Workflow').get_by_role('button',name='Jetzt sichern').is_disabled()
      page.locator('#pf19WorkflowClose').click()
      assert page.locator('#pf19Workflow').is_hidden()
      assert not errors,errors
      print('PASS cross-tab conflict blocks autosave and manual workflow; no page errors')
      page.reload(wait_until='domcontentloaded')
      page.wait_for_function("!!window.pfUnified?.editingStatus")
      saved=page.evaluate("JSON.parse(localStorage.getItem('pf-unified-projects-v1'))")
      assert any(p['id']==original and p['versions'][0]['label']=='Rohschnitt' for p in saved['projects'])
      assert any(p['id']==copy for p in saved['projects'])
      assert saved['testExternal'] is True
      assert not errors,errors
      print('PASS actual reload preserves source project, named checkpoint and independent copy')
      desktop=browser.new_context(viewport={'width':1366,'height':768})
      desktop.route('**/*',route);desk=desktop.new_page();desk.on('pageerror',lambda e: errors.append(str(e)))
      desk.goto(SITE,wait_until='domcontentloaded')
      desk.wait_for_function("!!document.getElementById('pf19WorkflowToggle')")
      desk.evaluate("window.pfFoundation.go('edit')")
      assert desk.locator('#pf19Workflow').is_hidden()
      desk.locator('#pf19WorkflowToggle').scroll_into_view_if_needed()
      before=desk.locator('.pf181scroll').bounding_box()
      assert before is not None
      desk.locator('#pf19WorkflowToggle').click()
      assert desk.locator('#pf19Workflow').is_visible()
      assert desk.locator('.pf181scroll').bounding_box()==before,(before,desk.locator('.pf181scroll').bounding_box())
      desk.locator('#pf19WorkflowClose').click()
      assert desk.locator('#pf19Workflow').is_hidden()
      assert desk.locator('.pf181scroll').bounding_box()==before,(before,desk.locator('.pf181scroll').bounding_box())
      assert not errors,errors
      print('PASS desktop 1366x768: closed menu occupies zero space; open dialog does not move timeline')
      browser.close()
if __name__=='__main__':run()
