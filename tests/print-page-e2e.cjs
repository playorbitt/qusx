const {chromium}=require('playwright-core');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':undefined),args:['--ignore-certificate-errors']});
 const live=process.argv.includes('--live');
 try{
  await Promise.all(['slow','error'].map(async scenario=>{
   const p=await browser.newPage({viewport:{width:648,height:600},serviceWorkers:'block'});
   await p.addInitScript(()=>{
    localStorage.setItem('quran-experience','explore');
    localStorage.setItem('quran-reading-style','reflow');
    localStorage.setItem('quran-text-script','uthmani-simple');
    localStorage.setItem('quran-page-view','scroll');
   });
   if(!live)await p.route('https://hadhr.pages.dev/p5',r=>r.fulfill({body:fs.readFileSync(path.join(__dirname,'../index.html')),contentType:'text/html; charset=utf-8'}));
   let release;const fontGate=new Promise(r=>release=r);
   await p.route('https://verses.quran.foundation/fonts/quran/hafs/v2/woff2/p5.woff2',async r=>{
    await fontGate;
    if(scenario==='error')await r.abort();
    else await r.continue();
   });
   await p.goto('https://hadhr.pages.dev/p5',{waitUntil:'domcontentloaded'});
   const page=p.locator('.mushaf-page[data-page-num="5"].is-visible');
   const status=page.locator('.mushaf-font-status'),flow=page.locator('.mushaf-text');
   await status.waitFor({state:'visible',timeout:18000});
   assert.match(await status.innerText(),/Loading Madani Mushaf/);
   assert.equal(await flow.isVisible(),false);
   assert.ok(await p.locator('#pageNav').isVisible());
   if(scenario==='slow'){
    await p.getByText('Showing readable Arabic while the Madani font loads.',{exact:true}).waitFor({timeout:9000});
    assert.equal(await flow.isVisible(),true);
    release();
    await page.locator('.mushaf-glyph').first().waitFor({timeout:20000});
    assert.equal(await status.count(),0);
    assert.match(await flow.evaluate(e=>getComputedStyle(e).fontFamily),/QCFP5/);
   }else{
    release();
    await p.getByText('Madani font unavailable. Showing readable Arabic.',{exact:true}).waitFor({timeout:9000});
    assert.equal(await flow.isVisible(),true);
   }
   assert.equal(new URL(p.url()).pathname,'/p5');
   assert.equal(await p.evaluate(()=>localStorage.getItem('quran-reading-style')),'reflow');
   console.log('PASS p5: '+scenario+' font, correct page and saved preference preserved');
  }));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

