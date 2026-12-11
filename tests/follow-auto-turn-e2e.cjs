const {chromium}=require('playwright-core');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const origin=process.env.HADHR_ORIGIN||'https://hadhr.pages.dev';
const live=process.argv.includes('--live');
const wait=(p,f,arg)=>p.waitForFunction(f,arg,{timeout:20000});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':undefined),args:['--ignore-certificate-errors','--autoplay-policy=no-user-gesture-required','--mute-audio']});
 try {
 for (const pack of ['local_alhadr','local_para']){
  const p=await browser.newPage({viewport:{width:650,height:720},serviceWorkers:'block'});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  if(!live)await p.route(u=>u.origin===origin&&/^\/p\d+$/.test(u.pathname),r=>r.fulfill({body:fs.readFileSync(path.join(__dirname,'../index.html')),contentType:'text/html; charset=utf-8'}));
  await p.goto(origin+'/p5?pack='+pack,{waitUntil:'domcontentloaded'});
  await wait(p,()=>!readerLoading&&!pendingAudioSeek&&document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='5');
  await p.locator('#juzFollowToggle').click();
  await p.locator('#playBtn').click();
  await wait(p,()=>!audio.paused&&!!document.querySelector('.mushaf-page.is-visible .word.active-word'));
  const point=await p.evaluate(()=>{
   const points=n=>[...document.querySelectorAll('.mushaf-page[data-page-num="'+n+'"] .word[data-ayah][data-word]')].flatMap(el=>{
    const v=VERSES.find(x=>x.surah===+el.dataset.surah&&x.ayah===+el.dataset.ayah&&x.audio===currentAudioKey);
    const w=v?.words?.find(([i])=>i===+el.dataset.word);
    return w?[v.source_offset_ms+w[1]]:[];
   });
   const a=points(5).sort((a,b)=>a-b), b=points(6).sort((a,b)=>a-b);
   if(!a.length||!b.length||a.at(-1)>=b[0])return null;
   const before=Math.max(a.at(-1),b[0]-300);
   return {before:before/1000,boundary:b[0]/1000,src:audio.currentSrc};
  });
  assert.ok(point,pack+' needs real timings at boundary');
  await p.evaluate(t=>{audio.currentTime=t},point.before);
  await wait(p,t=>!audio.seeking&&audio.currentTime>t+.45,point.boundary);
  assert.equal(await p.locator('.mushaf-page.is-visible').getAttribute('data-page-num'),'6',pack+' Follow did not turn page as real audio crossed the boundary');
  assert.equal(new URL(p.url()).pathname,'/p6');
  const state=await p.evaluate(()=>({src:audio.currentSrc,paused:audio.paused,hidden:document.querySelectorAll('.mushaf-page:not(.is-visible) .word.active-word').length}));
  assert.deepEqual(state,{src:point.src,paused:false,hidden:0});
  assert.deepEqual(errors,[]);
  console.log(pack+': PASS natural page 5 to 6 with uninterrupted audio');
  await p.close();
 }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

