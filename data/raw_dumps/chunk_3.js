const person = JSON.parse(document.getElementById('actor').textContent);
const tracking = (() => {
  const prefix = 'ipas-events-v2:'+encodeURIComponent(person.id)+':';
  const fallback = new Map();
  let baseline, running, timer, lastTime=0, failed=false;
  const duration=5400000;
  const timestamp=()=>lastTime=Math.max(Date.now(),lastTime+1);
  function enqueue(event) {
    const key=prefix+[event.id,event.op,event.qid||''].join(':');
    const raw=JSON.stringify({...event,nonce:crypto.randomUUID()});
    try{localStorage.setItem(key,raw);fallback.delete(key)}catch{fallback.set(key,raw)}
  }
  function pending() {
    const all=new Map();
    try{for(const k of Object.keys(localStorage))if(k.startsWith(prefix))all.set(k,localStorage.getItem(k))}catch{}
    for(const [k,v] of fallback)all.set(k,v);
    return [...all].filter(([,raw])=>raw).map(([key,raw])=>({key,raw,event:JSON.parse(raw)}))
      .sort((a,b)=>a.event.at-b.event.at||Number(a.event.op==='finish')-Number(b.event.op==='finish'));
  }
  function status() {
    const count=pending().length;
    return count?(failed?'尚有 '+count+' 筆變更待同步':'正在同步 '+count+' 筆變更'):'作答紀錄已同步';
  }
  function updateIndicator() {
    const node=document.getElementById('sync-status');
    if(node)node.textContent=status();
  }
  function flush() {
    if(running)return running;
    running=(async()=>{
      let batch;
      while((batch=pending().slice(0,10)).length) {
        const response=await fetch('/api/events',{method:'POST',headers:{'Content-Type':'application/json','X-Quiz-Actor':person.id},body:JSON.stringify(batch.map(x=>x.event))});
        if(!response.ok)throw Error('sync');
        const receipt=await response.json();
        if(receipt.saved!==batch.length)throw Error('receipt');
        for(const {key,raw} of batch) {
          try{if(localStorage.getItem(key)===raw)localStorage.removeItem(key)}catch{}
          if(fallback.get(key)===raw)fallback.delete(key);
        }
      }
      failed=false;
      return true;
    })().catch(()=>{failed=true;return false}).finally(()=>{running=null;updateIndicator()});
    return running;
  }
  function schedule() {
    updateIndicator();clearTimeout(timer);timer=setTimeout(flush,450);
  }
  function parts(st) {
    const entries=Object.entries(st.exams).map(([slot,part])=>[classicBank?'exam'+slot:slot,part]);
    entries.push([calcKind,st.calc]);
    return entries;
  }
  function capture(st, importing=false) {
    const before=baseline||{};
    let changed=false;
    for(const [kind,part] of parts(st)) {
      const calc=isCalcRecord(kind);
      const populated=calc?(Object.values(part.notes).some(Boolean)||Object.values(part.status).some(Boolean)):!!part.deadline;
      if(!part.recordId && !populated)continue;
      if(!part.recordId) {
        part.recordId=crypto.randomUUID();
        part.recordStart=calc?Date.now():part.deadline-duration;
        part.imported=importing;
      }
      const previous=before[kind]?.recordId===part.recordId?before[kind]:{};
      const push=(op,other={})=>{
        let at=timestamp();
        if(!calc && (importing || op==='finish'))at=Math.min(at,part.deadline);
        at=Math.max(part.recordStart,at);
        enqueue({id:part.recordId,kind,start:part.recordStart,imported:!!part.imported,at,op,...other});changed=true;
      };
      if(!previous.recordId)push('open');
      for(const [field,op] of calc?[['notes','note'],['status','rate']]:[['answers','answer']]) {
        const now=part[field]||{}, prev=previous[field]||{};
        for(const qid of new Set([...Object.keys(now),...Object.keys(prev)])){
          if((now[qid]||'')!==(prev[qid]||''))push(op,{qid,value:now[qid]||''});
        }
      }
      if(!calc && part.submitted && !previous.submitted)push('finish',{timedOut:!!part.timedOut});
    }
    remember(st);
    if(changed)schedule();
  }
  function remember(st) {
    baseline=Object.fromEntries(parts(st).map(([kind,part])=>[kind,structuredClone(part)]));
  }
  window.addEventListener('online',flush);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')flush()});
  window.addEventListener('storage',e=>{if(e.key?.startsWith(prefix))schedule()});
  setInterval(()=>{if(pending().length)flush()},15000);
  return {capture,remember,flush,status,hasPending:()=>pending().length>0};
})();
