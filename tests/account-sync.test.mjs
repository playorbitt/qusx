import test from 'node:test';
import assert from 'node:assert/strict';
import {syncProgress,sameSnapshot} from '../hadhr_account.mjs';
const empty=()=>({version:1,read:{},listened:{},ranges:{},readChanged:{},resume:null});
const copy=x=>structuredClone(x);
function device(owner,initial=empty()){
 let value=initial;
 return {owner:()=>owner,snapshot:()=>copy(value),normalize:copy,absorb:async(id,s,g,reset)=>{if(id!==owner)return false;value=reset?copy(s):{...value,read:{...value.read,...s.read},listened:{...value.listened,...s.listened}};value.cloudGeneration=g;return true;}};
}
function database(){
 const rows=new Map();
 return {rows,read:async id=>({data:copy(rows.get(id))}),insert:async(id,s)=>{if(rows.has(id))return {error:{code:'23505'}};rows.set(id,{revision:1,generation:1,snapshot:copy(s)});return {};},update:async(id,r,g,s)=>{const x=rows.get(id);if(x.revision!==r||x.generation!==g)return {data:null};rows.set(id,{revision:r+1,generation:g,snapshot:copy(s)});return {data:{revision:r+1}};}};
}
test('canonical snapshot comparison is stable despite key order',()=>assert.ok(sameSnapshot({a:1,b:2},{b:2,a:1})));
test('two devices merge unique progress and other account stays separate',async()=>{
 const db=database(),a=device('one',{...empty(),read:{'1:1':1}}),b=device('one',{...empty(),read:{'1:2':1}}),c=device('two');
 for(const bridge of [a,b,a,c])assert.ok(await syncProgress({db,bridge,owner:bridge.owner()}));
 assert.deepEqual(a.snapshot().read,{'1:1':1,'1:2':1});assert.deepEqual(c.snapshot().read,{});
});
test('a remote reset prevents an older device restoring deleted progress',async()=>{
 const db=database(),a=device('one',{...empty(),read:{'1:1':1}});await syncProgress({db,bridge:a,owner:'one'});
 db.rows.set('one',{revision:3,generation:2,snapshot:empty()});await syncProgress({db,bridge:a,owner:'one'});
 assert.deepEqual(a.snapshot().read,{});assert.equal(a.snapshot().cloudGeneration,2);
});
test('signed-out or mismatched account cannot sync',async()=>{
 const db=database(),a=device('one');assert.equal(await syncProgress({db,bridge:a,owner:'two'}),false);assert.equal(await syncProgress({db,bridge:a,owner:'one',active:()=>false}),false);assert.equal(db.rows.size,0);
});
