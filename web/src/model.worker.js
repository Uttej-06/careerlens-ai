import { env, pipeline } from '@huggingface/transformers';
import { MODEL, semanticEvidence } from './engine.js';

env.allowLocalModels = false;
env.useBrowserCache = true;
env.backends.onnx.wasm.numThreads = 1;
let extractor;

self.onmessage = async ({data}) => {
  const {id,resumeChunks,jobChunks} = data;
  const send=(type,extra={})=>self.postMessage({id,type,...extra});
  try {
    if(!extractor) {
      send('status',{message:'Downloading the pretrained model. First use needs a model download; later visits can use the browser cache.'});
      extractor=await pipeline('feature-extraction',MODEL.id,{
        revision:MODEL.revision,device:'wasm',dtype:MODEL.dtype,
        progress_callback:p=>{
          if(p.status==='progress') send('status',{message:`Loading ${p.file}: ${Math.round(p.progress||0)}%`});
        },
      });
    }
    send('loaded',{model:MODEL});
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
    send('error',{message:`Model inference failed: ${String(error.message).slice(0,350)}. Check your connection and browser, then retry. No model score was fabricated.`});
  }
};
