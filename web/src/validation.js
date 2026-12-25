import { parseJob,validateText } from './engine.js';

export function jobFromForm(description,title){
  const name=validateText(title,'Job title',120);
  const text=validateText(description,'Job description',18000);
  if((text.match(/\p{L}+/gu)||[]).length<2)throw new Error('Fill the job description with responsibilities or required skills before analyzing.');
  return parseJob(text,name);
}
const identity=job=>`${job.title.trim().toLowerCase()}\n${job.text.trim().replace(/\s+/g,' ').toLowerCase()}`;
export function addComparison(jobs,description,title){
  const job=jobFromForm(description,title);
  if(jobs.length>=5)throw new Error('Compare at most five jobs. Remove a listed role first.');
  if(jobs.some(item=>identity(item)===identity(job)))throw new Error('This role and description are already in the comparison list.');
  return [...jobs,job];
}
export function validateComparison(jobs,draft){
  if(draft.title.trim()||draft.text.trim())throw new Error('Finish the draft and choose Add role, or Clear draft, before comparing.');
  if(jobs.length<2)throw new Error('Fill in a title and job description and add at least two roles before comparing.');
  if(jobs.length>5)throw new Error('Compare at most five jobs.');
  jobs.forEach(job=>jobFromForm(job.text,job.title));
}
export function rankComparisons(rows){
  const sorted=[...rows].sort((a,b)=>(b.result.score??-1)-(a.result.score??-1));
  return sorted.map(row=>({...row,rank:row.result.score===null?null:1+sorted.filter(other=>other.result.score!==null&&other.result.score>row.result.score).length}));
}
export function comparisonSummary(rows){
  const leaders=rows.filter(row=>row.rank===1);
  if(!leaders.length)return 'No comparable scores are available. Add specific requirements or adjust the scoring weights.';
  if(leaders.length>1)return `Equal highest evidence scores: ${leaders.map(row=>row.job.title).join(', ')}. The score does not distinguish these roles.`;
  return `Highest evidence compatibility: ${leaders[0].job.title}. Inspect required and project coverage before prioritizing an application.`;
}
