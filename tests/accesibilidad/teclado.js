const fs=require('fs'),puppeteer=require('puppeteer-core');
const env=Object.fromEntries(fs.readFileSync(process.argv[2],'utf8').split('\n').filter(l=>l.includes('=')).map(l=>[l.slice(0,l.indexOf('=')),l.slice(l.indexOf('=')+1).trim()]));
const foco=p=>p.evaluate(()=>{const e=document.activeElement;return (e.id||e.className||e.tagName)+' '+(e.textContent||'').trim().slice(0,30)});
(async()=>{const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});const p=await b.newPage();
await p.goto('http://localhost:8800/',{waitUntil:'networkidle0'});
await p.keyboard.press('Tab');console.log('1er Tab →',await foco(p));
await p.focus('#lu');await p.keyboard.type('encargado');await p.keyboard.press('Tab');console.log('Tab →',await foco(p));
await p.keyboard.type(env.APP_CLAVE_ENCARGADO);await p.keyboard.press('Enter');await new Promise(r=>setTimeout(r,2000));
console.log('sesión:',await p.$eval('#wnom',e=>e.textContent));
await p.focus('#nav button:nth-child(2)');await p.keyboard.press('Enter');await new Promise(r=>setTimeout(r,1500));
console.log('pestaña con Enter →',await p.$eval('#nav .on',e=>e.textContent+' aria-current='+e.getAttribute('aria-current')),'| foco:',await foco(p));
await p.focus('#fc-q');await p.keyboard.type('RD');await new Promise(r=>setTimeout(r,1200));
const n=await p.$$eval('#fc ul li',x=>x.length);console.log('sugerencias:',n);
if(n){await p.keyboard.press('Tab');console.log('Tab a la lista →',await foco(p));await p.keyboard.press('Enter');console.log('elegido:',await p.$eval('#fc-q',e=>e.value),'| foco:',await foco(p));}
await p.focus('#fc-k');await p.keyboard.press('Tab');const outline=await p.evaluate(()=>document.activeElement.textContent+' outline='+getComputedStyle(document.activeElement).outlineStyle+' '+getComputedStyle(document.activeElement).outlineColor);console.log('foco visible en botón:',outline);
await b.close()})();
