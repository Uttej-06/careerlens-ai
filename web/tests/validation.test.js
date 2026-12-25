import test from 'node:test';
import assert from 'node:assert/strict';
import {jobFromForm,addComparison,validateComparison,rankComparisons,comparisonSummary} from '../src/validation.js';

test('both job fields are required; punctuation, numbers and a single word are rejected',()=>{
  for(const title of ['', '  ', '123', null])assert.throws(()=>jobFromForm('Required: Python',title),/Job title/);
  for(const text of ['', '  ', '!!!', '123', null, 'Python'])assert.throws(()=>jobFromForm(text,'Backend Intern'));
  assert.equal(jobFromForm('Required: Python, SQL',' Backend Intern ').title,'Backend Intern');
  assert.throws(()=>jobFromForm('Required: Python','x'.repeat(121)),/exceeds/);
});
test('comparison needs two complete roles and no unfinished draft',()=>{
  const one=jobFromForm('Required: Python','Python Intern'),two=jobFromForm('Required: SQL','SQL Intern');
  for(const rows of [[],[one]])assert.throws(()=>validateComparison(rows,{title:'',text:''}),/at least two/);
  assert.throws(()=>validateComparison([one,two],{title:'New role',text:''}),/draft/);
  assert.throws(()=>validateComparison([one,two],{title:'',text:'Required: Java'}),/draft/);
  assert.doesNotThrow(()=>validateComparison([one,two],{title:'',text:''}));
});
test('duplicate roles and sixth role cannot be added',()=>{
  const rows=addComparison([],'Required: Python','Python Intern');
  assert.throws(()=>addComparison(rows,'  required:   PYTHON ','python intern'),/already/);
  const five=Array.from({length:5},(_,i)=>jobFromForm('Required: Python',`Role ${i}`));
  assert.throws(()=>addComparison(five,'Required: Java','Role six'),/five/);
});
test('unavailable comparisons have no winner and equal scores share priority',()=>{
  const row=(title,score)=>({job:{title},result:{score}});
  const ranked=rankComparisons([row('Unknown',null),row('Role A',70),row('Role B',70),row('Role C',20)]);
  assert.deepEqual(ranked.map(r=>r.rank),[1,1,3,null]);
  assert.match(comparisonSummary(ranked),/Equal highest.*Role A, Role B/);
  assert.match(comparisonSummary(rankComparisons([row('A',null),row('B',null)])),/No comparable scores/);
});
