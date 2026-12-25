import { chunks } from './engine.js';

let worker;
let pending=null;
export function cancelInference() {
  worker?.terminate();worker=null;
  if(pending){clearTimeout(pending.timer);pending.reject(new Error('Model analysis cancelled.'));pending=null;}
}
export function infer(resume,job,onStatus) {
  if(pending)throw new Error('An analysis is already running.');
  const resumeChunks=chunks(resume.technical), jobChunks=chunks(job.text);
  if(!resumeChunks.length||!jobChunks.length)throw new Error('Add descriptive resume evidence and job requirements for semantic comparison.');
  worker ||= new Worker(new URL('./model.worker.js',import.meta.url),{type:'module'});
  return new Promise((resolve,reject)=>{
    const id=crypto.randomUUID();
    pending={id,reject,timer:setTimeout(()=>{worker?.terminate();worker=null;pending=null;reject(new Error('Model download or inference exceeded four minutes. Try again on a faster connection or use an explicitly labeled rules-only analysis.'));},240000)};
    worker.onmessage=({data})=>{
      if(data.id!==pending?.id)return;
      if(data.type==='status')onStatus(data.message,false);
      if(data.type==='loaded')onStatus('MiniLM model loaded. Running local inference…',true);
      if(data.type==='result'||data.type==='error') {
        clearTimeout(pending.timer);pending=null;
        if(data.type==='error')reject(new Error(data.message));else resolve(data);
      }
    };
    worker.onerror=()=>{clearTimeout(pending?.timer);pending=null;worker?.terminate();worker=null;reject(new Error('The model worker could not start. Try a current Chrome, Edge, or Firefox browser.'));};
    worker.postMessage({id,resumeChunks,jobChunks});
  });
}
