import {test} from 'node:test';
import assert from 'node:assert/strict';
import worker,{parseRange} from '../hadhr_media.mjs';

const audio = new Uint8Array([1,2,3,4,5,6]);
const obj = {
  size: audio.length, httpEtag: '"file-v1"',
  uploaded: new Date('2026-12-09T00:00:00Z'),
  writeHttpMetadata() {},
};
const keys=[];
const env = {
  ASSETS: { fetch: async () => new Response('asset') },
  HADHR_AUDIO: {
    async head(key) { keys.push(key);return obj; },
    async get(key,opts) {
      keys.push(key);
      const {offset,length}=opts?.range||{offset:0,length:audio.length};
      return {...obj,body: audio.slice(offset,offset+length)};
    },
  },
};
const url='https://hadhr.pages.dev/recitation/v1/al-hadr/juz-01.m4a';
const get=(init, address=url, bindings=env)=>worker.fetch(new Request(address,init),bindings);
test('range parser handles end bounds and the Safari probe', ()=>{
  assert.deepEqual(parseRange('bytes=0-1',6),{offset:0,length:2});
  assert.deepEqual(parseRange('bytes=2-',6),{offset:2,length:4});
  assert.deepEqual(parseRange('bytes=-3',6),{offset:3,length:3});
  assert.deepEqual(parseRange('bytes=3-80',6),{offset:3,length:3});
  assert.equal(parseRange('bytes=6-',6),false);
  assert.equal(parseRange('bytes=-0',6),false);
  assert.equal(parseRange('bytes=1-2,4-5',6),null);
});
test('native browser media requests receive exact 206 responses',async ()=>{
  const r=await get({headers:{Range:'bytes=2-4'}});
  assert.equal(r.status,206);assert.equal(r.headers.get('content-range'),'bytes 2-4/6');
  assert.equal(r.headers.get('content-length'),'3');
  assert.equal(r.headers.get('accept-ranges'),'bytes');
  assert.deepEqual([...new Uint8Array(await r.arrayBuffer())],[3,4,5]);
  assert(keys.includes('hadhr/v1/al-hadr/juz-01.m4a'));
});
test('HEAD, full stream, conditional, and invalid range responses',async ()=>{
  const head=await get({method:'HEAD'});
  assert.equal(head.status,200);assert.equal(head.headers.get('content-length'),'6');
  assert.equal(head.body,null);
  const all=await get({headers:{Range:'bytes=0-1','If-Range':'"old"'}});
  assert.equal(all.status,200);
  assert.deepEqual([...new Uint8Array(await all.arrayBuffer())],[1,2,3,4,5,6]);
  assert.equal((await get({headers:{'If-None-Match':'"file-v1"'}})).status,304);
  const bad=await get({headers:{Range:'bytes=6-'}});
  assert.equal(bad.status,416);assert.equal(bad.headers.get('content-range'),'bytes */6');
});
test('only the requested two audio sets are served; Pages assets unaffected',async ()=>{
  const started=keys.length;
  assert.equal((await get({method:'POST'})).status,405);
  assert.equal((await get({},'https://hadhr.pages.dev/recitation/v1/para/para-31.m4a')).status,404);
  assert.equal((await get({},'https://hadhr.pages.dev/recitation/v1/panipati/notes.json')).status,404);
  assert.equal((await get({},url,{})).status,503);
  assert.equal(await (await get({},'https://hadhr.pages.dev/local_alhadr/manifest.json')).text(),'asset');
  assert.equal(keys.length,started);
  assert.equal((await get({method:'HEAD'},'https://hadhr.pages.dev/recitation/v1/para/para-30.m4a')).status,200);
  assert.equal(keys.at(-1),'hadhr/v1/para/para-30.m4a');
});
