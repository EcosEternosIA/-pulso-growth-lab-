from pathlib import Path
import asyncio,json
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'

async def make():
  async with async_playwright() as p:
    browser=await p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-web-security'])
    page=await browser.new_page(viewport={'width':1440,'height':950},device_scale_factor=1)
    page_errors=[];page.on('pageerror',lambda e:page_errors.append(str(e)))
    html=(PUBLIC/'index.html').read_text().replace('<script type="module" src="assets/app.js"></script>','').replace('<link rel="stylesheet" href="assets/styles.css">','')
    await page.set_content(html,wait_until='domcontentloaded')
    await page.add_style_tag(path=str(PUBLIC/'assets/styles.css'))
    fixtures={m:json.loads((PUBLIC/'data'/f'dashboard-{m}.json').read_text()) for m in ['ALL','ES-MX','ES-CO','PT-BR']}
    await page.evaluate("""(fixtures) => { window.fetch = async (url,opts) => {
      const value=String(url); let market= (new URL(value,'http://local.test')).searchParams.get('market') || 'ALL';
      if(value.includes('api/dashboard')) return new Response(JSON.stringify(fixtures[market]),{status:200,headers:{'Content-Type':'application/json'}});
      if(value.includes('api/health')) return new Response(JSON.stringify({status:'ok'}),{status:200});
      if(value.includes('api/ai/brief')) return new Response(JSON.stringify({mode:'rules_engine',disclaimer:'Mocked in preview',assets:{headline:'Test',supporting:'Test',cta:'Test'}}),{status:200});
      if(value.includes('api/alerts'))return new Response(JSON.stringify({mode:'preview',alerts:[]}),{status:200});
      if(value.includes('api/audit'))return new Response(JSON.stringify({events:[]}),{status:200});
      throw new Error('Mock missing: '+value);
    }; }""",fixtures)
    await page.add_script_tag(path=str(PUBLIC/'assets/app.js'))
    await page.wait_for_timeout(450)
    print('KPIs:',await page.locator('#kpi-cpa').inner_text(),await page.locator('#kpi-ctr').inner_text(),'Errors',page_errors)
    await page.screenshot(path=str(ROOT/'preview-dashboard.png'),full_page=True)
    await page.locator('[data-view="experiments"]').click()
    await page.screenshot(path=str(ROOT/'preview-experiments.png'),full_page=True)
    print('EXPERIMENTS:',await page.locator('.compare-card').count(), 'p-values',await page.locator('.stat-chip').all_inner_texts())
    await page.locator('[data-view="studio"]').click()
    await page.screenshot(path=str(ROOT/'preview-studio.png'),full_page=True)
    await page.locator('#generate-brief').click()
    await page.wait_for_timeout(100)
    print('Creative brief:',(await page.locator('#brief-result').inner_text())[:200])
    await page.locator('[data-view="localization"]').click()
    await page.screenshot(path=str(ROOT/'preview-localization.png'),full_page=True)
    print('LOCALES:',await page.locator('.locale-card').count(),'ERR:',page_errors)
    await page.set_viewport_size({'width':390,'height':844})
    await page.evaluate("setView('overview')")
    await page.screenshot(path=str(ROOT/'preview-mobile.png'),full_page=True)
    print('MOBILE Overflow:',await page.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    landing=await browser.new_page(viewport={'width':1350,'height':900})
    html=(PUBLIC/'landing.html').read_text().replace('<script type="module" src="assets/landing.js"></script>','').replace('<link rel="stylesheet" href="assets/landing.css">','')
    await landing.set_content(html,wait_until='domcontentloaded')
    await landing.add_style_tag(path=str(PUBLIC/'assets/landing.css'))
    locales=json.loads((PUBLIC/'data/locales.json').read_text())
    await landing.evaluate("""(locales)=>{window.fetch=async url => new Response(JSON.stringify(locales),{status:200});window.history.replaceState({},'', '?market=PT-BR&variant=B');}""",locales)
    await landing.add_script_tag(path=str(PUBLIC/'assets/landing.js'))
    await landing.wait_for_timeout(150)
    print('LANDING TITLE:',await landing.locator('#landing-title').inner_text())
    await landing.screenshot(path=str(ROOT/'preview-landing.png'),full_page=True)
    await browser.close()

asyncio.run(make())
