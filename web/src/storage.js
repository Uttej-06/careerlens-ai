const KEY='careerlens-summary-history-v2';
export function history() {
  try {const parsed=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(parsed)?parsed.filter(r=>r&&typeof r.id==='string'&&typeof r.title==='string'):[];}
  catch {return [];}
}
export function saveSummary(job,result) {
  const entry={id:crypto.randomUUID(),title:job.title,score:result.score,createdAt:result.createdAt,modelUsed:result.modelUsed,version:result.version,requiredMissing:result.requiredMissing,preferredMissing:result.preferredMissing,components:result.components};
  const rows=[entry,...history()].slice(0,50);
  localStorage.setItem(KEY,JSON.stringify(rows));return entry.id;
}
export function deleteSummary(id) {localStorage.setItem(KEY,JSON.stringify(history().filter(r=>r.id!==id)));}
export function clearHistory() {localStorage.removeItem(KEY);}
