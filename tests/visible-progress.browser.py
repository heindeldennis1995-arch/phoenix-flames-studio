"""Isolated browser integration test. All requests intercepted; synthetic silent clips."""
from pathlib import Path
import tempfile, subprocess, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    files=[]
    for name,color in [('Orange Show','orange'),('Blue Flow','blue')]:
      f=Path(tmp)/(name+'.webm')
      subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i',f'color=c={color}:s=240x160:r=24','-t','2','-c:v','libvpx-vp9','-an','-y',str(f)],check=True)
      files.append(str(f))
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
    def route(r):
      if r.request.url.startswith(SITE):
        name=r.request.url[len(SITE):].split('?')[0]
        if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
        if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
      return r.abort()
    ctx.route('**/*',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('dialog',lambda a:a.accept('Blue Draft') if a.type=='prompt' else a.accept())
    page.goto(SITE,wait_until='domcontentloaded')
    page.wait_for_selector('#pfVPDashboard',state='attached')
    assert page.locator('#pfVPProjectCount').text_content()=='0 von 0 lokalen aktiven Projekten'
    page.evaluate("window.pfFoundation.go('edit')")
    page.locator('#file').set_input_files(files)
    page.wait_for_function('media.length===2&&!busy&&!sourceImport',timeout=30000)
    page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=media]').click()")
    page.locator('#pfVPMediaSearch').fill('orange')
    assert page.locator('#pfVPMediaCount').text_content()=='1 von 2 Videos'
    assert page.locator('#mediaList .mediaCard:visible').count()==1
    page.locator('#pfVPMediaSearch').fill('not found')
    assert '0 von 2' in page.locator('#pfVPMediaCount').text_content()
    page.locator('#pfVPMediaReset').click()
    assert page.locator('#mediaList .mediaCard:visible').count()==2
    page.locator('#pfVPMediaScope').select_option('ready')
    assert page.locator('#mediaList .mediaCard:visible').count()==2
    page.locator('#pfVPMediaScope').select_option('missing')
    assert page.locator('#mediaList .mediaCard:visible').count()==0
    page.locator('#pfVPMediaReset').click()
    page.evaluate("()=>{if(!segments.length)addAsset(media[0].id);if(segments.length===1)addAsset(media[1].id)}")
    page.wait_for_function('segments.length===2&&!busy')
    page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=media]').click()")
    page.locator('#pfVPMediaScope').select_option('used')
    assert page.locator('#pfVPMediaCount').text_content()=='2 von 2 Videos'
    page.locator('#pfVPMediaScope').select_option('unused')
    assert page.locator('#pfVPMediaCount').text_content().startswith('0 von 2')
    page.locator('#pfVPMediaReset').click()
    assert page.locator('#pfVPMediaSearch').evaluate('e=>e.getBoundingClientRect().height>=44')
    print('PASS local filename, available/missing, main-track use, reset and mobile media search')
    page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
    page.locator('#pf16TimelineExtra > summary').click()
    page.wait_for_timeout(800)
    before=page.evaluate('JSON.stringify(segments)')
    page.evaluate("async()=>{await navigatePrecisely(.5);document.getElementById('addMarker').click();await navigatePrecisely(2.5);document.getElementById('addMarker').click();await navigatePrecisely(0)}")
    page.wait_for_function("!document.getElementById('pfVPNextMark').disabled")
    page.locator('#pfVPNextMark').click()
    page.wait_for_function('Math.abs(playhead-.5)<.01')
    page.locator('#pfVPNextMark').click()
    page.wait_for_function('Math.abs(playhead-2.5)<.01')
    page.locator('#pfVPPrevMark').click()
    page.wait_for_function('Math.abs(playhead-.5)<.01')
    page.locator('#pfVPEnd').click()
    page.wait_for_function('Math.abs(playhead-totalDuration())<.01')
    page.locator('#pfVPStart').click()
    page.wait_for_function('Math.abs(playhead)<.01')
    assert page.evaluate('JSON.stringify(segments)')==before
    assert page.locator('#pfVPStart').evaluate('e=>e.getBoundingClientRect().height>=44')
    assert page.locator('.pf211-mobile-nav button').first.evaluate('e=>e.getBoundingClientRect().height>=44')
    assert page.locator('#pfVPTimeline').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
    print('PASS actual next/previous marker, end/start navigation; clips unchanged; touch dimensions')
    page.evaluate("()=>{document.getElementById('projectName').value='Fire Flow Show';document.getElementById('projectName').dispatchEvent(new Event('input',{bubbles:true}));window.pfUnified.editingSave();window.pfFoundation.go('dashboard')}")
    page.wait_for_function("document.getElementById('pfVPProjectCount').textContent.includes('1 von 1')")
    page.locator('#pfVPProjectSearch').fill('flow')
    assert page.locator('#pfVPProjectResults button').count()==1
    page.locator('#pfVPProjectSearch').fill('xyz')
    assert page.locator('#pfVPProjectResults button').count()==0
    page.locator('#pfVPProjectReset').click()
    page.locator('#pfVPProjectScope').select_option('favorite')
    assert page.locator('#pfVPProjectResults button').count()==0
    page.locator('#pfVPProjectReset').click()
    page.locator('#pfVPProjectResults button').click()
    page.wait_for_function("document.body.dataset.pf16View==='studio'&&!document.body.classList.contains('fHomeOpen')")
    assert page.evaluate('JSON.stringify(segments)')==before
    # Real existing project controls: mark first project favorite, then create independent project.
    first=page.evaluate("window.pfUnified.editingStatus().bound")
    page.evaluate("()=>{window.pfFoundation.go('cloud');document.querySelector('#uCards [aria-label=\"Als Favorit markieren\"]').click()}")
    page.wait_for_function("window.pfUnified.visibleProgressProjects().some(p=>p.favorite)")
    page.evaluate("()=>{[...document.querySelectorAll('#uCloudManager button')].find(b=>b.textContent==='＋ Neues Schnittprojekt').click()}")
    page.wait_for_function("window.pfUnified.visibleProgressProjects().length===2&&window.pfUnified.editingStatus().bound!=="+repr(first)+"&&!busy",timeout=30000)
    page.evaluate("window.pfFoundation.go('dashboard')")
    page.locator('#pfVPProjectScope').select_option('favorite')
    assert page.locator('#pfVPProjectResults button').count()==1
    assert 'Fire Flow Show' in page.locator('#pfVPProjectResults button').text_content()
    page.locator('#pfVPProjectResults button').click()
    page.wait_for_function("window.pfUnified.editingStatus().bound==="+repr(first)+"&&!busy",timeout=30000)
    assert page.evaluate('JSON.stringify(segments)')==before
    print('PASS dashboard local project search, favorite filter, reset, real project switch and restored clips')
    page.set_viewport_size({'width':844,'height':390})
    page.wait_for_timeout(400)
    assert page.locator('#pfVPTimeline').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
    page.set_viewport_size({'width':1440,'height':900})
    page.evaluate("window.pfFoundation.go('dashboard')")
    page.wait_for_timeout(400)
    assert page.locator('#pfVPDashboard').is_visible()
    if os.getenv('VP_SCREENSHOTS'):
      page.screenshot(path=str(ROOT.parent/'dashboard-preview.png'),full_page=False)
      page.evaluate("window.pfFoundation.go('edit')")
      page.wait_for_timeout(500)
      page.locator('#pfVPTimeline').scroll_into_view_if_needed()
      page.screenshot(path=str(ROOT.parent/'timeline-preview.png'),full_page=False)
    assert not errors,errors
    print('PASS landscape and desktop layout, no uncaught browser errors')
    browser.close()
if __name__=='__main__':run()
