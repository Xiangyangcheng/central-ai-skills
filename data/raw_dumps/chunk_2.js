const classicBank = new URLSearchParams(location.search).get('bank') === '150';
const EXAM = classicBank ? LEGACY_EXAM : BANK_EXAM;
const CALC = classicBank ? LEGACY_CALC : BANK_CALC;
const calcKind = classicBank ? 'calc' : 'calc500';
const roundCount = classicBank ? 1 : 10;
const roundName = r => '第 '+String(r).padStart(2,'0')+' 回';
const paperId = (r,c) => 'M'+String(r).padStart(2,'0')+'-'+c;
const examSlot = (r,c) => classicBank ? String(c) : paperId(r,c);
const isCalcRecord = kind => kind==='calc' || kind==='calc500';

const recordCatalog = new Map();
for (const c of [1,2]) {
  const name=c===1?'節能減碳技術實務':'碳管理制度實務';
  recordCatalog.set('exam'+c,{title:'舊版 · '+name,items:LEGACY_EXAM.filter(q=>q.course===c)});
  for (let r=1;r<=10;r++) {
    recordCatalog.set(paperId(r,c),{title:roundName(r)+' · '+name,items:BANK_EXAM.filter(q=>q.round===r && q.course===c)});
  }
}
recordCatalog.set('calc',{title:'舊版 · 高難度計算專題',items:LEGACY_CALC});
recordCatalog.set('calc500',{title:'高難度計算專題（500 題）',items:BANK_CALC});
function roundPicker() {
  if(classicBank)return '';
  const options=Array.from({length:roundCount},(_,i)=>`<option value="${i+1}" ${i+1===round?'selected':''}>${roundName(i+1)}</option>`).join('');
  return `<label class="paper-picker">模擬試卷 <select id="round-picker">${options}</select></label>`;
}
function emptyExam() {
  return {answers:{},flags:[],index:0,deadline:null,submitted:false};
}
function newExamSlots() {
  const slots={};
  for(let r=1;r<=roundCount;r++)for(const c of [1,2])slots[examSlot(r,c)]=emptyExam();
  return slots;
}
