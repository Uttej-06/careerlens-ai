import catalog from '../../data/skills_taxonomy.json' with { type: 'json' };

export { catalog };
export const VERSION = '2.2.0-browser';
export const WEIGHTS = { required: .4, preferred: .15, semantic: .2, projects: .15, education: .1 };
export const MODEL = { id: 'Xenova/all-MiniLM-L6-v2', revision: '751bff37182d3f1213fa05d7196b954e230abad9', dimensions: 384, dtype: 'q8' };
const escapeRE = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const patterns = Object.entries(catalog).map(([skill, meta]) => [skill, new RegExp(`(?<![\\w+#])(?:${[skill,...meta.aliases].map(escapeRE).join('|')})(?![\\w+#])`, 'ig')]);
export const ACTION = /\b(built|developed|designed|implemented|analyzed|automated|created|tested|reduced|improved|led|deployed|optimized)\b/i;
const HEADINGS = {
  education:['education','academic qualifications','academic background','educational qualifications','education and qualifications'],
  skills:['skills','technical skills','technologies','technical expertise','programming languages','technical proficiency','technical competencies','skills and technologies','skills & technologies','relevant coursework'],
  projects:['projects','academic projects','personal projects','selected projects','project experience','technical projects','projects and achievements','projects & achievements'],
  experience:['experience','work experience','professional experience','internship','internships','internship experience','employment history','professional experience and internships'],
  certifications:['certifications','certificates','courses','certifications and training','certifications & training'],
  achievements:['achievements','awards','accomplishments'],
  summary:['summary','profile','objective','professional summary'],
  personal:['personal information','personal details','contact','references'],
};

export function validateText(text, label='Resume', max=30000) {
  const clean = (typeof text==='string'?text:'').replace(/\0/g,'').trim();
  if (!/\p{L}/u.test(clean)) throw new Error(`${label} is empty or has no readable words. Enter selectable text.`);
  if (clean.length > max) throw new Error(`${label} exceeds ${max.toLocaleString()} characters. Shorten it to fit the browser's resource budget.`);
  return clean;
}

export function sections(text) {
  const out={header:[]}; let current='header';
  for (const original of text.split(/\r?\n/)) {
    const line=original.trim(), match=line.replace(/^[#\s•▪]+/, '').match(/^([^:]+)(?::\s*(.*))?$/);
    const name=(match?.[1] || '').replace(/\s*[|\-–—:]+$/,'').trim().toLowerCase();
    const key=Object.keys(HEADINGS).find(k=>HEADINGS[k].includes(name));
    if (key) { current=key; out[current] ||= []; if (match[2]) out[current].push(match[2]); }
    else (out[current] ||= []).push(line);
  }
  return Object.fromEntries(Object.entries(out).map(([k,v])=>[k,v.join('\n').trim()]));
}

export function extractSkills(text) {
  const out={};
  for (const line of text.split('\n')) for (const [skill,pattern] of patterns) {
    pattern.lastIndex=0;
    for (const match of line.matchAll(pattern)) {
      const prefix=line.slice(Math.max(0,match.index-120),match.index)
        .split(/\b(?:but|however)\b/i).at(-1)
        .replace(/\b(?:machine|deep|reinforcement)\s+learning\b/gi,'')
        .replace(/\bnot\s+only\b/gi,'');
      if (/\b(no|not|without|lack|learning|plan to learn)\b[^.;:]*$/i.test(prefix)) continue;
      (out[skill] ||= []);
      if (!out[skill].includes(line.trim())) out[skill].push(line.trim());
      break;
    }
  }
  return out;
}

export function degrees(text) {
  return [['diploma',/\bdiploma\b/i],['bachelor',/\b(b\.?\s?tech|b\.?\s?e\.?|b\.?sc|bca|bachelor(?:'s)?)\b/i],['master',/\b(m\.?\s?tech|m\.?sc|mca|master(?:'s)?)\b/i],['doctorate',/\b(ph\.?d|doctorate)\b/i]].filter(([,rx])=>rx.test(text)).map(([level])=>level);
}

export function sanitizeEvidence(text) {
  return text.split('\n').filter(line => !/\b(age|gender|sex|religion|caste|nationality|marital status|date of birth|address|phone|email)\s*:/i.test(line))
    .map(line => line.replace(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/g,'[contact removed]').replace(/https?:\/\/\S+/g,'[link removed]').replace(/(?:\+?\d[\d ()-]{8,}\d)/g,'[contact removed]')).join('\n');
}

export function parseResume(input) {
  const text=validateText(input), blocks=sections(text);
  const first=(blocks.header || '').split('\n')[0];
  const name=/^[\p{L}]+(?:[ .'-]+[\p{L}]+){1,4}$/u.test(first) && !/^(curriculum vitae|software engineer)$/i.test(first) ? first : null;
  const source=Object.entries(blocks).filter(([key])=>['skills','projects','experience','certifications','achievements','summary'].includes(key));
  const headerEvidence=(blocks.header||'').split('\n').filter(line=>line!==first||!name);
  const technical=sanitizeEvidence([...headerEvidence,...source.map(([,v])=>v)].join('\n'));
  return { text, name, email:text.match(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/g)||[], sections:blocks, skills:extractSkills(technical), technical, degrees:degrees(blocks.education||''),
    projects:blocks.projects||'', experience:blocks.experience||'', education:blocks.education||'',
    phone:(blocks.header||'').match(/(?:\+?\d[\d ()-]{8,}\d)/g)||[],
    grades:(blocks.education||'').match(/(?:CGPA|GPA|percentage)\s*[:=-]?\s*\d+(?:\.\d+)?(?:\s*\/\s*\d+)?/ig)||[],
  };
}

export function reviewResume(resume) {
  const bullets=resume.text.split('\n').filter(line=>/^\s*(?:[-*•▪]|\d+[.)])\s+/.test(line));
  const normalized=bullets.map(b=>b.toLowerCase().replace(/\W+/g,' ').trim());
  const checks=[
    ['Contact information',Boolean(resume.email.length||resume.phone.length),'Add a professional contact method.'],
    ['Education',Boolean(resume.education),'Add a clear Education section with degree details.'],
    ['Technical skills',Boolean(Object.keys(resume.skills).length),'List technologies you can explain and demonstrate.'],
    ['Projects or experience',Boolean(resume.projects||resume.experience),'Add an academic project or internship; employment is optional.'],
    ['Outcome evidence',bullets.some(b=>ACTION.test(b)&&/\d|\b(tests|deployed)\b/i.test(b)),'Describe an action and an honest, verifiable result.'],
    ['Recognizable headings',['skills','education','projects','experience'].filter(k=>resume.sections[k]).length>=3,'Use recognizable Skills, Education, Projects/Experience headings.'],
    ['Concise bullets',Boolean(bullets.length)&&bullets.filter(b=>b.split(/\s+/).length<6||b.split(/\s+/).length>35).length<=bullets.length/2,'Use concise action-based bullets with context.'],
    ['Distinct statements',new Set(normalized).size===normalized.length,'Replace repeated bullets with distinct evidence.'],
    ['Readable text blocks',!resume.text.split('\n').some(l=>l.split(/\s+/).length>45),'Split long paragraphs into readable statements.'],
  ].map(([name,passed,suggestion])=>({name,passed,suggestion}));
  const weak=bullets.filter(b=>!ACTION.test(b)||b.split(/\s+/).length<6||b.split(/\s+/).length>35);
  const bulletFeedback=weak.map(text=>({text,reasons:[
    ...(!ACTION.test(text)?['Start with the action you actually took, such as Built, Tested, or Implemented.']:[]),
    ...(text.split(/\s+/).length<6?['Add the technical task and its purpose; this statement has fewer than six words.']:[]),
    ...(text.split(/\s+/).length>35?['Split this statement into shorter bullets; it has more than 35 words.']:[]),
  ]}));
  const repeated=bullets.filter((_,i)=>normalized.indexOf(normalized[i])!==i);
  const strengths=checks.filter(c=>c.passed).map(c=>c.name);
  return {checks,passed:checks.filter(c=>c.passed).length,total:checks.length,weak,bulletFeedback,repeated,strengths,bulletCount:bullets.length,words:resume.text.split(/\s+/).length};
}

export function parseJob(input,title='Target role') {
  const text=validateText(input,'Job description',18000); let mode='required'; const required=new Set(),preferred=new Set();
  for (const line of text.split(/\n|;|(?=\b(?:preferred|nice.to.have|optional|bonus|required skills|requirements|must.have|essential|mandatory)\s*:)/i)) {
    if (/\b(preferred|nice.to.have|optional|bonus)\b/i.test(line)) mode='preferred';
    else if (/\b(required|requirements|must.have|essential|mandatory)\b/i.test(line)) mode='required';
    Object.keys(extractSkills(line)).forEach(s=>(mode==='preferred'?preferred:required).add(s));
  }
  required.forEach(s=>preferred.delete(s));
  return {text,title:title.trim().slice(0,120)||'Target role',required:[...required].sort(),preferred:[...preferred].sort(),degrees:degrees(text),experience:text.split('\n').filter(l=>/\d+\s*(?:[-–]\s*\d+\s*)?\+?\s*years?\b/i.test(l))};
}

export function correctJob(job,required,preferred) {
  const clean=list=>[...new Set(list.map(s=>s.trim()).filter(Boolean))];
  required=clean(required); preferred=clean(preferred).filter(s=>!required.includes(s));
  for (const skill of [...required,...preferred]) if (!catalog[skill]) throw new Error(`Unknown catalog skill: ${skill}. Choose its canonical spelling from the catalog.`);
  return {...job,required,preferred};
}

export function chunks(text,maxWords=65) {
  const result=[];
  for (const line of sanitizeEvidence(text).split(/\n+|(?<=[.!?])\s+/).filter(s=>s.trim())) {
    const words=line.trim().split(/\s+/);
    for(let i=0;i<words.length;i+=maxWords) result.push(words.slice(i,i+maxWords).join(' '));
  }
  if (result.length>180) throw new Error('Too many passages for browser inference (maximum 180). Shorten the document; no passages were silently omitted.');
  // Preserve short skill lists such as "Docker, PostgreSQL"; omit only bare headings.
  return result.filter(s=>! /^(?:(?:required|preferred|mandatory|optional|essential)\s*)?(?:skills|requirements|qualifications)\s*:?$/i.test(s));
}

export function cosine(a,b) {
  if(a.length!==b.length||!a.length) throw new Error('Embedding dimensions do not match.');
  let dot=0,aa=0,bb=0; for(let i=0;i<a.length;i++){dot+=a[i]*b[i];aa+=a[i]*a[i];bb+=b[i]*b[i];}
  return aa&&bb ? Math.max(-1,Math.min(1,dot/Math.sqrt(aa*bb))) : 0;
}

export function semanticEvidence(resumeChunks,jobChunks,vectors) {
  if(!resumeChunks.length||!jobChunks.length)throw new Error('Both documents need passages for semantic comparison.');
  if(vectors.length!==resumeChunks.length+jobChunks.length) throw new Error('Model output count does not match the passage count.');
  if(vectors.some(v=>v.length!==MODEL.dimensions||v.some(n=>!Number.isFinite(n)))) throw new Error('Invalid model embeddings.');
  const evidence=jobChunks.map((requirement,j)=>{
    let best=-1,index=0;
    resumeChunks.forEach((_,i)=>{const sim=cosine(vectors[i],vectors[resumeChunks.length+j]);if(sim>best){best=sim;index=i;}});
    return {requirement,passage:resumeChunks[index],cosine:best};
  });
  return {score:evidence.reduce((sum,e)=>sum+Math.max(0,e.cosine),0)/evidence.length,evidence};
}

export function validateWeights(weights) {
  if(!weights||Object.keys(weights).length!==Object.keys(WEIGHTS).length||Object.keys(WEIGHTS).some(key=>!Number.isFinite(weights[key])||weights[key]<0||weights[key]>1))throw new Error('Each scoring weight must be a number between 0 and 100%.');
  if(!Object.values(weights).some(n=>n>0))throw new Error('Set at least one scoring weight above 0%.');
  return weights;
}

export function weightedScore(components,weights=WEIGHTS) {
  validateWeights(weights);
  const active=Object.keys(weights).filter(k=>components[k]!==null);
  if(Object.keys(WEIGHTS).some(key=>components[key]!==null&&(!Number.isFinite(components[key])||components[key]<0||components[key]>1)))throw new Error('Invalid component score.');
  const total=active.reduce((s,k)=>s+weights[k],0);
  const effective=Object.fromEntries(Object.keys(weights).map(k=>[k,total&&active.includes(k)?weights[k]/total:0]));
  return {score:total?Math.round(1000*Object.keys(weights).reduce((s,k)=>s+(components[k]||0)*effective[k],0))/10:null,effective};
}

export function matchResume(resume,job,semantic=null,weights=WEIGHTS) {
  const present=Object.keys(resume.skills),target=[...new Set([...job.required,...job.preferred])];
  const contextual=text=>Object.keys(extractSkills(text.split('\n').filter(l=>ACTION.test(l)&&l.split(/\s+/).length>=6).join('\n')));
  const projects=contextual(resume.projects),context=contextual(`${resume.projects}\n${resume.experience}`);
  const matched=list=>list.filter(s=>present.includes(s)),missing=list=>list.filter(s=>!present.includes(s));
  const ranks={diploma:1,bachelor:2,master:3,doctorate:4};
  const components={required:job.required.length?matched(job.required).length/job.required.length:null,preferred:job.preferred.length?matched(job.preferred).length/job.preferred.length:null,
    semantic:semantic?.score??null,projects:target.length?target.filter(s=>projects.includes(s)).length/target.length:null,
    education:job.degrees.length?Number(Math.max(0,...resume.degrees.map(d=>ranks[d]))>=Math.min(...job.degrees.map(d=>ranks[d]))):null};
  return {...weightedScore(components,weights),components,requiredMatched:matched(job.required),requiredMissing:missing(job.required),preferredMatched:matched(job.preferred),preferredMissing:missing(job.preferred),
    demonstrated:target.filter(s=>context.includes(s)),partial:matched(target).filter(s=>!context.includes(s)),evidence:resume.skills,
    semanticEvidence:semantic?.evidence||[],modelUsed:Boolean(semantic),limited:target.length<3||!job.required.length,version:VERSION,createdAt:new Date().toISOString()};
}

export function gapsFor(result,job) {
  return [['demonstrated',result.demonstrated,'Maintain'],['mentioned',result.partial,'Add evidence'],['required',result.requiredMissing,'High'],['preferred',result.preferredMissing,'Medium']].flatMap(([status,list,priority])=>list.map(skill=>({skill,status,priority,topics:catalog[skill].topics,exercise:catalog[skill].exercise,why:`${job.title} lists this as ${job.required.includes(skill)?'required':'preferred'}.`,evidence:result.evidence[skill]||[]})));
}

export function roadmap(gaps,days=7) {
  if (![7,30].includes(days)) throw new Error('Choose a 7-day or 30-day plan.');
  const rank={High:0,'Add evidence':1,Medium:2};
  const sorted=gaps.filter(g=>g.priority!=='Maintain').sort((a,b)=>rank[a.priority]-rank[b.priority]||a.skill.localeCompare(b.skill));
  if(!sorted.length)return [];
  const selected=sorted.slice(0,days);
  return Array.from({length:days},(_,i)=>{
    const gap=selected[i%selected.length],cycle=Math.floor(i/selected.length);
    const stages=[
      [`Review ${gap.topics.slice(0,2).join(', ')}. ${gap.exercise}`,'Working example and notes explaining the concepts.'],
      [`Test the ${gap.skill} example with normal, boundary, and invalid inputs.`,'Repeatable tests and a short explanation of failures fixed.'],
      [`Integrate ${gap.skill} into a small project and document its role.`,'A working integration with a README and setup instructions.'],
      [`Review tradeoffs in your ${gap.skill} solution and improve one weak area.`,'Before/after evidence and an honest resume bullet.'],
      [`Explain your ${gap.skill} work aloud and answer follow-up questions.`,'A two-minute walkthrough and a list of remaining questions.'],
    ];
    const [task,deliverable]=stages[Math.min(cycle,stages.length-1)];
    return {day:i+1,skill:gap.skill,priority:gap.priority,task,deliverable,timebox:'45–90 minutes'};
  });
}

export function projectOptions(gaps,existing='') {
  const missing=gaps.filter(g=>g.priority!=='Maintain');
  const options=[
    {title:'Campus service request API',skills:['REST APIs','Python','Flask','FastAPI','Django','Testing','Java','Spring Boot'],problem:'Let students report and track campus maintenance requests.',features:['Validated endpoints','State transitions and pagination','Integration tests and API documentation'],stack:['Python','FastAPI','SQLite']},
    {title:'Library lending analytics',skills:['SQL','SQL joins','DBMS','SQLite','PostgreSQL','MySQL','Pandas','Statistics','Excel','Power BI','Tableau'],problem:'Find overdue loans and popular categories in synthetic library records.',features:['Normalized schema','Join and aggregation queries','Data-quality checks and query plans'],stack:['SQL','Pandas','SQLite']},
    {title:'Process scheduling simulator',skills:['Operating Systems','C','C++','Linux','Algorithms'],problem:'Compare scheduling policies on reproducible synthetic workloads.',features:['FCFS and round robin','Waiting-time comparison','Boundary-case fixtures'],stack:['C++','Python']},
    {title:'Campus route explorer',skills:['Graph algorithms','Data structures','Algorithms','JavaScript','React','TypeScript'],problem:'Find accessible paths through a fictional campus graph.',features:['BFS and Dijkstra','Disconnected graph handling','Complexity analysis'],stack:['JavaScript']},
    {title:'Support ticket classifier',skills:['Machine Learning','NLP','Scikit-learn','NumPy','TensorFlow','PyTorch','R'],problem:'Route synthetic tickets into topics and evaluate classification errors.',features:['Held-out test split','TF-IDF baseline','Confusion matrix and leakage checks'],stack:['Python','Scikit-learn']},
    {title:'Reliable deployment lab',skills:['Docker','Git','CI/CD','AWS','Computer Networks','System design','Redis','Go','Node.js','MongoDB','C#','OOP','Streamlit'],problem:'Package a local service and demonstrate repeatable releases.',features:['Health checks','Automated build checks','Failure simulation and recovery'],stack:['Docker','Git']},
  ];
  return options.map(p=>({...p,targets:missing.filter(g=>p.skills.includes(g.skill)),extend:p.skills.some(s=>extractSkills(existing)[s])||existing.toLowerCase().includes(p.title.toLowerCase())})).filter(p=>p.targets.length).sort((a,b)=>b.targets.length-a.targets.length).slice(0,3);
}
