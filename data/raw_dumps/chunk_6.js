/* The home page uses the same grading and progress records as the workspaces. */
function ask(message) {
  const dialog = document.getElementById('decision');
  if (dialog.open) return Promise.resolve(false);
  document.getElementById('decision-message').textContent = message;
  dialog.returnValue = 'cancel';
  return new Promise(resolve => {
    dialog.addEventListener('close', () => resolve(dialog.returnValue === 'accept'), {once: true});
    dialog.showModal();
  });
}

const paths = {
  tech: '<path d="m10 3-6 11h6l-1 7 10-13h-7l2-5z"/>',
  management: '<rect x="5" y="5" width="14" height="16" rx="2"/><path d="M9 5V3h6v2M9 11h6m-6 4h6"/>',
  calc: '<rect x="5" y="2.5" width="14" height="19" rx="2.5"/><path d="M8.5 7h7m-7 4h1m4 0h1m-6 4h1m4 0h1"/>',
  library: '<path d="M3 5h4v15H3zm7 0h4v15h-4zm6 1 3-1 3 14-3 1z"/>',
  flag: '<path d="M5 21V4c5-4 9 4 14 0v10c-5 4-9-4-14 0"/>',
  formula: '<path d="M19 4H5l7 8-7 8h14"/>'
};

function icon(name) {
  return '<span class="icon-wrap" aria-hidden="true"><svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'+paths[name]+'</svg></span>';
}

function courseTile(c) {
  const record = result(c);
  const current = examState(c);
  const label = record.submitted ? '查看成績與解析' : current.deadline ? '繼續模擬考' : '開始模擬考';
  const title = c === 1 ? '節能減碳技術實務' : '碳管理制度實務';
  const desc = c === 1 ? '減碳路徑、投資評估、能源效率與綠電採購。' : '碳費、減量額度、科學基礎減碳目標與供應鏈管理。';
  return `<article class="study-card"><div class="card-top">${icon(c===1?'tech':'management')}<span>${classicBank?'舊版':roundName(round)} · 考科${c===1?'一':'二'} · L2${c}</span></div>
    <h3>${title}</h3><p>${desc}</p><div class="card-meta">每份 50 題 <i></i> 90 分鐘</div>
    ${progress(record.answered,50)}<div class="card-bottom"><span>${record.submitted?'成績 '+record.correct*2+' 分':'已答 '+record.answered+' / 50'}</span>${button(label,'start:'+c,'study-btn')}</div></article>`;
}

function calcTile() {
  const done = Object.keys(state.calc.status).length;
  return `<article class="study-card calculator"><div class="card-top">${icon('calc')}<span>計算專題</span></div>
    <h3>高難度計算練習</h3><p>寫下公式與單位，對照逐步解析，記錄還需加強的題目。</p><div class="card-meta">${CALC.length} 題 <i></i> 9 個主題 <i></i> 不限時</div>
    ${progress(done,CALC.length)}<div class="card-bottom"><span>已自評 ${done} / ${CALC.length}</span>${button('進入計算練習','calc','study-btn')}</div></article>`;
}

function examSelection() {
  return `<div class="sectionhead page-heading"><h1>高難度仿真模擬考</h1></div><p class="intro">每科 50 題，含 28 題單選、10 題複選與 12 題情境題。兩科分開計時，交卷後可查看成績與逐題解析。</p>${roundPicker()}<div class="study-grid two">${courseTile(1)}${courseTile(2)}</div>${note()}`;
}

function home() {
  const wrong = all.filter(isWrong).length;
  const flags = all.filter(flagged).length;
  return `<section class="cover"><div class="cover-text"><div class="course-label">iPAS 中級能力鑑定</div><h1>淨零碳規劃管理師</h1><p>${classicBank?'100 題模擬考與 50 題計算專題。':'10 回仿真模擬考，共 1,000 題，搭配 500 題高難度計算專題。'}</p><div class="hero-actions">${button('選擇模擬考科','nav:exam','hero-primary')}${button('進入計算專題','calc','hero-secondary')}</div></div></section>
    ${guestPanel()}
    <div class="sectionhead"><h2>練習科目</h2><span class="muted">${person.guest?'':esc(person.name)+' · '}<span id="sync-status" role="status">${tracking.status()}</span></span></div>
    ${roundPicker()}<div class="study-grid">${courseTile(1)}${courseTile(2)}${calcTile()}</div>
    <div class="sectionhead"><h2>複習工具</h2></div>
    <div class="tools-row">
      <button class="tool-link" data-action="library">${icon('library')}<span><b>全題庫</b><small>搜尋 ${(EXAM.length+CALC.length).toLocaleString()} 道題目與解析</small></span></button>
      <button class="tool-link" data-action="wrong">${icon('flag')}<span><b>錯題與標記</b><small>待複習 ${wrong} 題 · 已標記 ${flags} 題</small></span></button>
      <button class="tool-link" data-action="formula">${icon('formula')}<span><b>考前公式</b><small>查閱公式與單位換算</small></span></button>
    </div><footer class="footer row between">${note()}<a href="${classicBank?'./':'?bank=150'}">${classicBank?'1,500 題題庫':'150 題與原作答進度'}</a>${person.guest?'<a href="/signin-with-chatgpt?return_to=%2F" target="_top">教師管理登入</a>':''}${button('清除本機進度','resetAll','ghost danger')}</footer>`;
}
