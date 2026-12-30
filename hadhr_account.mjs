// Account and progress synchronization for Hadhr. No analytics or automatic guest import.
const empty=()=>({version:1,listened:{},read:{},ranges:{},readChanged:{},resume:null});
export function canonical(value){
  if(Array.isArray(value))return value.map(canonical);
  if(value&&typeof value==='object')return Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])]));
  return value;
}
export function sameSnapshot(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
export async function syncProgress({db,bridge,owner,active=()=>true}){
  for(let attempt=0;attempt<5;attempt++){
    if(!active()||bridge.owner()!==owner)return false;
    const {data:row,error}=await db.read(owner);if(error)throw error;
    if(!active()||bridge.owner()!==owner)return false;
    if(!row){
      const {error:e}=await db.insert(owner,empty());if(e&&e.code!=='23505')throw e;
      continue;
    }
    const local=bridge.snapshot();
    const reset=local.cloudGeneration!=null&&local.cloudGeneration!==row.generation;
    if(!await bridge.absorb(owner,row.snapshot,row.generation,reset))return false;
    if(!active()||bridge.owner()!==owner)return false;
    const next=bridge.snapshot();delete next.cloudGeneration;
    if(sameSnapshot(next,bridge.normalize(row.snapshot)))return true;
    const {data:updated,error:e}=await db.update(owner,row.revision,row.generation,next);
    if(e)throw e;
    if(updated)return true;
  }
  throw Error('Another device is syncing. Try again.');
}
export function progressDatabase(client){
  const rows=()=>client.from('hadhr_progress');
  return {
    read:owner=>rows().select('revision,generation,snapshot').eq('user_id',owner).maybeSingle(),
    insert:(owner,snapshot)=>rows().insert({user_id:owner,snapshot}),
    update:(owner,revision,generation,snapshot)=>rows().update({snapshot,revision:revision+1,updated_at:new Date().toISOString()}).eq('user_id',owner).eq('revision',revision).eq('generation',generation).select('revision').maybeSingle(),
    reset:(owner,revision,generation)=>rows().update({snapshot:empty(),revision:revision+1,generation:generation+1,updated_at:new Date().toISOString()}).eq('user_id',owner).eq('revision',revision).eq('generation',generation).select('generation').maybeSingle()
  };
}
export async function mountHadhrAccount(bridge){
  const config=await fetch('/hadhr_account_config.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null);
  if(!config?.enabled||!config.url||!config.publishableKey)return;
  const {createClient}=await import('/hadhr_auth_vendor.mjs');
  const client=createClient(config.url,config.publishableKey,{auth:{flowType:'pkce',detectSessionInUrl:true,persistSession:true,autoRefreshToken:true,storageKey:'hadhr-auth-v1'}});
  const db=progressDatabase(client);
  let user=null,enabled=false,busy=false,activeRun=null,switchSerial=Promise.resolve(),generation=0;
  const preference=id=>'hadhr-cloud-enabled:'+id;
  const getPref=id=>{try{return localStorage.getItem(preference(id))==='1'}catch{return false}};
  const setPref=(id,v)=>{try{localStorage.setItem(preference(id),v?'1':'0')}catch{}};
  const launch=document.createElement('button');launch.type='button';launch.className='hadhr-account-launch';launch.textContent='Account & progress';
  const parent=document.getElementById('chromeMore')||document.body;parent.append(launch);
  const dialog=document.createElement('dialog');dialog.id='hadhrAccountDialog';dialog.setAttribute('aria-labelledby','hadhrAccountTitle');
  dialog.innerHTML='<header><h2 id="hadhrAccountTitle">Your progress</h2><button type="button" data-act="close" aria-label="Close">×</button></header><p class="hadhr-account-intro">Keep your Quran reading and listening progress across devices.</p><section data-guest><form><label for="hadhrEmail">Email address</label><input id="hadhrEmail" type="email" required autocomplete="email" placeholder="you@example.com"><button type="submit" class="primary">Send sign-in link</button></form><p class="hadhr-account-note">You can continue reading without signing in.</p></section><section data-user hidden><p data-email class="hadhr-account-note"></p><div class="hadhr-account-stats"><div><strong data-read>0</strong><span>Ayahs marked read</span></div><div><strong data-listened>0</strong><span>Ayahs listened</span></div><div><strong data-total>0</strong><span>Unique ayahs</span></div><div><strong data-time>0 min</strong><span>Unique audio covered</span></div></div><p class="hadhr-account-note">Cloud sync saves reading marks, listened ayahs, coverage intervals and the last playback position to your private account. It is optional. No public leaderboard or analytics.</p><button type="button" data-act="enable" class="primary">Enable cloud sync</button><button type="button" data-act="import" hidden>Import this device’s guest progress</button><button type="button" data-act="sync" hidden>Sync now</button><button type="button" data-act="disable" hidden>Pause cloud sync</button><button type="button" data-act="reset" hidden>Delete synced progress</button><button type="button" data-act="logout">Sign out</button></section><p role="status" data-status class="hadhr-account-status"></p>';
  document.body.append(dialog);
  const q=s=>dialog.querySelector(s),btn=s=>q('[data-act="'+s+'"]'),status=s=>q('[data-status]').textContent=s;
  function show(){
    q('[data-guest]').hidden=!!user;q('[data-user]').hidden=!user;
    q('[data-email]').textContent=user?.email||'';
    btn('enable').hidden=enabled;
    for(const a of ['import','sync','disable','reset'])btn(a).hidden=!enabled;
    const stats=bridge.stats();
    q('[data-read]').textContent=stats.read.toLocaleString();q('[data-listened]').textContent=stats.listened.toLocaleString();
    q('[data-total]').textContent=stats.unique.toLocaleString();
    q('[data-time]').textContent=Math.floor(stats.seconds/60).toLocaleString()+' min';
  }
  const runSync=()=>{
    if(activeRun)return activeRun;
    const owner=user?.id,rev=generation;
    const active=()=>enabled&&user?.id===owner&&rev===generation&&navigator.onLine!==false;
    if(!owner||!active())return Promise.resolve(false);
    activeRun=(async()=>{
      try{const ok=await syncProgress({db,bridge,owner,active});if(ok&&active()){status('Progress synced.');show();}return ok;}
      catch{if(active())status('Cloud sync unavailable. Progress stays on this device; we will retry.');return false;}
      finally{activeRun=null;}
    })();
    return activeRun;
  };
  async function changeSession(next){
    const previous=user?.id;
    if(previous===next?.id&&next){user=next;show();return;}
    generation++;enabled=false;await activeRun;await bridge.activate(null);
    user=next||null;
    if(user&&getPref(user.id)){try{await bridge.activate(user.id);enabled=true;void runSync();}catch{status('Could not restore local account progress.');}}
    show();
  }
  function queueSession(next){switchSerial=switchSerial.then(()=>changeSession(next),()=>changeSession(next));return switchSerial;}
  client.auth.onAuthStateChange((event,session)=>{if(['INITIAL_SESSION','SIGNED_IN','SIGNED_OUT','USER_UPDATED'].includes(event))setTimeout(()=>void queueSession(session?.user??null).catch(()=>status('Account unavailable.')),0);});
  launch.onclick=()=>{show();if(!dialog.open)dialog.showModal();};
  btn('close').onclick=()=>dialog.close();
  q('form').onsubmit=async e=>{
    e.preventDefault();if(busy)return;busy=true;const submit=q('button[type=submit]');submit.disabled=true;
    try{const email=q('#hadhrEmail').value.trim();const {error}=await client.auth.signInWithOtp({email,options:{emailRedirectTo:location.origin+'/'}});if(error)throw error;status('Check your email for a sign-in link. Open it on this browser.');}
    catch{status('Could not send sign-in link. Please try again later.');}finally{busy=false;submit.disabled=false;}
  };
  const action=fn=>async()=>{if(busy)return;busy=true;try{await fn();}catch{status('Could not complete this action. Please retry.');}finally{busy=false;show();}};
  btn('enable').onclick=action(async()=>{if(!user)return;await switchSerial;await bridge.activate(user.id);setPref(user.id,true);generation++;enabled=true;status('Cloud sync enabled.');await runSync();});
  btn('import').onclick=action(async()=>{if(!user||!enabled)return;if(!confirm('Copy this device’s guest progress into your private account?'))return;if(!await runSync()){status('Connect to the internet and sync before importing.');return;}if(bridge.importGuest(user.id)){status('Guest progress imported.');await runSync();}});
  btn('sync').onclick=action(runSync);
  btn('disable').onclick=action(async()=>{if(!user)return;await runSync();generation++;enabled=false;setPref(user.id,false);await activeRun;await bridge.activate(null);status('Cloud sync paused. Existing cloud progress remains saved.');});
  btn('logout').onclick=action(async()=>{if(enabled)await runSync();generation++;enabled=false;await activeRun;await bridge.activate(null);const {error}=await client.auth.signOut({scope:'local'});if(error)throw error;user=null;status('Signed out. Guest progress remains on this device.');});
  btn('reset').onclick=action(async()=>{
    if(!user||!enabled||!confirm('Delete your synced reading and listening progress on all devices? Guest progress will not be deleted.'))return;
    const owner=user.id;generation++;enabled=false;await activeRun;
    try{for(let attempt=0;attempt<5;attempt++){const {data:row,error}=await db.read(owner);if(error)throw error;if(!row)break;const {data:result,error:e}=await db.reset(owner,row.revision,row.generation);if(e)throw e;if(result){await bridge.absorb(owner,empty(),result.generation,true);status('Synced progress deleted.');return;}}throw Error('Retry');}
    finally{enabled=bridge.owner()===owner;}
  });
  setInterval(()=>{if(enabled)void runSync();if(dialog.open)show();},15000);
  window.addEventListener('online',()=>void runSync());
  const {data}=await client.auth.getSession();await queueSession(data.session?.user??null);
  if(user&&location.search.includes('code=')){show();dialog.showModal();}
}
