import * as pdfjs from 'pdfjs-dist';
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
import mammoth from 'mammoth';
import JSZip from 'jszip';
import { validateText } from './engine.js';

pdfjs.GlobalWorkerOptions.workerSrc=workerUrl;
export async function extractFile(file,{signal}={}) {
  const active=()=>{if(signal?.aborted)throw new Error('Document reading cancelled.');};
  active();
  if(!file?.size)throw new Error('Choose a nonempty PDF, DOCX, or UTF-8 TXT file.');
  if(file.size>5*1024*1024)throw new Error('Maximum upload size is 5 MB.');
  const ext=file.name.split('.').pop().toLowerCase();
  if(!['pdf','docx','txt'].includes(ext))throw new Error('Only PDF, DOCX, and TXT are supported.');
  const bytes=new Uint8Array(await file.arrayBuffer());let text;
  active();
  try {
    if(ext==='pdf') {
      if(new TextDecoder().decode(bytes.slice(0,5))!=='%PDF-')throw new Error('The file signature is not PDF.');
      const task=pdfjs.getDocument({data:bytes,isEvalSupported:false,stopAtErrors:true});
      const abort=()=>{void task.destroy();};
      signal?.addEventListener('abort',abort,{once:true});
      const timer=setTimeout(()=>task.destroy(),30000);
      let doc;
      try {
        doc=await task.promise;
        active();
        if(doc.numPages>30)throw new Error('Maximum PDF length is 30 pages.');
        const pages=[];
        for(let n=1;n<=doc.numPages;n++) {
          const content=await (await doc.getPage(n)).getTextContent();
          active();
          let currentY=null,line='',lines=[];
          for(const item of content.items) {
            if(!('str' in item))continue;
            const y=item.transform[5];
            if(currentY!==null&&Math.abs(y-currentY)>3){lines.push(line);line='';}
            line+=`${item.str} `; currentY=y;
            if(item.hasEOL){lines.push(line);line='';currentY=null;}
          }
          if(line)lines.push(line);
          pages.push(lines.join('\n'));
          if(pages.join('\n').length>30000)throw new Error('Extracted text exceeds the 30,000 character browser limit.');
        }
        text=pages.join('\n');
      } finally {clearTimeout(timer);signal?.removeEventListener('abort',abort);await task.destroy();}
    } else if(ext==='docx') {
      if(bytes[0]!==80||bytes[1]!==75)throw new Error('The file signature is not DOCX.');
      const zip=await JSZip.loadAsync(bytes); const files=Object.values(zip.files);
      active();
      if(files.length>1000||files.reduce((s,f)=>s+(f._data?.uncompressedSize||0),0)>20*1024*1024)throw new Error('DOCX archive expands beyond the safe limit.');
      if(!zip.file('word/document.xml'))throw new Error('This archive is not a DOCX document.');
      if(files.some(f=>/vbaProject/i.test(f.name)))throw new Error('Macro-containing documents are not supported.');
      text=(await mammoth.extractRawText({arrayBuffer:bytes.buffer})).value;
    } else {
      text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
      if(/[\x01-\x08\x0b\x0c\x0e-\x1f]/.test(text))throw new Error('TXT must be plain UTF-8 text.');
    }
    active();
    if(!text?.trim())throw new Error('No readable text. Scanned PDFs require OCR; paste selectable text instead.');
    return validateText(text);
  } catch(error) {
    active();
    if(error.name==='PasswordException')throw new Error('This PDF is password protected. Upload an unlocked copy.');
    throw new Error(`Could not read this document: ${error.message}`);
  }
}
