import { jsPDF } from 'jspdf';
import { roadmap, gapsFor } from './engine.js';

export function downloadReport(resume,review,job,result) {
  const doc=new jsPDF();let y=22;
  function write(text,size=11,color=[39,56,73]) {
    doc.setFontSize(size);doc.setTextColor(...color);
    const safe=String(text).replace(/[^\x20-\x7E\n]/g,' ');
    for(const line of doc.splitTextToSize(safe,172)) {
      if(y>270){doc.addPage();y=22;}
      doc.text(line,19,y);y+=size*.5+2;
    }
    y+=3;
  }
  write('CareerLens AI',24,[35,107,88]);write('Personal preparation report | Project by Uttej',10);
  write(`Analysis: ${result.createdAt} | Role: ${job.title}`);
  write(`${review.passed} of ${review.total} basic resume checks passed. This is not an overall resume quality rating.`);
  write(`Compatibility: ${result.score??'Unavailable'} / 100`,18);
  write(result.modelUsed?'Pretrained MiniLM inference completed in the browser.':'Rules-only analysis. The model was not used.');
  write('Compatibility is an evidence score, not hiring probability. Missing evidence does not prove missing ability.');
  write('Score breakdown',15);
  for(const [key,value] of Object.entries(result.components))write(`${key}: ${value===null?'N/A':(value*100).toFixed(1)+'%'} | effective weight ${(result.effective[key]*100).toFixed(1)}%`);
  write('Formula: 100 x sum(component x effective weight). Missing components are excluded.');
  write('Required skills matched: '+(result.requiredMatched.join(', ')||'None'));
  write('Required evidence missing: '+(result.requiredMissing.join(', ')||'None'));
  write('Preferred evidence missing: '+(result.preferredMissing.join(', ')||'None'));
  write('Resume improvements',15);
  review.checks.filter(c=>!c.passed).forEach(c=>write(c.suggestion));
  if(review.passed===review.total)write('Basic structure checks pass. Review depth, factual accuracy, relevance, and project quality separately.');
  write('7-day learning roadmap',15);
  roadmap(gapsFor(result,job)).forEach(day=>write(`Day ${day.day} - ${day.skill}: ${day.task}`));
  const total=doc.getNumberOfPages();for(let n=1;n<=total;n++){doc.setPage(n);doc.setFontSize(8);doc.setTextColor(105);doc.text(`CareerLens AI | Candidate identity/contact omitted | ${n}/${total}`,19,286);}
  doc.save('careerlens-analysis.pdf');
}
