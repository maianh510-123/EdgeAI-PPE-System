'use strict';
const hosted = location.protocol !== 'file:';
let session;
async function request(path, data) {
 const options = {cache:'no-store'};
 if (data !== undefined) Object.assign(options,{method:'POST',headers:{'Content-Type':'application/json','X-PPE-Request':'dashboard'},body:JSON.stringify(data)});
 const response = await fetch(path,options);
 if (response.status === 401 && path !== '/api/login') {
  session=null;
  document.querySelector('#detail').close();
  document.querySelector('#content').replaceChildren();
  document.querySelector('.shell').hidden=true;
  document.querySelector('#signin').hidden=false;
 }
 if (!response.ok) throw new Error(({401:'Sign in with a valid account.',403:'Access denied.',409:'Another operator updated this event. Reopen it to review the latest version.',429:'Too many attempts. Try again in five minutes.'})[response.status] || 'Request failed ('+response.status+').');
 return response;
}
async function boot() {
 if (!hosted) { document.querySelector('.shell').hidden=false; startDashboard(); return; }
 try {
  session=await (await request('/api/session')).json();
  document.querySelector('#signin').hidden=true;
  document.querySelector('.shell').hidden=false;
  document.querySelector('.profile strong').textContent=session.name;
  document.querySelector('.profile small').textContent=session.role+' · '+session.site;
  document.querySelector('.avatar').textContent=session.name.slice(0,2).toUpperCase();
  document.querySelector('.site-card strong').textContent=session.site;
  document.querySelector('#logout').hidden=false;
  for(const el of document.querySelectorAll('[data-admin]')) el.hidden=session.role!=='admin';
  document.body.dataset.role=session.role;
  await startDashboard();
 } catch(error) {
  document.querySelector('#signin').hidden=false;
  document.querySelector('#login-message').textContent=error.message;
 }
}
document.addEventListener('DOMContentLoaded',()=>{
 document.querySelector('#login-form').onsubmit=async e=>{
  e.preventDefault();
  const form=e.currentTarget;
  try { await request('/api/login',Object.fromEntries(new FormData(form))); location.reload(); }
  catch(error){document.querySelector('#login-message').textContent=error.message;}
 };
 document.querySelector('#logout').onclick=async()=>{
  try {await request('/api/logout',{}); location.reload();} catch(error){notify(error.message);}
 };
 boot();
});
function accountsView(){
 return heading('Users & Access','Manage accounts for '+escape(session.site)+'.')+
 '<section class="panel access-panel"><h2>Site accounts</h2><ul id="accounts"></ul><form id="account-form"><label>Username<input required name="name" pattern="[A-Za-z0-9_.-]{1,48}"></label><label>Role<select name="role"><option>viewer</option><option>operator</option><option>admin</option></select></label><label>New password<input required minlength="12" type="password" autocomplete="new-password" name="password"></label><button class="button">Save account</button><small>For existing usernames this resets the password and revokes active sessions.</small></form></section>';
}
async function loadAccounts(){
 const list=document.querySelector('#accounts');
 try {
  const users=await (await request('/api/accounts')).json();
  for(const user of users){
   const li=document.createElement('li');
   li.textContent=user.name+' · '+user.role+' ';
   if(user.name!==session.name){
    const btn=document.createElement('button'); btn.className='button'; btn.textContent='Remove access';
    btn.onclick=async()=>{if(confirm('Remove access for '+user.name+'?')) try{await request('/api/accounts',{name:user.name,disable:true}); render();}catch(err){notify(err.message);}};
    li.append(btn);
   }
   list.append(li);
  }
  const form=document.querySelector('#account-form');
  if(form) form.onsubmit=async e=>{e.preventDefault();try{await request('/api/accounts',Object.fromEntries(new FormData(form)));render();}catch(err){notify(err.message);}};
 } catch(error){notify(error.message);}
}
