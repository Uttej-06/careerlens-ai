import { catalog,WEIGHTS } from './engine.js';
const KEY='careerlens-summary-history-v2';
const skillList=value=>Array.isArray(value)&&value.length<=Object.keys(catalog).length&&value.every(skill=>typeof skill==='string'&&Object.hasOwn(catalog,skill));
function valid(row){return row&&typeof row.id==='string'&&/^[\w-]{1,80}$/.test(row.id)&&typeof row.title==='string'&&row.title.trim().length>0&&row.title.length<=120&&(row.score===null||(Number.isFinite(row.score)&&row.score>=0&&row.score<=100))&&typeof row.createdAt==='string'&&Number.isFinite(Date.parse(row.createdAt))&&typeof row.modelUsed==='boolean'&&typeof row.version==='string'&&row.version.length<=80&&skillList(row.requiredMissing)&&skillList(row.preferredMissing);}
function read(){
  try{
    const raw=localStorage.getItem(KEY)||'[]';
    if(raw.length>250000)throw new Error('History is too large');
    const parsed=JSON.parse(raw);
    if(!Array.isArray(parsed))throw new Error('History format is invalid');
    const rows=parsed.filter(valid).slice(0,50).map(row=>({id:row.id,title:row.title,score:row.score,createdAt:row.createdAt,modelUsed:row.modelUsed,version:row.version,requiredMissing:[...new Set(row.requiredMissing)],preferredMissing:[...new Set(row.preferredMissing)],components:Object.fromEntries(Object.keys(WEIGHTS).map(key=>[key,Number.isFinite(row.components?.[key])&&row.components[key]>=0&&row.components[key]<=1?row.components[key]:null]))}));
    return {rows,issue:rows.length!==parsed.length?'Some saved summaries are invalid or exceed the 50-record limit and were not displayed. Delete saved summaries to reset this browser history.':''};
  }catch{return {rows:[],issue:'Saved history could not be read. Browser storage may be blocked or contain invalid data. You can still analyze and download reports.'};}
}
export function history(){return read().rows;}
export function historyNotice(){return read().issue;}
function store(rows){try{localStorage.setItem(KEY,JSON.stringify(rows));}catch{throw new Error('Could not save history. Browser storage may be full or blocked. Download your PDF report instead.');}}
export function saveSummary(job,result) {
  const entry={id:crypto.randomUUID(),title:job.title,score:result.score,createdAt:result.createdAt,modelUsed:result.modelUsed,version:result.version,requiredMissing:result.requiredMissing,preferredMissing:result.preferredMissing,components:result.components};
  if(!valid(entry))throw new Error('Analyze a valid job before saving a summary.');
  const rows=[entry,...history()].slice(0,50);
  store(rows);return entry.id;
}
export function deleteSummary(id) {store(history().filter(r=>r.id!==id));}
export function clearHistory() {try{localStorage.removeItem(KEY);}catch{throw new Error('Could not delete history because browser storage is blocked. Check this site’s storage permissions.');}}
