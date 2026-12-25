import test from 'node:test';
import assert from 'node:assert/strict';
import {history,historyNotice,saveSummary,deleteSummary,clearHistory} from '../src/storage.js';
const KEY='careerlens-summary-history-v2';
const result={score:60,createdAt:'2026-12-25T12:00:00Z',modelUsed:false,version:'test',requiredMissing:['SQL'],preferredMissing:[],components:{required:0}};
function memory(){const values=new Map();globalThis.localStorage={getItem:key=>values.get(key)??null,setItem:(key,value)=>values.set(key,value),removeItem:key=>values.delete(key)};return values;}

test('history save/delete preserves a capped summary and omits raw source',()=>{
  const values=memory();
  const id=saveSummary({title:'Backend',text:'Private job text'}, {...result,rawResume:'private'});
  assert.equal(history().length,1);assert.equal(historyNotice(),'');
  assert.ok(!values.get(KEY).includes('private'));
  deleteSummary(id);assert.equal(history().length,0);
  for(let i=0;i<52;i++)saveSummary({title:`Role ${i}`},result);
  assert.equal(history().length,50);assert.equal(history()[0].title,'Role 51');
  clearHistory();assert.equal(values.has(KEY),false);
});
test('corrupt history cannot inject scores or crash missing-skill rendering',()=>{
  const values=memory();
  values.set(KEY,JSON.stringify([{id:'bad',title:'Broken',requiredMissing:'SQL'}]));
  assert.deepEqual(history(),[]);assert.match(historyNotice(),/invalid/);
  values.set(KEY,'{bad JSON');assert.deepEqual(history(),[]);assert.match(historyNotice(),/could not be read/);
  values.set(KEY,JSON.stringify([{...result,id:'bad',title:'Broken',score:'<img src=x>'}]));
  assert.deepEqual(history(),[]);
});
test('blocked or full storage returns useful errors and cannot claim a save',()=>{
  memory();globalThis.localStorage.setItem=()=>{throw new Error('QuotaExceededError');};
  assert.throws(()=>saveSummary({title:'Backend'},result),/full or blocked/);
  assert.equal(history().length,0);
  globalThis.localStorage.getItem=()=>{throw new Error('SecurityError');};
  assert.deepEqual(history(),[]);assert.match(historyNotice(),/blocked/);
});
