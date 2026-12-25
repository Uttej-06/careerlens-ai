// Reproducible public assets: upstream weights are downloaded at build time,
// verified, and served by Pages. No visitor depends on a model-host/CDN request.
import { mkdirSync, readFileSync, existsSync, copyFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';

const root=fileURLToPath(new URL('../',import.meta.url));
const revision='751bff37182d3f1213fa05d7196b954e230abad9';
const target=resolve(root,'public/models',revision,'Xenova/all-MiniLM-L6-v2');
const files={
  'config.json':'72147e4ff4426ebedbfa2146c4a0999def51a313',
  'tokenizer.json':'c17ed520ed8438736732a54957a69306b8822215',
  'tokenizer_config.json':'37fca74771bc76a8e01178ce3a6055a0995f8093',
  'special_tokens_map.json':'a8b3208c2884c4efb86e49300fdd3dc877220cdf',
  'README.md':'980ba38150c4c24f9858f3b585a1113ab01f47a2',
  'onnx/model_quantized.onnx':'afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1',
};
function digest(file,expected){
  const bytes=readFileSync(file);
  return expected.length===64?createHash('sha256').update(bytes).digest('hex'):
    createHash('sha1').update(`blob ${bytes.length}\0`).update(bytes).digest('hex');
}
for(const [name,expected] of Object.entries(files)){
  const dest=resolve(target,name);mkdirSync(dirname(dest),{recursive:true});
  if(!existsSync(dest)||digest(dest,expected)!==expected){
    console.log(`Downloading pinned model asset: ${name}`);
    const url=`https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/${revision}/${name}`;
    if(process.platform==='win32'){
      execFileSync('powershell.exe',['-NoProfile','-NonInteractive','-Command',
        "$ErrorActionPreference='Stop'; Invoke-WebRequest -UseBasicParsing -TimeoutSec 180 -Uri $env:CAREERLENS_ASSET_URL -OutFile $env:CAREERLENS_ASSET_PATH"],
        {stdio:'inherit',env:{...process.env,CAREERLENS_ASSET_URL:url,CAREERLENS_ASSET_PATH:dest}});
    }else{
      execFileSync('curl',['--fail','--location','--retry','3','--max-time','180','--silent','--show-error',url,'--output',dest],{stdio:'inherit'});
    }
  }
  if(digest(dest,expected)!==expected)throw new Error(`Upstream checksum mismatch: ${name}`);
}
copyFileSync(resolve(root,'model-license.txt'),resolve(target,'LICENSE.txt'));
const ort=JSON.parse(readFileSync(resolve(root,'node_modules/onnxruntime-web/package.json'),'utf8'));
const runtime=resolve(root,'public/runtime',ort.version);mkdirSync(runtime,{recursive:true});
for(const name of ['ort-wasm-simd-threaded.mjs','ort-wasm-simd-threaded.wasm']){
  copyFileSync(resolve(root,'node_modules/onnxruntime-web/dist',name),resolve(runtime,name));
}
copyFileSync(resolve(root,'runtime-license.txt'),resolve(runtime,'LICENSE.txt'));
copyFileSync(resolve(root,'runtime-notices.txt'),resolve(runtime,'ThirdPartyNotices.txt'));
console.log('Verified model and WASM assets ready for same-origin hosting.');
