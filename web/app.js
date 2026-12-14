'use strict';
const el = id => document.getElementById(id);
let token = '', active = false, frameUrl = '', mode = 0;
const modes = ['tap','right','double'];
const labels = ['left','right','double'];
const status = msg => { el('status').textContent = msg; };
async function request(path, data) {
  const headers = {'Content-Type':'application/json'};
  if (token) headers.Authorization = 'Bearer '+token;
  const res = await fetch(path,{method:'POST',headers,body:JSON.stringify(data),cache:'no-store'});
  const json = await res.json();
  if (!res.ok) throw new Error(json.error || 'Request failed');
  return json;
}
function end(message) {
  active=false; token=''; el('controls').hidden=true; el('pair').hidden=false;
  el('screen').removeAttribute('src'); if(frameUrl) URL.revokeObjectURL(frameUrl); frameUrl=''; status(message);
}
async function frames() {
  if (!active) return;
  try {
    const response = await fetch('/api/frame',{headers:{Authorization:'Bearer '+token},cache:'no-store'});
    if (!response.ok) throw new Error('Screen session unavailable');
    const blob = await response.blob(); if (!active) return;
    const url = URL.createObjectURL(blob); el('screen').src=url;
    if(frameUrl) URL.revokeObjectURL(frameUrl); frameUrl=url;
  } catch(e) { end(e.message); return; }
  setTimeout(frames,300);
}
el('pair').addEventListener('submit',async e=>{
  e.preventDefault(); const btn=e.target.querySelector('button'); btn.disabled=true;
  try {const result=await request('/api/pair',{pin:el('pin').value}); token=result.token; el('pin').value='';active=true;el('pair').hidden=true;el('controls').hidden=false;status('Connected — 15 minute session');frames();}
  catch(e){status(e.message);} finally{btn.disabled=false;}
});
let busy=false;
async function action(data){if(!active||busy)return; busy=true;try{await request('/api/action',data);}catch(e){status(e.message);}finally{busy=false;}}
el('screen').addEventListener('click',e=>{if(!el('screen').naturalWidth)return;const r=e.currentTarget.getBoundingClientRect();action({kind:modes[mode],x:Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),y:Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))});});
el('mode').addEventListener('click',()=>{mode=(mode+1)%3;el('mode').textContent='Tap mode: '+labels[mode];});
el('type').addEventListener('submit',e=>{e.preventDefault();const text=el('text').value;if(text){action({kind:'text',text});el('text').value='';}});
document.querySelectorAll('[data-key]').forEach(b=>b.addEventListener('click',()=>action({kind:'key',key:b.dataset.key})));
document.querySelectorAll('[data-scroll]').forEach(b=>b.addEventListener('click',()=>action({kind:'scroll',amount:Number(b.dataset.scroll)})));
el('disconnect').addEventListener('click',async()=>{try{await request('/api/disconnect',{});}catch(e){}finally{end('Disconnected — restart PC host to pair again');}});
