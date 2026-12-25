import { env, pipeline } from '@huggingface/transformers';
import { MODEL, semanticEvidence } from './engine.js';

env.allowLocalModels = true;
env.allowRemoteModels = false;
// Keep this root-relative: the library's metadata lookup treats absolute HTTP
// paths as remote and would otherwise skip the tokenizer with remote disabled.
env.localModelPath = `${import.meta.env.BASE_URL}models/${MODEL.revision}/`;
env.useBrowserCache = true;
env.backends.onnx.wasm.numThreads = 1;
const runtime=new URL(`${import.meta.env.BASE_URL}runtime/${__ORT_VERSION__}/`,self.location.origin).href;
env.backends.onnx.wasm.wasmPaths={mjs:`${runtime}ort-wasm-simd-threaded.mjs`,wasm:`${runtime}ort-wasm-simd-threaded.wasm`};
let extractor;

self.onmessage = async ({data}) => {
  const {id,resumeChunks,jobChunks} = data;
  const send=(type,extra={})=>self.postMessage({id,type,...extra});
  try {
    if(!extractor) {
      send('status',{message:'Loading MiniLM from this website (about 38 MB including its runtime). First use takes longer; keep this tab open.'});
      extractor=await pipeline('feature-extraction',MODEL.id,{
        revision:MODEL.revision,device:'wasm',dtype:MODEL.dtype,
        // The 4.3.2 progress callback issues an additional metadata GET when
        // a compressed response has no Content-Length. Concurrent ONNX GETs
        // can fail in Chrome's HTTP cache. Keep stage-based loading status
        // and consume each model response once, without that optional callback.
      });
      // "Loaded" means a real 384D embedding worked, not only a downloaded file.
      const probe=await extractor('Technical resume analysis.',{pooling:'mean',normalize:true});
      const vector=probe.tolist()[0];
      if(vector?.length!==MODEL.dimensions||vector.some(n=>!Number.isFinite(n)))throw new Error('Model readiness check returned invalid embeddings.');
    }
    send('loaded',{model:MODEL});
    if(data.loadOnly){send('result',{model:MODEL});return;}
    const texts=[...resumeChunks,...jobChunks],vectors=[];
    for(let offset=0;offset<texts.length;offset+=8) {
      send('status',{message:`Model inference: passages ${offset+1}–${Math.min(offset+8,texts.length)} of ${texts.length}`});
      const output=await extractor(texts.slice(offset,offset+8),{pooling:'mean',normalize:true});
      vectors.push(...output.tolist());
    }
    const result=semanticEvidence(resumeChunks,jobChunks,vectors);
    send('result',{result,model:MODEL,passages:{resume:resumeChunks.length,job:jobChunks.length}});
  } catch(error) {
    extractor=undefined;
    send('error',{message:`MiniLM could not load or run: ${String(error.message).slice(0,250)}. Retry loading the model; check that this site is allowed to download files and use WebAssembly. You can still choose Rules only explicitly.`});
  }
};
