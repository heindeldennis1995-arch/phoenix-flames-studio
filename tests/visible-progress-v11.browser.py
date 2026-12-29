"""Actual UI checks on a routed local copy of Live 1.20 + V1.1. No outgoing requests."""
from pathlib import Path
import tempfile, subprocess, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    files=[]
    for name,color,length in [('Orange Show','orange','2.3'),('Blue Flow','blue','1.2'),('Green Spin','green','1.7')]:
      f=Path(tmp)/(name+'.webm')
      subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i',f'color=c={color}:s=240x160:r=24','-t',length,'-c:v','libvpx-vp9','-an','-y',str(f)],check=True)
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
    mode={'cancel':False}
    def dialog(d):
      if mode['cancel']:d.dismiss()
      elif d.type=='prompt':d.accept('A Flow Draft')
      else:d.accept()
    page.on('dialog',dialog)
    page.goto(SITE,wait_until='domcontentloaded')
    page.wait_for_selector('#pfVPProjectNew')
    # Cancel leaves empty database and dashboard unchanged.
    mode['cancel']=True;page.locator('#pfVPProjectNew').click()
    assert page.evaluate('window.pfUnified.visibleProgressProjects().length')==0
    mode['cancel']=False
    page.evaluate("window.pfFoundation.go('edit')")
    page.locator('#file').set_input_files(files)
    page.wait_for_function('media.length===3&&!busy&&!sourceImport',timeout=30000)
    page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=media]').click()")
    before=page.evaluate('JSON.stringify(media.map(a=>[a.id,a.name,a.duration]))')
    def names():return page.locator('#mediaList>.mediaCard>strong').all_text_contents()
    page.locator('#pfVPMediaSort').select_option('name')
    assert names()==['Blue Flow.webm','Green Spin.webm','Orange Show.webm']
    page.locator('#pfVPMediaSort').select_option('long')
    assert names()==['Orange Show.webm','Green Spin.webm','Blue Flow.webm']
    page.locator('#pfVPMediaSort').select_option('short')
    assert names()==['Blue Flow.webm','Green Spin.webm','Orange Show.webm']
    page.locator('#pfVPMediaSort').select_option('import')
    assert names()==page.evaluate('media.map(a=>a.name)')
    assert page.evaluate('JSON.stringify(media.map(a=>[a.id,a.name,a.duration]))')==before
    page.locator('#pfVPMediaView1').click()
    assert page.locator('#mediaList').evaluate("e=>e.classList.contains('pfVPGrid')&&getComputedStyle(e).display==='grid'")
    page.locator('#pfVPMediaView2').click()
    assert page.locator('#mediaList').evaluate("e=>e.classList.contains('pfVPList')&&getComputedStyle(e).display==='grid'")
    assert page.locator('#pfVPMediaView2').get_attribute('aria-pressed')=='true'
    assert page.locator('#pfVPMediaView2').evaluate('e=>e.getBoundingClientRect().height>=44')
    page.locator('#pfVPMediaSearch').fill('orange')
    assert page.locator('#pfVPMediaCount').text_content()=='1 von 3 Videos'
    assert page.locator('#pf2217MediaSearch').input_value()=='orange'
    page.locator('#pfVPMediaAdvanced summary').click()
    page.locator('#pf2217MediaSearch').fill('blue')
    assert page.locator('#pfVPMediaSearch').input_value()=='blue'
    page.locator('#pf2218Ready').select_option('missing')
    page.locator('#pf2218Usage').select_option('used')
    assert page.locator('#pfVPMediaScope').input_value()=='custom'
    assert page.locator('#pfVPMediaCount').text_content().startswith('0 von 3')
    page.locator('#pfVPMediaReset').click()
    assert page.locator('#pf2218Ready').input_value()=='all' and page.locator('#pf2218Usage').input_value()=='all'
    assert page.locator('#pf2217MediaSearch').input_value()==''
    assert page.locator('#mediaList .mediaCard:visible').count()==3
    page.locator('#pfVPMediaAdvanced summary').click()
    print('PASS 3 sorts and import order; original media unchanged; raster/list and synchronized combined filters/reset')
    if os.getenv('VP_SCREENSHOTS'):
      page.locator('#pfVPMedia').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/'v11-media-preview.png'))
    # Actual clip operations and overview navigation.
    page.evaluate("()=>{for(const a of media){if(!segments.some(c=>c.assetId===a.id))addAsset(a.id)}}")
    page.wait_for_function('segments.length===3&&!busy')
    page.evaluate("document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
    page.locator('#pf16TimelineExtra > summary').click()
    page.wait_for_timeout(600)
    before=page.evaluate('JSON.stringify(segments)')
    page.evaluate("async()=>{await navigatePrecisely(.5);document.getElementById('markerName').value='Opening';document.getElementById('addMarker').click();await navigatePrecisely(2.5);document.getElementById('markerName').value='Feuerfinale';document.getElementById('addMarker').click();await navigatePrecisely(0)}")
    page.wait_for_function("document.querySelectorAll('#pfVPOverviewTrack .pfVPSegment').length===3&&document.querySelectorAll('#pfVPOverviewTrack .pfVPMarkerDot').length===2")
    options=page.locator('#pfVPMarkerPick option').all_text_contents()
    assert any('Opening' in v for v in options) and any('Feuerfinale' in v for v in options)
    value=page.evaluate("reelMarkers.find(m=>m.name==='Feuerfinale').id")
    page.locator('#pfVPMarkerPick').select_option(value)
    page.locator('#pfVPMarkerGo').click()
    page.wait_for_function('Math.abs(playhead-2.5)<.01')
    range=page.locator('#pfVPOverviewSeek')
    range.scroll_into_view_if_needed();box=range.bounding_box();range.click(position={'x':box['width']/2,'y':box['height']/2})
    page.wait_for_function('Math.abs(playhead-totalDuration()/2)<.25')
    assert page.evaluate('JSON.stringify(segments)')==before
    assert page.locator('#pfVPMarkerGo').evaluate('e=>e.getBoundingClientRect().height>=44')
    print('PASS proportional mini timeline (3 clips/2 markers), named marker seek, native slider seek; clips unchanged')
    page.evaluate("()=>{document.getElementById('projectName').value='Z Fire Show';document.getElementById('projectName').dispatchEvent(new Event('input',{bubbles:true}));window.pfUnified.editingSave();window.pfFoundation.go('dashboard')}")
    page.wait_for_function("window.pfUnified.visibleProgressProjects().length===1")
    first=page.evaluate("window.pfUnified.editingStatus().bound")
    assert '3 Clips' in page.locator('#pfVPProjectResults button').text_content()
    page.locator('#pfVPProjectNew').click()
    page.wait_for_function("window.pfUnified.visibleProgressProjects().length===2&&window.pfUnified.editingStatus().bound!=="+repr(first)+"&&!busy",timeout=30000)
    assert page.evaluate('segments.length')==0
    page.evaluate("window.pfFoundation.go('dashboard')")
    page.locator('#pfVPProjectSort').select_option('name')
    assert page.locator('#pfVPProjectResults button strong').all_text_contents()==['A Flow Draft','Z Fire Show']
    page.locator('#pfVPProjectSort').select_option('clips')
    assert page.locator('#pfVPProjectResults button strong').all_text_contents()==['Z Fire Show','A Flow Draft']
    page.locator('#pfVPProjectResults button').first.click()
    page.wait_for_function("window.pfUnified.editingStatus().bound==="+repr(first)+"&&!busy",timeout=30000)
    assert page.evaluate('JSON.stringify(segments)')==before
    print('PASS creation cancellation, direct dashboard creation, real clip/media counts, name/clip sorts and restored original')
    page.set_viewport_size({'width':844,'height':390})
    page.wait_for_timeout(500)
    assert page.locator('#pfVPOverview').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
    page.set_viewport_size({'width':1440,'height':900})
    page.wait_for_timeout(400)
    if os.getenv('VP_SCREENSHOTS'):
      page.locator('#pfVPOverview').scroll_into_view_if_needed()
      page.screenshot(path=str(ROOT.parent/'v11-timeline-preview.png'))
    page.evaluate("window.pfFoundation.go('dashboard')")
    page.wait_for_timeout(500)
    assert page.locator('#pfVPProjectNew').is_visible()
    if os.getenv('VP_SCREENSHOTS'):
      page.locator('#pfVPDashboard').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/'v11-dashboard-preview.png'))
    assert not errors,errors
    print('PASS mobile portrait/landscape, desktop; no uncaught browser errors')
    browser.close()
if __name__=='__main__':run()
