import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { extractSkills,parseResume,reviewResume,parseJob,correctJob,matchResume,weightedScore,validateWeights,cosine,semanticEvidence,chunks,roadmap,gapsFor,MODEL,WEIGHTS } from '../src/engine.js';

const resumeText=readFileSync(new URL('../../data/sample_resumes/student.txt',import.meta.url),'utf8');
const jobText=readFileSync(new URL('../../data/sample_jobs/backend.txt',import.meta.url),'utf8');
const resume=parseResume(resumeText),job=parseJob(jobText,'Backend Developer Intern');

test('exact aliases, boundaries, duplicates and negation',()=>{
  assert.deepEqual(Object.keys(extractSkills('JavaScript, C++, C#, Python3, postgres, RESTful APIs')).sort(),['JavaScript','C++','C#','Python','PostgreSQL','REST APIs'].sort());
  assert.deepEqual(extractSkills('No experience with Docker\nLearning Java\nPlan to learn Python'),{});
  assert.deepEqual(Object.keys(extractSkills('Python Python\npython3')),['Python']);
});
test('learning field names do not negate adjacent technologies or affirmative clauses',()=>{
  assert.deepEqual(Object.keys(extractSkills('Machine Learning, Python, SQL, PyTorch')).sort(),['Machine Learning','Python','SQL','PyTorch'].sort());
  assert.ok(extractSkills('Deep learning with Python and PyTorch').Python);
  assert.deepEqual(Object.keys(extractSkills('No Docker, but Python and SQL')).sort(),['Python','SQL']);
  assert.deepEqual(Object.keys(extractSkills('Not only Python but SQL')).sort(),['Python','SQL']);
  assert.deepEqual(extractSkills('Currently learning Python\nNo experience with Docker'),{});
});
test('review is a nine-check checklist, not a model rating',()=>{
  const review=reviewResume(resume);assert.equal(review.passed,9);assert.equal(review.total,9);
  assert.equal(resume.name,'Alex Example');assert.equal(resume.education.includes('B.Tech'),true);
  assert.deepEqual(resume.degrees,['bachelor']);
});
test('jobs split required/preferred and allow canonical corrections',()=>{
  assert.deepEqual(job.preferred,['Docker','PostgreSQL']);
  const corrected=correctJob(job,['Python'],['Python','SQL']);assert.deepEqual(corrected.preferred,['SQL']);
  assert.throws(()=>correctJob(job,['invented'],[]),/Unknown catalog/);
  assert.throws(()=>parseJob(' '),/empty/);
});
test('known weighted example and unavailable normalization',()=>{
  assert.equal(weightedScore({required:.75,preferred:.5,semantic:.6,projects:.5,education:1}).score,67);
  assert.equal(weightedScore({required:1,preferred:null,semantic:.5,projects:0,education:null}).score,66.7);
  assert.equal(weightedScore(Object.fromEntries(Object.keys(WEIGHTS).map(k=>[k,null]))).score,null);
  assert.throws(()=>weightedScore({required:1},Object.fromEntries(Object.keys(WEIGHTS).map(k=>[k,0]))));
});
test('no manufactured model score in rules-only mode',()=>{
  const result=matchResume(resume,job);
  assert.equal(result.modelUsed,false);assert.equal(result.components.semantic,null);
  assert.deepEqual(result.requiredMissing,['REST APIs']);assert.equal(result.components.required,.8);
  assert.deepEqual(result.partial,['Testing']);assert.equal(result.effective.semantic,0);
});
test('demographic and contact changes do not alter technical evidence',()=>{
  const changed=parseResume(resumeText.replace('Alex Example','Java Python').replace('Example Institute of Technology','Docker University').replace('8.4/10','5.1/10')+'\nPersonal details\nGender: female\nAge: 51');
  assert.equal(matchResume(changed,job).score,matchResume(resume,job).score);
  assert.equal(changed.technical.includes('alex@example.com'),false);
});
test('valid 384 dimensional embeddings drive actual semantic score',()=>{
  const vector=Array.from({length:MODEL.dimensions},(_,i)=>i===0?1:0);
  const opposite=vector.map(x=>-x);
  assert.equal(cosine(vector,vector),1);assert.equal(cosine(vector,opposite),-1);
  const semantic=semanticEvidence(['Built an API'],['Develop HTTP endpoints'],[vector,vector]);
  assert.equal(semantic.score,1);assert.equal(semantic.evidence[0].passage,'Built an API');
  assert.equal(matchResume(resume,job,semantic).modelUsed,true);
  assert.equal(semanticEvidence(['Built an API'],['Requirement'],[vector,opposite]).score,0);
  assert.throws(()=>semanticEvidence(['a'],['b'],[[1],[1]]),/Invalid model/);
});
test('passage splitting covers the full text without silent tail truncation',()=>{
  const text=Array.from({length:200},(_,i)=>`word${i}`).join(' ');const parts=chunks(text);
  assert.ok(parts.length>1);assert.ok(parts.at(-1).includes('word199'));
  assert.throws(()=>chunks(Array(181).fill('A sufficiently long distinct sentence').join('\n')),/Too many passages/);
  assert.ok(chunks('Preferred skills:\nDocker, PostgreSQL').includes('Docker, PostgreSQL'));
});
test('roadmaps are grounded and ordered by evidence priority',()=>{
  const gaps=gapsFor(matchResume(resume,job),job);
  for(const days of [7,30]){const plan=roadmap(gaps,days);assert.equal(plan.length,days);assert.equal(plan[0].skill,'REST APIs');assert.ok(plan.every(d=>gaps.some(g=>g.skill===d.skill&&g.priority!=='Maintain')));}
  assert.deepEqual(roadmap([]),[]);
});
test('sparse text does not get a perfect checklist and unknown jobs yield no score',()=>{
  const sparse=parseResume(readFileSync(new URL('../../data/sample_resumes/sparse.txt',import.meta.url),'utf8'));
  assert.ok(reviewResume(sparse).passed<9);
  assert.equal(matchResume(resume,parseJob('Enthusiastic team player wanted')).score,null);
});

test('common resume headings and introductory technical evidence survive parsing',()=>{
  const parsed=parseResume('Taylor Example\ntaylor@example.test\nBuilt Python services with SQL and integration tests.\nEDUCATIONAL QUALIFICATIONS:\nB.Tech Computer Science\nTECHNICAL PROFICIENCY\nPython, SQL\nPROJECT EXPERIENCE\n- Implemented a Python API with SQL queries and documented tests.\nINTERNSHIP EXPERIENCE\n- Tested SQL queries for a student records service.');
  assert.ok(parsed.technical.includes('Built Python services'));
  assert.ok(parsed.projects.includes('Implemented'));
  assert.ok(parsed.experience.includes('Tested'));
  assert.deepEqual(parsed.degrees,['bachelor']);
  assert.ok(!parsed.technical.includes('taylor@example.test'));
  const unheaded=parseResume('Built Python services with SQL and documented boundary tests.');
  assert.ok(unheaded.technical.includes('Built Python services'));
  assert.ok(unheaded.skills.Python);
});

test('inline required and preferred clauses stay separate',()=>{
  const inline=parseJob('Required skills: Python, SQL; Preferred: Docker, PostgreSQL');
  assert.deepEqual(inline.required,['Python','SQL']);
  assert.deepEqual(inline.preferred,['Docker','PostgreSQL']);
});

test('bullet feedback identifies concrete edits and repeated statements',()=>{
  const result=reviewResume(parseResume('Taylor Example\nProjects\n- Used Python\n- Used Python\n- Built a Python service with SQL and documented tests.'));
  assert.equal(result.bulletCount,3);
  assert.equal(result.repeated.length,1);
  assert.equal(result.bulletFeedback.length,2);
  assert.ok(result.bulletFeedback[0].reasons.some(r=>r.includes('technical task')));
  assert.equal(result.checks.find(c=>c.name==='Distinct statements').passed,false);
});

test('invalid numeric weights cannot be normalized into a plausible score',()=>{
  for(const value of [-.1,1.1,NaN,Infinity,undefined])assert.throws(()=>validateWeights({...WEIGHTS,required:value}),/between 0 and 100/);
  assert.throws(()=>validateWeights(Object.fromEntries(Object.keys(WEIGHTS).map(k=>[k,0]))),/at least one/);
  assert.throws(()=>weightedScore({required:1}),/component/);
  assert.doesNotThrow(()=>validateWeights({...WEIGHTS,required:.125}));
});
test('longer roadmap revisits the gap through testing and integration',()=>{
  const gaps=gapsFor(matchResume(resume,job),job),plan=roadmap(gaps,30);
  const tasks=plan.filter(day=>day.skill==='REST APIs').map(day=>day.task);
  assert.ok(new Set(tasks).size>=3);
  assert.ok(tasks.some(task=>task.includes('boundary')));
  assert.ok(tasks.some(task=>task.includes('Integrate')));
});
