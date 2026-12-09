
const assert=require('node:assert/strict'), http=require('node:http'), fs=require('node:fs'), path=require('node:path'),vm=require('node:vm');
const {chromium}=require('playwright-core');
const root=path.resolve(__dirname,'..');
const js=fs.readFileSync(path.join(root,'hadhr_tracker.js'),'utf8').split('\n(function () {')[0];
const context=vm.createContext({});
vm.runInContext(js+';globalThis.coverage=HadhrCoverage;',context);
const c=context.coverage, plain=x=>JSON.parse(JSON.stringify(x));
assert.deepEqual(plain(c.merge([[4,5],[0,2],[1,3],[0,2]])),[[0,3],[4,5]]);
assert.equal(c.covered([[0,3],[4,5]],2,4.5),false);
assert.equal(c.covered(c.merge([[0,2],[2,3]]),0,3),true);
assert.equal(c.covered([[0,3]],2,2),false);
console.log('PASS coverage merge: no skipped spans or double credit');
const chrome=[process.env.CHROME_PATH,'C:/Program Files/Google/Chrome/Application/chrome.exe','/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>p&&fs.existsSync(p));
const type={'.html':'text/html','.json':'application/json','.js':'text/javascript','.wav':'audio/wav'};
const waves={};
require('node:child_process').execFileSync(process.env.PYTHON||'python',
  ['tests/build_timing_shards.py','--output',root],{cwd:root,stdio:'inherit'});
function wave(seconds){
  const rate=8000, n=Math.round(seconds*rate), b=Buffer.alloc(44+n,128);
  b.write('RIFF',0);b.writeUInt32LE(n+36,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);
  b.writeUInt16LE(1,22);b.writeUInt32LE(rate,24);b.writeUInt32LE(rate,28);b.writeUInt16LE(1,32);b.writeUInt16LE(8,34);
  b.write('data',36);b.writeUInt32LE(n,40);return b;
}
for(const p of ['local_alhadr','local_para']){
  const m=JSON.parse(fs.readFileSync(path.join(root,p,'manifest.json')));
  waves[p]=wave(m.tracks[0].durationSeconds);
}
const server=http.createServer((req,res)=>{
  const url=new URL(req.url,'http://localhost'), name=decodeURIComponent(url.pathname), p=name.split('/')[1];
  if(/\/fixture\/(?:juz|para)-01\.m4a$/.test(name)&&waves[p]){
    const b=waves[p], m=/^bytes=(\d+)-(\d*)/.exec(req.headers.range||'');
    const a=m?+m[1]:0,z=m&&m[2]?Math.min(+m[2],b.length-1):b.length-1;
    if(a>=b.length){res.writeHead(416,{'Content-Range':'bytes */'+b.length});return res.end();}
    res.writeHead(m?206:200,{'Content-Type':'audio/wav','Accept-Ranges':'bytes','Content-Length':z-a+1,...(m?{'Content-Range':'bytes '+a+'-'+z+'/'+b.length}:{})});
    return res.end(b.subarray(a,z+1));
  }
  const f=path.resolve(root,'.'+(name==='/'?'/index.html':name));
  if(!f.startsWith(root+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);return res.end();}
  res.setHeader('Content-Type',type[path.extname(f)]||'application/octet-stream');
  if(waves[p]&&(name.endsWith('/manifest.json')||name.endsWith('/timings-v1/index.json'))){
    const m=JSON.parse(fs.readFileSync(f));m.audioBase='http://'+req.headers.host+'/'+p+'/fixture';m.surahAudioBase=m.audioBase;m.audioFallbackBases=[];
    return res.end(JSON.stringify(m));
  }
  fs.createReadStream(f).pipe(res);
});
(async()=>{
 let browser;
 try{
  await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  browser=await chromium.launch({executablePath:chrome,headless:true,args:['--autoplay-policy=no-user-gesture-required','--ignore-certificate-errors']});
  const page=await browser.newPage({viewport:{width:390,height:844},serviceWorkers:'block'});
  const fetched=[];
  page.on('request',req=>{
    const p=new URL(req.url()).pathname;
    if(/\/local_(alhadr|para)\/(timings-v1\/|manifest\.json)/.test(p))fetched.push(p);
  });
  const errs=[];page.on('pageerror',e=>errs.push(e.message));
  const url='http://127.0.0.1:'+server.address().port+'/?pack=local_alhadr';
  await page.addInitScript(()=>localStorage.setItem('qusx-presentation-v2','translation'));
  await page.route('**/fonts/quran/hafs/v2/woff2/p1.woff2',async route=>{
    await new Promise(ok=>setTimeout(ok,950));
    await route.continue();
  });
  await page.addInitScript(()=>{
    window.visibleFirstPaper=[];
    const sample=new MutationObserver(()=>{
      const page=document.querySelector('.mushaf-page.is-visible[data-page-num="1"]');
      const paper=page?.querySelector('.mushaf-text');
      if(paper&&getComputedStyle(paper).visibility==='visible'){
        const kind=paper.classList.contains('native-words')?'fallback':'print';
        if(!visibleFirstPaper.includes(kind))visibleFirstPaper.push(kind);
      }
    });
    sample.observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['class','data-font-pending']});
  });
  await page.goto(url,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>LOCAL_MANIFEST?.tracks.length&&VERSES.length&&!readerLoading,{},{timeout:30000});
  assert.deepEqual(fetched, ['/local_alhadr/timings-v1/index.json','/local_alhadr/timings-v1/surah-1.json']);
  assert.equal(await page.evaluate(()=>readerPresentation),'reading');
  assert.equal(await page.locator('body').evaluate(el=>el.classList.contains('reader-translation')),false);
  assert(await page.locator('.mushaf-page').count()>0);
  await page.waitForFunction(()=>visibleFirstPaper.includes('print'),{},{timeout:10000});
  assert.deepEqual(await page.evaluate(()=>visibleFirstPaper),['print']);
  console.log('PASS slow font: page waits silently and first visible Arabic uses the print font');
  console.log('PASS Mushaf opens despite an old translation preference');
  const openProgress=async()=>{
    if(!await page.locator('#chromeMore').isVisible())await page.locator('#chromeMoreBtn').click();
    const pane=page.locator('#readerProgressTools');
    if(!await pane.evaluate(el=>el.open))await pane.locator(':scope > summary').click();
  };
  await openProgress();
  await page.locator('#juzProgressContinue').click();
  await page.waitForFunction(()=>browseMode==='juz'&&VERSES.length>100&&!readerLoading&&audio.currentTime>17.7&&!audio.paused,{},{timeout:30000});
  assert.equal(await page.evaluate(()=>mode),'mushaf');
  assert.equal(fetched.at(-1),'/local_alhadr/timings-v1/juz-1.json');
  assert(!fetched.some(p=>p.endsWith('/manifest.json')));
  console.log('PASS startup loads only Fatiha; Juz Play fetches just the selected timings');
  assert(await page.locator('.mushaf-page.is-visible .mushaf-glyph').count()>0);
  const samePaper=await page.evaluate(()=>{
    const p=document.querySelector('.mushaf-page.is-visible .mushaf-text');
    document.getElementById('juzFollowToggle').click();
    document.getElementById('juzFollowToggle').click();
    return p===document.querySelector('.mushaf-page.is-visible .mushaf-text')&&mode==='mushaf';
  });
  assert(samePaper);
  console.log('PASS Follow keeps the same printed page and renderer');
  await page.waitForFunction(()=>audio.currentTime>20.5);
  await page.evaluate(()=>jumpToVerse(findVerseIdx(1,5),true));
  await page.waitForFunction(()=>audio.currentTime>28.9);
  await page.evaluate(()=>audio.pause());
  const saved=()=>page.evaluate(()=>new Promise((resolve,reject)=>{const r=indexedDB.open('hadhr-juz-progress',1);r.onerror=reject;r.onsuccess=()=>{const d=r.result,q=d.transaction('tracker').objectStore('tracker').get('state');q.onsuccess=()=>{d.close();resolve(q.result);};q.onerror=reject;};}));
  await page.waitForTimeout(350);
  const before=await saved();
  assert(before.listened['1:1'],'played first ayah');
  assert(!before.listened['1:3'],'forward seek must not credit ayah 3');
  assert(before.resume.at>28.9);
  await openProgress();
  assert.equal(await page.locator('#juzProgressGap').isVisible(),true);
  console.log('PASS actual Chrome playback, forward skip, and persisted resume');
  await page.reload({waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>LOCAL_MANIFEST?.tracks.length&&VERSES.length&&!readerLoading,{},{timeout:30000});
  assert.equal(await page.evaluate(()=>readerPresentation),'reading');
  await openProgress();
  await page.locator('#juzProgressContinue').click();
  await page.waitForFunction(expected=>Math.abs(audio.currentTime-expected)<0.95&&!audio.paused&&!pendingAudioSeek,before.resume.at,{timeout:15000});
  const state=await page.evaluate(async()=>{
     const pageBefore=currentPageIdx, before=audio.currentTime;
     await goMushafPage(1);
     return {before,pageBefore,pageAfter:currentPageIdx,after:audio.currentTime,paused:audio.paused};
  });
  assert.notEqual(state.pageBefore,state.pageAfter);assert.equal(state.paused,false);assert(Math.abs(state.after-state.before)<1);
  console.log('PASS reload resumes exact recording; manual page turn leaves audio playing');
  await page.evaluate(()=>audio.pause());
  const ref=await page.evaluate(()=>VERSES[currentVerseIdx].surah+':'+VERSES[currentVerseIdx].ayah);
  await page.evaluate(()=>{const el=document.getElementById('reciterSelect');el.value='local_para';el.dispatchEvent(new Event('change'));});
  await page.waitForFunction(ref=>RECITER_CONFIG==='local_para'&&!readerLoading&&!pendingAudioSeek&&
    audio.currentSrc.includes('/local_para/fixture/para-01.m4a')&&
    VERSES[currentVerseIdx]?.surah+':'+VERSES[currentVerseIdx]?.ayah===ref,ref,{timeout:25000});
  assert(fetched.includes('/local_para/timings-v1/juz-1.json'));
  assert.equal(await page.evaluate(()=>Object.keys(LOCAL_MANIFEST.juzRefs).length),30);
  console.log('PASS reciter switches to the same ayah; the tracker still has all 30 juz');
  await openProgress();
  await page.locator('#juzProgressOverview summary').click();
  await page.locator('#juzProgressRead').click();
  await page.waitForTimeout(300);assert((await saved()).read[ref]);
  await page.locator('#juzProgressRead').click();
  await page.waitForTimeout(300);assert(!(await saved()).read[ref]);
  const unavailable=await browser.newPage({viewport:{width:390,height:844},serviceWorkers:'block'});
  await unavailable.route('**/fonts/quran/hafs/v2/woff2/p1.woff2',route=>route.abort());
  await unavailable.goto(url,{waitUntil:'domcontentloaded'});
  await unavailable.waitForFunction(()=>document.querySelector('.mushaf-page.is-visible[data-page-num="1"]:not([aria-busy]) .mushaf-text.native-words'),{},{timeout:15000});
  await unavailable.close();
  const fallback=await browser.newPage({viewport:{width:390,height:844},serviceWorkers:'block'});
  const full=fallback.waitForResponse(r=>r.url().endsWith('/local_alhadr/manifest.json')&&r.ok());
  await fallback.route('**/local_alhadr/timings-v1/surah-1.json',route=>route.fulfill({status:404}));
  await fallback.goto(url,{waitUntil:'domcontentloaded'});
  await full;
  await fallback.waitForFunction(()=>!readerLoading&&VERSES.length===7&&!!VERSES[0].audio,{},{timeout:30000});
  await fallback.close();
  console.log('PASS missing shard falls back to the original timing manifest');
  console.log('PASS font failure settles on readable Arabic');
  assert.deepEqual(errs,[]);
  console.log('PASS separate reversible read marks; no uncaught browser errors');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

