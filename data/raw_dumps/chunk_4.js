const archiveView = (() => {
  let scope='mine', listing=[], after=null, selected=null, phase='loading', message='', generation=0, exporting=false;
  const title=r=>recordCatalog.get(r.kind).title;
  const stamp=n=>n?new Date(n).toLocaleString('zh-TW',{timeZone:'Asia/Taipei',hour12:false}):'—';
  const endStamp=r=>r.imported&&r.finished&&!r.timed_out?'舊版未記錄':stamp(r.finished);
  const groups=r=>recordCatalog.get(r.kind).items;
  const outcome=r=>isCalcRecord(r.kind)?'計算練習':r.timed_out?'逾時交卷':r.finished?'已交卷':'作答中';
  const resultText=r=>isCalcRecord(r.kind)?'自評正確 '+r.self_right+' · 待加強 '+r.self_wrong:r.score==null?'已答 '+r.answered+' / 50':r.score+' / 100 分';
  const rating=r=>r==='right'?'自評正確':r==='wrong'?'待加強':'未自評';
  async function get(path,params) {
    const response=await fetch('/api/'+path+'?'+new URLSearchParams(params),{cache:'no-store',headers:{'X-Quiz-Actor':person.id}});
    const data=await response.json();
    if(!response.ok)throw Error(data.error||'讀取失敗');
    return data;
  }
  function redraw(){if(view==='records')render()}
  function failure(e){return e.message==='Failed to fetch'?'網路連線中斷，請重試。':e.message}
  function availability() {
    if(person.guest||!classicBank)return null;
    try {
      if(localStorage.getItem('ipas-legacy-claimed'))return null;
      const old=JSON.parse(localStorage.getItem('ipas-netzero-150-v1')||'null');
      if(old?.exams?.[1]&&old?.exams?.[2]&&old?.calc?.notes&&old.calc.status &&
        (Object.values(old.exams).some(x=>x.deadline)||Object.values(old.calc.notes).some(Boolean)||Object.values(old.calc.status).some(Boolean)))return old;
    }catch{}
    return null;
  }
  async function refresh(more=false) {
    const seq=++generation;
    if(!more){listing=[];after=null;selected=null}
    phase='loading';message='';redraw();
    await tracking.flush();
    try {
      const data=await get('records',after&&more?{scope,cursor:after}:{scope});
      if(seq!==generation)return;
      listing.push(...data.records);after=data.next;phase='ready';
    }catch(e){if(seq!==generation)return;phase='error';message=failure(e)}
    redraw();
  }
  async function detail(index) {
    const r=listing[index];if(!r)return;
    const seq=++generation;phase='loading';redraw();
    try {const data=await get('detail',{actor:r.actor,id:r.id});if(seq!==generation)return;selected=data;phase='ready'}
    catch(e){if(seq!==generation)return;phase='error';message=failure(e)}
    redraw();
  }
  function rowsFor(data) {
    const r=data.record, answers=new Map(data.responses.map(a=>[a.qid,a]));
    return groups(r).map(q=>{
      const a=answers.get(q.id);
      const calc=isCalcRecord(r.kind), ok=calc||r.finished;
      const formatted=v=>!v?'':calc?v:[...v].map(l=>l+' '+q.options['ABCD'.indexOf(l)]).join(' ／ ');
      return {q,answer:formatted(a?.answer),key:ok?formatted(q.answer):'',grade:calc?rating(a?.rating):!a?.answer?'未答':!r.finished?'已作答':q.answer===a.answer?'正確':'錯誤',
        time:(a&&Math.max(a.answer_time,a.rating_time))||0};
    });
  }
  function detailHTML(data) {
    const r=data.record, calc=isCalcRecord(r.kind);
    const rows=rowsFor(data);
    return `<section class="panel record-detail"><div class="row between"><h2>${esc(title(r))}</h2>${button('返回紀錄清單','recBack','ghost')}</div>
      <p>${esc(r.name)} · ${outcome(r)} · <b>${resultText(r)}</b></p>
      <p class="muted">${r.imported?'舊版匯入 · ':''}${calc?'練習起始':'開考'} ${stamp(r.started)}${r.finished?' · 結束 '+endStamp(r):''}（臺灣時間）</p>
      <p>${calc?'已填寫 '+r.answered+' 題，已自評 '+(r.self_right+r.self_wrong)+' 題。':r.score===null?'已答 '+r.answered+' 題，未答 '+r.unanswered+' 題。':'答對 '+r.correct+' 題，答錯 '+r.incorrect+' 題，未答 '+r.unanswered+' 題。'}</p>
      ${button('匯出本次逐題明細','recExport:detail','study-btn')}<div class="tablewrap"><table><thead><tr><th>題目</th><th>答題者答案</th><th>參考答案</th><th>結果</th></tr></thead><tbody>
      ${rows.map(x=>`<tr><td>${x.q.id} · ${esc(x.q.title)}</td><td>${esc(x.answer)||'未填寫'}</td><td>${esc(x.key)||'交卷後顯示'}</td><td>${x.grade}</td></tr>`).join('')}</tbody></table></div></section>`;
  }
  function page() {
    const controls=person.manager?`<div class="row">${button('我的紀錄','recScope:mine',scope==='mine'?'primary':'')}${button('全部答題者','recScope:all',scope==='all'?'primary':'')}</div>`:'';
    let body='';
    if(selected)body=detailHTML(selected);
    else {
      const list=listing.map((r,i)=>`<tr><td>${esc(r.name)}</td><td>${title(r)}<small>${r.imported?'舊版匯入 · ':''}${outcome(r)}</small></td><td>${stamp(r.started)}</td><td>${resultText(r)}</td><td>${button('逐題明細','recDetail:'+i,'study-btn')}</td></tr>`).join('');
      body=`<section class="panel"><div class="row between">${controls}<div class="row">${button('重新整理','recRefresh','ghost')}${button(exporting?'匯出中…':'匯出成績總表','recExport:list','study-btn',exporting||!listing.length)}</div></div>
      ${list?`<div class="tablewrap"><table><thead><tr><th>答題者</th><th>科目與狀態</th><th>開始時間（臺灣）</th><th>成績／進度</th><th>查閱</th></tr></thead><tbody>${list}</tbody></table></div>`:phase==='ready'?'<p class="empty">目前沒有作答紀錄。開始一科模擬考，或在計算專題寫下答案，即會建立第一筆紀錄。</p>':''}
      ${phase==='loading'?'<p role="status">讀取中…</p>':''}${after&&phase==='ready'?button('載入更多紀錄','recMore'):''}</section>`;
    }
    return `<div class="titlebar"><div><div class="muted">${esc(person.name)} · ${person.manager?'網站管理者':person.guest?'訪客作答':'答題者'}</div><h1>作答紀錄</h1></div><span id="sync-status" class="tag" role="status">${tracking.status()}</span></div>
      <p class="intro">每次模擬考都會保留獨立紀錄。計算題保存填答內容及自評結果。</p>${message?`<p role="alert">${esc(message)} ${button('重試','recRefresh')}</p>`:''}${body}
      ${availability()?'<section class="panel old-import"><h2>此瀏覽器有舊版作答</h2><p>若這些紀錄屬於你，可將它們匯入目前的答題紀錄。</p>'+button('匯入我的舊版作答','recImport','study-btn')+'</section>':''}`;
  }
  function download(name,rows) {
    const cell=v=>{let s=String(v??'');if(/^[\s]*[=+@\-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
    const blob=new Blob(['\ufeff',rows.map(r=>r.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
    const url=URL.createObjectURL(blob), link=document.createElement('a');
    link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  async function exportCSV(mode) {
    if(exporting)return;
    exporting=true;message='';redraw();
    try {
      if(mode==='detail'&&selected) {
        const r=selected.record;
        const header=['答題者','紀錄編號','科目','題號','題目','題幹','答題者答案','參考答案','結果','最後作答或自評時間（臺灣）'];
        download('iPAS_逐題作答明細.csv',[header,...rowsFor(selected).map(x=>[r.name,r.id,title(r),x.q.id,x.q.title,x.q.q,x.answer,x.key,x.grade,r.imported?'舊版匯入':x.time?stamp(x.time):''])]);
      }else{
        let cursor=null, rows=[];const target=scope;
        do{const data=await get('records',cursor?{scope:target,cursor}:{scope:target});rows.push(...data.records);cursor=data.next}while(cursor);
        download('iPAS_答題者成績總表.csv',[['答題者','答題者識別碼','紀錄編號','科目','狀態','開始時間（臺灣）','結束時間（臺灣）','分數（滿分100）','已填答','答對','答錯','未填答','自評正確','待加強','來源'],...rows.map(r=>[r.name,r.actor,r.id,title(r),outcome(r),stamp(r.started),r.finished?endStamp(r):'',r.score,r.answered,r.correct,r.incorrect,r.unanswered,isCalcRecord(r.kind)?r.self_right:'',isCalcRecord(r.kind)?r.self_wrong:'',r.imported?'舊版匯入':'線上作答'])]);
      }
    }catch(e){message=failure(e)}finally{exporting=false;redraw()}
  }
  async function action(a,v) {
    if(a==='recScope'){scope=v==='all'&&person.manager?'all':'mine';return refresh()}
    if(a==='recRefresh')return refresh();
    if(a==='recDetail')return detail(Number(v));
    if(a==='recMore')return refresh(true);
    if(a==='recBack'){selected=null;message='';redraw();return}
    if(a==='recExport')return exportCSV(v);
    if(a==='recImport'){
      const old=availability();if(!old||!await ask('確認將此瀏覽器的舊版作答歸入「'+person.name+'」的歷史紀錄？'))return;
      // Keep existing active work and historical records separate.
      tracking.capture(old,true);
      for(const c of [1,2]) {
        if(!state.exams[c].deadline && old.exams[c].recordId)state.exams[c]=old.exams[c];
      }
      if(!state.calc.recordId && old.calc.recordId)state.calc=old.calc;
      tracking.remember(state);save();
      try{localStorage.setItem('ipas-legacy-claimed',person.id)}catch{}
      return refresh();
    }
  }
  return {page,refresh,action};
})();
