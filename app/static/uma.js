// UMA · asistente con chat, voz ("Oye UMA") y avatar. Usa api() y U de app.js.
(()=>{
const SR=window.SpeechRecognition||window.webkitSpeechRecognition, voz='speechSynthesis' in window;
const DESPIERTA=/\b(?:oye|hey|hola|ok)[\s,]+(?:uma|úma|ooma|guma|numa|una)\b[\s,.:]*/i;
const P=document.getElementById('uma'), B=document.getElementById('uma-btn'), L=document.getElementById('uma-msgs'), F=document.getElementById('uma-f'), T=document.getElementById('uma-t');
const MIC=document.getElementById('uma-mic'), OYE=document.getElementById('uma-oye'), SON=document.getElementById('uma-son'), MOT=document.getElementById('uma-motor'), EST=document.getElementById('uma-est');
let hist=[], ocupado=false, oyendo=false, rec=null, esperaPregunta=false, hablar=voz;
const estado=(s,txt)=>{P.dataset.e=s;B.dataset.e=s;EST.textContent=txt||{lista:'Lista',escucha:'Te escucho…',piensa:'Pensando…',habla:'Hablando…'}[s]||''};
const burbuja=(de,texto,meta)=>{const li=document.createElement('li');li.className=de;const p=document.createElement('p');p.textContent=texto;li.append(p);
  if(meta){const s=document.createElement('small');s.textContent=meta;li.append(s)}L.append(li);L.scrollTop=L.scrollHeight};
const abrir=(si=true)=>{P.hidden=!si;B.setAttribute('aria-expanded',si);if(si){if(!L.children.length)burbuja('ella',`Hola ${U.nombre.split(' ')[0]}, soy UMA. Pregúntame por ventas, metas, clientes o compras.`);T.focus()}};
B.onclick=()=>abrir(P.hidden);document.getElementById('uma-x').onclick=()=>{abrir(false);B.focus()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!P.hidden){abrir(false);B.focus()}});

function decir(t){if(!hablar||!voz)return Promise.resolve();return new Promise(ok=>{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t.replace(/£\s?([\d.,]+)\s?M/g,'$1 millones de libras').replace(/£\s?([\d.,]+)/g,'$1 libras'));
  u.lang='es-ES';const v=speechSynthesis.getVoices().filter(v=>v.lang.startsWith('es'));u.voice=v.find(x=>/Paulina|Mónica|Monica|Google español|Helena|Elvira/i.test(x.name))||v[0]||null;u.rate=1.05;
  u.onstart=()=>estado('habla');u.onend=u.onerror=()=>{estado('lista');ok()};speechSynthesis.speak(u)})}

async function preguntar(q){q=q.trim();if(!q||ocupado)return;ocupado=true;abrir(true);burbuja('yo',q);T.value='';estado('piensa');pausar();
  try{const r=await api('/api/uma',{method:'POST',body:JSON.stringify({pregunta:q,historial:hist,motor:MOT.value})});
    hist=[...hist,{de:'yo',texto:q},{de:'uma',texto:r.respuesta}].slice(-6);
    burbuja('ella',r.respuesta,r.motor?`${r.motor==='gemini'?'Gemini':'Ollama local'} · ${String(r.segundos).replace('.',',')} s${r.herramientas.length?' · '+[...new Set(r.herramientas)].map(h=>h.replaceAll('_',' ')).join(', '):''}`:'');
    await decir(r.respuesta)}
  catch(e){burbuja('ella',e.message)}
  finally{ocupado=false;estado('lista');reanudar()}}
F.onsubmit=e=>{e.preventDefault();preguntar(T.value)};
document.querySelectorAll('#uma .sugs button').forEach(b=>b.onclick=()=>preguntar(b.textContent));

// ---- voz: botón de micrófono (una pregunta) ----
if(!SR){MIC.hidden=OYE.hidden=true}
function escucharUna(){if(ocupado)return;pausar();const r=new SR();r.lang='es-ES';r.interimResults=false;estado('escucha');
  r.onresult=e=>{const t=e.results[0][0].transcript.replace(DESPIERTA,'');preguntar(t)};r.onerror=()=>{estado('lista',SR?'No te escuché, intenta de nuevo':'')};r.onend=()=>{if(!ocupado){estado('lista');reanudar()}};r.start()}
MIC.onclick=()=>{abrir(true);escucharUna()};

// ---- voz: modo "Oye UMA" (escucha continua hasta que se apaga) ----
function iniciarOye(){if(rec||!oyendo)return;rec=new SR();rec.lang='es-ES';rec.continuous=true;rec.interimResults=false;
  rec.onresult=e=>{const t=e.results[e.results.length-1][0].transcript.trim();
    if(esperaPregunta){esperaPregunta=false;preguntar(t);return}
    if(DESPIERTA.test(t)){const resto=t.split(DESPIERTA).pop().trim();abrir(true);if(resto.length>3)preguntar(resto);else{esperaPregunta=true;estado('escucha');decir('¿Sí?')}}};
  rec.onend=()=>{rec=null;if(oyendo&&!ocupado)setTimeout(iniciarOye,300)};rec.onerror=e=>{if(e.error==='not-allowed'){oyendo=false;OYE.setAttribute('aria-pressed','false');toast('Permite el micrófono para usar «Oye UMA»')}};
  try{rec.start()}catch{rec=null}}
const pausar=()=>{if(rec){const r=rec;rec=null;r.onend=null;r.abort()}};
const reanudar=()=>{if(oyendo)setTimeout(iniciarOye,400)};
OYE.onclick=()=>{oyendo=!oyendo;OYE.setAttribute('aria-pressed',oyendo);B.classList.toggle('oye',oyendo);if(oyendo){iniciarOye();toast('Di «Oye UMA» y tu pregunta')}else pausar()};
SON.onclick=()=>{hablar=!hablar;SON.setAttribute('aria-pressed',hablar);if(!hablar&&voz)speechSynthesis.cancel()};
if(!voz)SON.hidden=true;else{SON.setAttribute('aria-pressed','true');speechSynthesis.getVoices()}

// estado de motores
window.umaIniciar=async()=>{L.innerHTML='';hist=[];try{const s=await api('/api/uma/estado');MOT.querySelector('[value=gemini]').disabled=!s.gemini}catch{}};
window.umaSalir=()=>{oyendo=false;pausar();OYE.setAttribute('aria-pressed','false');B.classList.remove('oye');abrir(false);if(voz)speechSynthesis.cancel()};
estado('lista');
})();
