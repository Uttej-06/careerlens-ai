import { chunks } from './engine.js';

let worker;
let pending=null;
export function cancelInference() {
  worker?.terminate();worker=null;
  if(pending){const task=pending;pending=null;clearTimeout(task.timer);task.onStatus('Analysis cancelled. Load MiniLM again when ready.','idle');task.reject(new Error('Model analysis cancelled.'));}
}
function request(payload,onStatus=()=>{}) {
  if(pending)throw new Error('An analysis is already running.');
  if(!globalThis.Worker||!globalThis.WebAssembly)throw new Error('MiniLM needs Web Workers and WebAssembly. Use a current browser or choose Rules only.');
  onStatus('Preparing MiniLM. Model files load from this website.','loading');
  worker ||= new Worker(new URL('./model.worker.js',import.meta.url),{type:'module'});
  return new Promise((resolve,reject)=>{
    const id=crypto.randomUUID();
    const fail=message=>{
      if(pending?.id!==id)return;
      clearTimeout(pending.timer);pending=null;worker?.terminate();worker=null;
      onStatus(message,'error');reject(new Error(message));
    };
    pending={id,reject,onStatus,timer:setTimeout(()=>fail('MiniLM exceeded four minutes. Check your connection, then Retry model loading. Rules-only analysis is also available.'),240000)};
    worker.onmessage=({data})=>{
      if(data.id!==pending?.id)return;
      if(data.type==='status')onStatus(data.message);
      if(data.type==='loaded')onStatus('MiniLM loaded. Running local inference…','ready');
      if(data.type==='error'){fail(data.message);return;}
      if(data.type==='result') {
        clearTimeout(pending.timer);pending=null;
        onStatus('MiniLM is loaded and ready for local analysis.','ready');resolve(data);
      }
    };
    worker.onerror=()=>fail('The model worker could not start. Reload this page in a current browser, then Retry model loading.');
    worker.postMessage({id,...payload});
  });
}
export function loadModel(onStatus){return request({loadOnly:true},onStatus);}
export function infer(resume,job,onStatus) {
  const resumeChunks=chunks(resume.technical), jobChunks=chunks(job.text);
  if(!resumeChunks.length||!jobChunks.length)throw new Error('Add descriptive resume evidence and job requirements for semantic comparison.');
  return request({resumeChunks,jobChunks},onStatus);
}
