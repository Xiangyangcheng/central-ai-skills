function guestPanel() {
  if(!person.guest)return '';
  return `<section class="guest-panel" aria-label="訪客作答"><div><strong>答題者 · ${esc(person.name)}</strong>
    <p>可直接作答，或填寫姓名讓教師辨識成績。</p></div>
    <div class="row">${button('設定姓名或代號','guestName','study-btn')}${button('更換答題者','guestSwitch','ghost')}</div></section>`;
}

async function guestRequest(data) {
  const response=await fetch('/api/guest',{method:'POST',headers:{'Content-Type':'application/json','X-Quiz-Actor':person.id},body:JSON.stringify(data)});
  const result=await response.json();
  if(!response.ok)throw Error(result.error||'暫時無法更新，請重試。');
  return result;
}

function notifyGuestTabs(id) {
  try{localStorage.setItem('ipas-guest-change',JSON.stringify({id,at:Date.now()}))}catch{}
}

async function guestAction(action) {
  if(!person.guest)return;
  const dialog=document.getElementById('guest-dialog');
  if(action==='guestName') {
    const input=document.getElementById('guest-name');
    const generated='訪客 '+person.id.slice(6,14).toUpperCase();
    input.value=person.name===generated?'':person.name;
    document.getElementById('guest-error').hidden=true;
    dialog.showModal();input.focus();return;
  }
  if(!await ask('要換下一位答題者嗎？此瀏覽器將使用新的訪客代號。原來的作答紀錄仍保存在教師成績表。'))return;
  if(!await tracking.flush()){toast('請連線並等候作答同步後再更換答題者。');return}
  try{
    const next=await guestRequest({action:'switch'});
    notifyGuestTabs(next.id);
    location.reload();
  }catch(e){toast(e.message)}
}

document.getElementById('guest-cancel').addEventListener('click',()=>document.getElementById('guest-dialog').close());
document.getElementById('guest-form').addEventListener('submit',async e=>{
  e.preventDefault();
  const submit=e.submitter;
  if(submit)submit.disabled=true;
  const error=document.getElementById('guest-error');
  try{
    if(!await tracking.flush())throw Error('請連線並等候作答同步後再儲存名稱。');
    const next=await guestRequest({action:'name',name:document.getElementById('guest-name').value});
    person.name=next.name;notifyGuestTabs(next.id);
    document.getElementById('guest-dialog').close();render();toast('已儲存答題者名稱');
  }catch(e){error.textContent=e.message;error.hidden=false}
  finally{if(submit)submit.disabled=false}
});
window.addEventListener('storage',e=>{if(person.guest && e.key==='ipas-guest-change')location.reload()});
window.addEventListener('pageshow',e=>{if(e.persisted && person.guest)location.reload()});
