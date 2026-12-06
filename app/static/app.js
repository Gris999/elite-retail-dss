const $=s=>document.querySelector(s), api=async(u,o={})=>{const r=await fetch(u,{headers:{'Content-Type':'application/json','X-CSRF-Token':(U&&U.csrf)||''},...o});const j=await r.json();if(!r.ok)throw new Error(j.error||'Error');return j};
const F=new Intl.NumberFormat('es-ES',{maximumFractionDigits:0,useGrouping:'always'}),GBP=n=>n==null?'—':'£ '+F.format(Math.round(n)), N=n=>F.format(Math.round(n)), P=n=>(n>0?'+':'')+n.toFixed(1)+' %';
const GM=n=>Math.abs(n)>=1e7?'£ '+F.format(n/1e6)+' M':GBP(n);
const ym=k=>{const m=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];return m[k%100-1]+' '+String(Math.floor(k/100)).slice(2)};
const toast=t=>{const e=$('#toast');e.textContent=t;e.classList.add('on');setTimeout(()=>e.classList.remove('on'),3200)};
Chart.defaults.font.family=getComputedStyle(document.body).fontFamily;Chart.defaults.font.size=12;Chart.defaults.color='#63636b';Chart.defaults.borderColor='#efefec';if(matchMedia('(prefers-color-scheme: dark)').matches){Chart.defaults.color='#a1a1aa';Chart.defaults.borderColor='#2c2c2e'}Chart.defaults.plugins.legend.labels.boxWidth=10;if(matchMedia('(prefers-reduced-motion: reduce)').matches)Chart.defaults.animation=false;else{Chart.defaults.animation.duration=250;Chart.defaults.animation.easing='easeOutQuart'}
const C={a:'#c2410c',b:'#52525b',g:'#15803d',w:'#a1a1aa',r:'#b91c1c',s:'#e4e4e7',c:'#fb923c'}, charts=[];
const chart=(id,cfg)=>{const c=new Chart(document.getElementById(id),cfg);charts.push(c);return c};
const kill=()=>{while(charts.length)charts.pop().destroy()};
const kpi=(t,v,s='',cls='',pct=null,serie=null)=>`<div class="kpi"><span>${t}</span><b>${v}</b>${s?`<small class="${cls}">${s}</small>`:''}${pct==null||serie?'':`<div class="prog${pct>=100?' ok':''}"><i data-w="${Math.min(100,pct)}"></i></div>`}${serie?spark(serie):''}</div>`;
// curva suave (SVG) para la tarjeta héroe
const spark=v=>{const lo=Math.min(...v)*.98,hi=Math.max(...v)*1.01,W=300,H=90,x=i=>i*W/(v.length-1),y=n=>H-(n-lo)/(hi-lo||1)*H,p=v.map((n,i)=>(i?'L':'M')+x(i).toFixed(1)+' '+y(n).toFixed(1)).join(' ');return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><path d="${p} L${W} ${H} L0 ${H}Z" fill="rgba(255,255,255,.22)"/><path d="${p}" fill="none" stroke="#fff" stroke-width="2.5" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>`};
const card=(span,t,sub,body)=>`<div class="card ${span}"><div class="card-body"><h3>${t}</h3>${sub?`<div class="sub">${sub}</div>`:'<div class="sub"></div>'}${body}</div></div>`;
const esc=v=>typeof v==='string'?v.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])):v;
const limpio=r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,esc(v)]));
const tbl=(cols,rows)=>`<div class="table-responsive"><table class="table table-sm table-vcenter"><tr>${cols.map(c=>`<th class="${c[2]||''}">${c[0]}</th>`).join('')}</tr>${rows.map(limpio).map(r=>`<tr>${cols.map(c=>`<td class="${c[2]||''}">${c[1](r)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const fecha=v=>{if(!v)return '';const d=new Date(String(v).slice(0,10)+'T12:00');return isNaN(d)?v:d.toLocaleDateString('es-ES',{day:'numeric',month:'short',year:'numeric'})};
const D1=n=>Number(n).toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1});
const hdr=(t,chip)=>`<div class="top"><h1>${t}</h1><div class="top-meta">${chip?`<span class="chip">${chip}</span>`:''}${U&&U.actualizado?`<span class="chip fresco" title="Última carga correcta de datos">Datos al ${esc(fecha(U.actualizado))}, ${esc(String(U.actualizado).slice(11,16))}</span>`:''}</div></div>`;
// BarList (Tremor): [nombre, valor mostrado, valor numérico]
const barras=(items,alt,tope)=>{const mx=tope||Math.max(...items.map(x=>x[2]))||1;return `<ul class="bl${alt?' alt':''}">${items.map(([t,v,n])=>`<li><div class="b"><i data-w="${100*n/mx}"></i><span>${esc(String(t))}</span></div><div class="v">${v}</div></li>`).join('')}</ul>`};
// lista simple: [título, detalle, valor, barra%]
const lista=items=>`<ul class="lista">${items.map(([t,d,v,b])=>`<li><div class="t"><b>${esc(String(t))}</b>${d?`<small>${d}</small>`:''}</div>${b==null?'':`<div class="bar"><i data-w="${b}"></i></div>`}<div class="v">${v??''}</div></li>`).join('')}</ul>`;
// acciones numeradas: [qué hacer, por qué]
const acciones=items=>`<ol class="acc">${items.map(([a,p])=>`<li><div><b>${a}</b>${p?`<span>${p}</span>`:''}</div></li>`).join('')}</ol>`;
const det=(t,html)=>`<details class="det"><summary>${t}</summary><div>${html}</div></details>`;
const tec=t=>`<div class="note">Detalle técnico: ${t}</div>`;
const corto=n=>{const a=Math.abs(n);return a>=1e6?(n/1e6).toFixed(a>=1e8?0:1)+' M':a>=1e3?Math.round(n/1e3)+' k':String(n)};
const ejeGBP={ticks:{callback:v=>'£ '+corto(v),maxRotation:0,maxTicksLimit:6}};
const barCfg=(labels,data,color=C.a,h=false,extra={})=>({type:'bar',data:{labels,datasets:[{data,backgroundColor:color,borderRadius:4,maxBarThickness:18}]},options:{maintainAspectRatio:false,indexAxis:h?'y':'x',plugins:{legend:{display:false}},scales:{x:{grid:{display:false},...(h?ejeGBP:{})},y:{grid:{display:!h},border:{display:false},...(h?{}:ejeGBP)}},...extra}});
const lineaMeta=(id,m,tipo='bar')=>chart(id,{type:tipo,data:{labels:m.map(r=>ym(r.tiempo_key)),datasets:[{label:'Ventas',data:m.map(r=>r.ventas),backgroundColor:tipo==='bar'?C.a:'rgba(194,65,12,.08)',borderColor:C.a,borderRadius:4,maxBarThickness:22,fill:tipo!=='bar',tension:.3,pointRadius:0},{label:'Meta',type:'line',data:m.map(r=>r.meta),borderColor:'#a1a1aa',borderDash:[5,4],pointRadius:0,borderWidth:1.5}]},options:{maintainAspectRatio:false,plugins:{legend:{position:'bottom',align:'start'}},scales:{x:{grid:{display:false},ticks:{maxRotation:0,autoSkipPadding:8}},y:{border:{display:false},...ejeGBP}}}});

const VISTAS={
 vendedor:{niv:'Nivel operativo',tabs:[['Mi desempeño',vVendedor]]},
 encargado:{niv:'Nivel operativo / táctico',tabs:[['Mi tienda',vEncargado],['Registrar',vRegistro]]},
 compras:{niv:'Nivel táctico',tabs:[['Proveedores',vCompras],['Precios',vPrecios]]},
 gerente:{niv:'Nivel estratégico',tabs:[['Resumen',vGerente],['Clientes',vClientes],['Decisiones',vAlternativas],['Análisis',vModelos],['Calidad de datos',vCalidad]]},
 admin:{niv:'Nivel técnico · continuidad',tabs:[['Estado del sistema',vAdmin]]}};
let U=null;
async function start(u){if(!('actualizado' in u))try{u=await api('/api/yo')}catch(e){}U=u;$('#login').style.display='none';$('#app').style.display='grid';$('#wrol').textContent=VISTAS[u.rol].niv;$('#wnom').textContent=u.nombre;$('#wniv').textContent=VISTAS[u.rol].niv;
 $('#nav').innerHTML=VISTAS[u.rol].tabs.map((t,i)=>`<button type="button" data-i="${i}" class="${i?'':'on'}"${i?'':' aria-current="page"'}>${t[0]}</button>`).join('');
 $('#nav').querySelectorAll('button').forEach(b=>b.onclick=()=>{const a=$('#nav .on');a.classList.remove('on');a.removeAttribute('aria-current');b.classList.add('on');b.setAttribute('aria-current','page');go(+b.dataset.i).then(()=>$('#main').focus())});go(0);window.umaIniciar&&umaIniciar()}
async function go(i){kill();$('#main').innerHTML='<div class="mut" role="status">Cargando…</div>';try{await VISTAS[U.rol].tabs[i][1]()}catch(e){$('#main').innerHTML=`<div class="err" role="alert"><h2>No pudimos cargar esta pantalla</h2><p>${esc(e.message)}</p><button type="button" class="btn btn-primary" id="reint">Reintentar</button></div>`;$('#reint').onclick=()=>go(i)}const m=$('#main');m.classList.remove('entra');void m.offsetWidth;m.classList.add('entra')}

/* ---------- VENDEDOR ---------- */
async function vVendedor(){const d=await api('/api/vendedor'),a=d.actual,cum=a?100*a.ventas/a.meta:0;
 $('#main').innerHTML=hdr('Mi desempeño','Diciembre 2025')+
 `<div class="kpis">${kpi('Ventas del mes',GBP(a.ventas),cum.toFixed(0)+' % de la meta'+(cum<100?' · faltan '+GBP(a.meta-a.ventas):''),cum>=100?'up':'',cum,d.mes.map(r=>r.ventas))+kpi('Ventas hechas',N(a.facturas))+kpi('Clientes atendidos',N(a.clientes))}</div>
 <div class="grid">${card('s8','Ventas vs meta','','<div class="ch"><canvas id="g1"></canvas></div>')}
 ${card('s4','Clientes para llamar','',lista(d.llamar.slice(0,6).map(r=>['Cliente '+r.customer_id,r.dias_sin_comprar+' días sin comprar',GBP(r.total)]))+
   det('Más detalle',`<h4>Mejores clientes</h4>${tbl([['Cliente',r=>r.customer_id],['Nivel',r=>r.nivel],['Total',r=>GBP(r.total),'n']],d.clientes_top)}<h4>Lo que más vendo</h4>${tbl([['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.productos)}`))}</div>`;
 lineaMeta('g1',d.mes)}

/* ---------- ENCARGADO ---------- */
async function vEncargado(){const d=await api('/api/encargado'),last=d.mes.find(r=>r.tiempo_key===202512)||{},cum=100*last.ventas/last.meta;
 $('#main').innerHTML=hdr(d.mercado.replace('Elite Retail - ',''),'Diciembre 2025')+
 `<div class="kpis">${kpi('Ventas del mes',GBP(last.ventas),cum.toFixed(0)+' % de la meta'+(cum<100?' · faltan '+GBP(a.meta-a.ventas):''),cum>=100?'up':'',cum,d.mes.map(r=>r.ventas))+kpi('Margen bruto',GBP(last.margen))+kpi('Exactitud de inventario',d.exactitud==null?'—':d.exactitud+' %','objetivo 98 %')}</div>
 <div class="grid">${card('s8','Ventas vs meta','','<div class="ch"><canvas id="e1"></canvas></div>')}
 ${card('s4','Más vendidos por semana','',barras(d.rotacion.slice(0,7).map(r=>[r.product_name,N(r.por_semana),r.por_semana]))+
   det('Conteos y devoluciones',`<h4>Conteos</h4>${d.conteos.length?tbl([['Producto',r=>r.product_name],['Dif.',r=>`<b class="${r.diferencia<0?'down':''}">${r.diferencia}</b>`,'n']],d.conteos):'<p class="mut">Sin conteos.</p>'}<h4>Devoluciones</h4>${d.devoluciones.length?tbl([['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.devoluciones):'<p class="mut">Sin devoluciones.</p>'}`))}</div>`;
 lineaMeta('e1',d.mes)}
async function vRegistro(){const d=await api('/api/encargado');
 const f=(id,extra)=>`<div class="form" id="${id}"><div class="sug"><label for="${id}-q">Producto</label><input id="${id}-q" class="form-control q" autocomplete="off" placeholder="Código o nombre"><ul hidden></ul></div>${extra}<button class="btn btn-primary">Guardar</button></div>`;
 $('#main').innerHTML=hdr('Registrar','Se ve mañana en los tableros')+
 `<div class="grid">${card('s6','Conteo de inventario','',f('fc','<div><label for="fc-s">Según el sistema</label><input id="fc-s" class="form-control s" type="number" min="0"></div><div><label for="fc-k">Contado</label><input id="fc-k" class="form-control k" type="number" min="0"></div>'))}
 ${card('s6','Devolución','',f('fd','<div><label for="fd-k">Cantidad</label><input id="fd-k" class="form-control k" type="number" min="1" value="1"></div><div><label for="fd-m">Motivo</label><select id="fd-m" class="form-select m"><option>Producto dañado</option><option>No era lo pedido</option><option>Llegó tarde</option><option>Cliente cambió de opinión</option></select></div>'))}
 ${card('s12','Últimos registros','',d.conteos.length||d.devoluciones_registradas.length?lista([...d.conteos.slice(0,4).map(r=>[r.product_name,'Conteo',`<span class="${r.diferencia<0?'down':''}">${r.diferencia>0?'+':''}${r.diferencia}</span>`]),...d.devoluciones_registradas.slice(0,4).map(r=>[r.product_name,'Devolución · '+esc(r.motivo),r.quantity+' u.'])]):'<p class="mut">Nada registrado todavía.</p>')}</div>`;
 for(const id of['fc','fd']){const box=$('#'+id),q=box.querySelector('.q'),ul=box.querySelector('ul');let pid=null,t;
  q.oninput=()=>{pid=null;clearTimeout(t);t=setTimeout(async()=>{if(q.value.length<2){ul.hidden=true;return}const r=await api('/api/producto?q='+encodeURIComponent(q.value));ul.setAttribute('role','listbox');ul.innerHTML=r.map(limpio).map(p=>`<li role="option" tabindex="0" data-id="${p.product_id}">${p.sku_code} · ${p.product_name}</li>`).join('');ul.hidden=!r.length;ul.querySelectorAll('li').forEach(li=>{li.onclick=()=>{pid=li.dataset.id;q.value=li.textContent;ul.hidden=true;q.focus()};li.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();li.onclick()}}})},200)};
  box.querySelector('.btn').onclick=async()=>{if(!pid)return toast('Elige un producto de la lista');try{const r=id==='fc'?await api('/api/conteo',{method:'POST',body:JSON.stringify({product_id:pid,stock_sistema:box.querySelector('.s').value,stock_contado:box.querySelector('.k').value})}):await api('/api/devolucion',{method:'POST',body:JSON.stringify({product_id:pid,quantity:box.querySelector('.k').value,motivo:box.querySelector('.m').value})});toast(r.mensaje);vRegistro()}catch(e){toast(e.message)}}}}

/* ---------- COMPRAS ---------- */
async function vCompras(){const d=await api('/api/compras'),pv=d.proveedores_resumen,tot=d.proveedores.reduce((s,r)=>s+r.ventas,0);
 $('#main').innerHTML=hdr('Proveedores','2025')+
 `<div class="kpis">${kpi('Proveedores',N(pv.n),pv.paises+' países')+kpi('Peso de los 3 mayores',pv.top3_pct+' %')+kpi('Productos de baja vendidos',N(d.inactivos.productos),d.inactivos.pct+' % ventas','down')}</div>
 <div class="grid">${card('s7','Ventas por categoría','',barras(d.categorias.map(r=>[r.categoria,'£ '+corto(r.ventas),r.ventas])))}
 ${card('s5','Qué hacer','',acciones([['Concentrar compras en menos proveedores',''],['Adelantar pedidos de lo que crece',''],['Sacar del catálogo lo dado de baja','']]))}
 ${card('s6','Productos que crecen','',lista(d.tendencia.slice(0,5).map(r=>[r.product_name,'',`<span class="up">${P(100*(r.ult_90/r.prev_90-1))}</span>`])))}
 ${card('s6','Proveedores principales','',barras(d.proveedores.slice(0,6).map(r=>[r.proveedor,(100*r.ventas/tot).toFixed(1)+' %',r.ventas]),1)+
   det('Todos los proveedores',tbl([['Proveedor',r=>r.proveedor],['% ventas',r=>(100*r.ventas/tot).toFixed(1),'n'],['Margen',r=>(100*r.margen/r.ventas).toFixed(0)+' %','n']],d.proveedores)))}</div>`}
async function vPrecios(){const d=await api('/api/compras'),e=d.regresion_precio,o=d.optimizacion,s=d.escenario;
 $('#main').innerHTML=hdr('Precios y promociones','2025')+
 `<div class="kpis">${kpi('Ganancia con reparto sugerido',GBP(o.margen_neto_optimo),'+'+GBP(o.margen_neto_optimo-o.margen_neto_uniforme)+' vs reparto igual','up')+kpi('Si suben costos 10 %',GBP(-s.perdida),'3 mayores proveedores','down')+kpi('Efecto del precio en ventas','Casi nulo')}</div>
 <div class="grid">${card('s8','Reparto del presupuesto de promoción','',barras(o.reparto.map(r=>[r.categoria,'£ '+corto(r.presupuesto),r.presupuesto]))+det('Supuestos',`<p class="note">${o.supuesto}. Programación lineal.</p>`))}
 ${card('s4','¿Subir el precio baja las ventas?','',`<div class="resp">Casi no</div><p class="hacer">Qué hacer: <b>probar precios en pocas tiendas</b>.</p>`+det('Detalle técnico',`<p class="note">Regresión log-log: β = ${e.elasticidad}, p = ${e.p}, R² = ${e.r2}, ${N(e.n)} productos.</p>`))}</div>`}

/* ---------- GERENTE ---------- */
async function vGerente(){const d=await api('/api/gerente'),k=d.r.kpis,r=d.r,t=r.tiendas,q=r.calidad,riesgo=r.segmentos.find(s=>s.segmento.startsWith('En riesgo'));
 $('#main').innerHTML=hdr('Resumen','2025')+
 `<div class="kpis">${kpi('Ventas 2025',GM(k.ventas),P(k.crecimiento_pct)+' 2.º semestre',k.crecimiento_pct>0?'up':'down',null,d.mes.map(r=>r.ventas))+kpi('Margen bruto',k.margen_pct+' %')+kpi('Clientes',N(k.clientes))+kpi('Ticket promedio',GBP(k.ticket_promedio))}</div>
 <div class="grid">${card('s8','Ventas vs meta','','<div class="ch"><canvas id="m1"></canvas></div>')}
 ${card('s4','Decisiones prioritarias','',acciones([
   ['Validar tienda y vendedor en caja',`${q.problemas[0].pct} % de ventas mal asignadas`],
   ['Revisar el espacio de tiendas grandes',`×${t.m2_max_min} de tamaño, ventas iguales`],
   ['Recuperar clientes en riesgo',N(riesgo.clientes)+' clientes'],
   ['Rediseñar el programa de fidelidad','Todos los niveles gastan igual']]))}</div>`;
 lineaMeta('m1',d.mes)}
const TABLA_AMIGA={sales_raw_oltp:'Ventas',customers_master:'Clientes',store_locations:'Tiendas',products_catalog:'Productos',staff_records:'Empleados'};
const motivoAmigo=m=>String(m).replace('Gerente (manager_id) no existe en staff_records','Tienda con gerente que no figura en la lista de empleados');
async function vCalidad(){const d=await api('/api/gerente'),q=d.r.calidad,pr=q.problemas;
 $('#main').innerHTML=hdr('Calidad de datos','Revisión cada noche')+
 `<div class="kpis">${kpi('Ventas con alguna alerta',D1(q.ventas_con_algun_problema_pct)+' %','Se cargan igual: solo se marcan')+kpi('Tipos de alerta',N(pr.length))+kpi('Ventas descartadas','0','ninguna se pierde','up')}</div>
 <div class="grid">${card('s12','Problemas encontrados','% de registros de cada tabla con esta alerta',barras(pr.filter(x=>x.pct!=null).map(x=>[motivoAmigo(x.motivo)+' · '+(TABLA_AMIGA[x.tabla]||x.tabla),D1(x.pct)+' %',x.pct]),false,100)+
   det('Detalle técnico',tbl([['Tabla',x=>x.tabla],['Problema',x=>x.motivo],['Acción',x=>x.accion==='ADVERTENCIA'?'Se marca y se carga':x.accion],['Filas',x=>N(x.filas),'n']],pr)))}</div>`}
async function vAlternativas(){const [d,x]=await Promise.all([api('/api/gerente'),api('/api/decisiones')]),a=[...d.r.alternativas.tabla].sort((p,q)=>q.puntaje-p.puntaje);
 const usadas=new Set(x.decisiones.filter(r=>r.estado!=='Descartada').map(r=>r.alternativa)),kn=Object.fromEntries(x.kpis.map(k=>[k.id,k]));
 const val=(k,v)=>k==='margen_pct'?String(v.toFixed(1)).replace('.',',')+' %':GBP(v);
 const abiertas=x.decisiones.filter(r=>r.siguientes.length),cerradas=x.decisiones.filter(r=>!r.siguientes.length),pend=a.filter(r=>!usadas.has(r.alternativa));
 const fila=r=>`<li class="dec"><div class="dec-t"><b>${esc(r.alternativa)}</b><span>${esc(r.responsable)}${r.fecha_limite?' · hasta '+fecha(r.fecha_limite):''}${r.vencida?' · <b class="down">vencida</b>':''}</span></div>
   <div class="dec-k"><span>${esc(r.kpi_nombre)}: ${val(r.kpi,r.valor_inicial)} → <b>${val(r.kpi,r.valor_actual)}</b> (meta ${val(r.kpi,r.meta)})</span>
   <div class="prog" role="progressbar" aria-valuenow="${r.avance_pct}" aria-valuemin="0" aria-valuemax="100" aria-label="Avance hacia la meta"><span data-v="${r.avance_pct}"></span></div>
   <small class="${r.avance_real<0?'down':'mut'}">${r.avance_real<0?'Empeoró ':''}${Math.round(r.avance_real)} % de avance${r.medido?' · medido '+fecha(r.medido):''}</small></div>
   <div class="dec-a"><span class="pill e-${r.estado.replace(' ','')}">${r.estado}</span>${r.estado==='En curso'?`<button type="button" class="btn btn-sm" data-med="${r.decision_id}">Medir</button>`:''}${r.siguientes.length?r.siguientes.map(e=>`<button type="button" class="btn btn-sm${e==='Descartada'?' btn-ghost':' btn-primary'}" data-est="${r.decision_id}" data-e="${e}">${e==='En curso'?'Iniciar':e==='Hecha'?'Terminar':'Descartar'}</button>`).join(''):''}<button type="button" class="btn btn-sm btn-ghost" data-his="${r.decision_id}">Historial</button></div></li>`;
 $('#main').innerHTML=hdr('Decisiones','Elegir → aprobar → medir')+
 `<div class="kpis">${kpi('En seguimiento',N(abiertas.length),(n=>n===1?'1 vencida':n+' vencidas')(abiertas.filter(r=>r.vencida).length),abiertas.some(r=>r.vencida)?'down':'')+kpi('Por decidir',N(pend.length))+kpi('Cerradas',N(cerradas.length))}</div>
 <ol class="pasos" aria-label="Cómo funciona"><li><b>1</b> Elige una opción</li><li><b>2</b> Asigna responsable, fecha y meta</li><li><b>3</b> Mide el avance</li><li><b>4</b> Ciérrala</li></ol>
 <div class="grid">${card('s12','En seguimiento','',abiertas.length?`<ul class="decs">${abiertas.map(fila).join('')}</ul>`:'<p class="mut">Nada en seguimiento. Elige una opción abajo.</p>')}
 ${card('s12','Por decidir','Ordenadas por prioridad: 50 % rentabilidad, 25 % riesgo bajo, 25 % facilidad',pend.length?`<ol class="acc">${pend.map(r=>`<li><div><b>${esc(r.alternativa)}</b><span>Inversión ${GBP(r.inversion)} · beneficio ${GBP(r.beneficio)}/año · prioridad ${D1(r.puntaje)} de 5</span></div><button type="button" class="btn btn-sm btn-primary" data-alt="${a.indexOf(r)}">Configurar</button></li>`).join('')}</ol>`:'<p class="mut">Ya decidiste todas las opciones.</p>')+
   det('Ver matriz completa',tbl([['Alternativa',x=>x.alternativa],['Inversión',x=>GBP(x.inversion),'n'],['Beneficio/año',x=>GBP(x.beneficio),'n'],['Riesgo (1-5)',x=>x.riesgo,'n'],['Facilidad (1-5)',x=>x.facilidad,'n'],['Prioridad (1-5)',x=>D1(x.puntaje),'n']],a).replace('<table','<table class="matriz"'))}
 ${cerradas.length?card('s12','Cerradas','',`<ul class="decs">${cerradas.map(fila).join('')}</ul>`):''}</div>
 <p class="note">${esc(x.aviso_datos)}</p>
 <dialog id="dlg-dec" class="dlg"><form method="dialog" class="dlg-form"><h3 id="dec-t"></h3>
  <label for="dec-r">Responsable</label><input id="dec-r" class="form-control" required maxlength="100" placeholder="Ej. Jefe de compras">
  <label for="dec-f">Fecha límite</label><input id="dec-f" class="form-control" type="date">
  <label for="dec-k">¿Con qué número sabremos si funcionó?</label><select id="dec-k" class="form-select">${x.kpis.map(k=>`<option value="${k.id}">${esc(k.nombre)} (hoy ${val(k.id,k.actual)})</option>`).join('')}</select>
  <label for="dec-m">Meta a alcanzar</label><input id="dec-m" class="form-control" inputmode="decimal" required>
  <label for="dec-n">Nota (opcional)</label><input id="dec-n" class="form-control" maxlength="300">
  <div class="fila"><button value="cancel" formnovalidate class="btn">Cancelar</button><button value="ok" class="btn btn-primary">Aprobar e iniciar seguimiento</button></div></form></dialog>
 <dialog id="dlg-med" class="dlg"><form method="dialog" class="dlg-form"><h3>Registrar medición</h3><p class="mut sub13" id="med-t"></p>
  <label for="med-v">Valor medido hoy</label><input id="med-v" class="form-control" inputmode="decimal" required>
  <label for="med-n">De dónde sale (opcional)</label><input id="med-n" class="form-control" maxlength="300" placeholder="Ej. reporte de compras de marzo">
  <div class="fila"><button value="cancel" formnovalidate class="btn">Cancelar</button><button value="ok" class="btn btn-primary">Guardar</button></div></form></dialog>
 <dialog id="dlg-his" class="dlg"><h3>Historial</h3><div id="his-c"></div><div class="fila"><button type="button" class="btn" id="his-x">Cerrar</button></div></dialog>`;
 document.querySelectorAll('.prog span[data-v]').forEach(e=>e.style.width=e.dataset.v+'%');
 const dlg=$('#dlg-dec');let elegida=null,medir=null;
 const sugerir=()=>{const k=kn[$('#dec-k').value];$('#dec-m').value=String(+(k.actual*(k.id==='margen_pct'?1.02:1.05)).toFixed(k.id==='margen_pct'?1:0)).replace('.',',')};
 $('#dec-k').onchange=sugerir;
 document.querySelectorAll('[data-alt]').forEach(b=>b.onclick=()=>{elegida=a[+b.dataset.alt];$('#dec-t').textContent=elegida.alternativa;sugerir();dlg.showModal();$('#dec-r').focus()});
 dlg.onclose=async()=>{if(dlg.returnValue!=='ok'||!elegida)return;try{const r=await api('/api/decisiones',{method:'POST',body:JSON.stringify({alternativa:elegida.alternativa,responsable:$('#dec-r').value,fecha_limite:$('#dec-f').value,kpi:$('#dec-k').value,meta:$('#dec-m').value,nota:$('#dec-n').value})});toast(r.mensaje);vAlternativas()}catch(e){toast(e.message)}};
 const dm=$('#dlg-med');document.querySelectorAll('[data-med]').forEach(b=>b.onclick=()=>{medir=x.decisiones.find(r=>r.decision_id==b.dataset.med);$('#med-t').textContent=medir.alternativa+' · '+medir.kpi_nombre;$('#med-v').value='';dm.showModal()});
 dm.onclose=async()=>{if(dm.returnValue!=='ok'||!medir)return;try{const r=await api(`/api/decisiones/${medir.decision_id}/medicion`,{method:'POST',body:JSON.stringify({valor:$('#med-v').value,nota:$('#med-n').value})});toast(r.mensaje);vAlternativas()}catch(e){toast(e.message)}};
 document.querySelectorAll('[data-est]').forEach(b=>b.onclick=async()=>{const e=b.dataset.e;let c='';if(e==='Descartada'){c=prompt('¿Por qué se descarta? (queda en el historial)')||'';if(!c)return}
   try{await api(`/api/decisiones/${b.dataset.est}/estado`,{method:'POST',body:JSON.stringify({estado:e,comentario:c})});toast('Estado: '+e);vAlternativas()}catch(err){toast(err.message)}});
 const dh=$('#dlg-his');$('#his-x').onclick=()=>dh.close();
 document.querySelectorAll('[data-his]').forEach(b=>b.onclick=async()=>{const h=await api(`/api/decisiones/${b.dataset.his}/historial`);
   $('#his-c').innerHTML='<h4>Estados</h4>'+(h.eventos.length?tbl([['Fecha',r=>r.fecha],['Cambio',r=>(r.estado_antes||'—')+' → '+r.estado_nuevo],['Por',r=>r.usuario],['Motivo',r=>r.comentario||'']],h.eventos):'<p class="mut">Sin cambios registrados.</p>')+
   '<h4>Mediciones</h4>'+(h.mediciones.length?tbl([['Fecha',r=>r.fecha],['Valor',r=>N(r.valor),'n'],['Origen',r=>r.origen],['Nota',r=>r.nota||'']],h.mediciones):'<p class="mut">Sin mediciones.</p>');dh.showModal()})}
async function vClientes(){const d=await api('/api/gerente'),s=d.r.segmentos,f=d.r.fidelidad,acc={'Campeones':'VIP y preventas','En riesgo (eran buenos)':'Llamada + descuento','Necesitan atención':'Correo con novedades','Nuevos / prometedores':'Incentivo 2.ª compra','Perdidos':'Campaña masiva barata'};
 $('#main').innerHTML=hdr('Clientes',N(d.r.kpis.clientes)+' clientes')+
 `<div class="kpis">${kpi('Clientes que vuelven',String(d.r.fin_mkt.retencion_pct).replace('.',',')+' %','compraron más de una vez')+kpi('Valor de un cliente',GBP(d.r.fin_mkt.clv))+kpi('Gasto anual',GBP(d.r.fin_mkt.gasto_anual_cliente))+kpi('Top 20 % clientes',d.r.pct_ventas_top20_clientes+' %','de las ventas')+kpi('Frecuencia',d.r.fin_mkt.frecuencia_media+' compras/año')}</div>
 <div class="grid">${card('s5','Ventas por grupo','','<div class="ch"><canvas id="r1"></canvas></div>')}
 ${card('s7','Qué hacer con cada grupo','',lista(s.map(x=>[x.segmento,acc[x.segmento]||'',x.pct_ventas+' %']))+det('Tabla completa',tbl([['Grupo',x=>x.segmento],['Clientes',x=>N(x.clientes),'n'],['% ventas',x=>x.pct_ventas+' %','n'],['Días sin comprar',x=>N(x.recencia_media),'n']],s)))}
 ${card('s12','Gasto por nivel de fidelidad','',barras(f.map(x=>[x.nivel,GBP(x.ventas_por_cliente),x.ventas_por_cliente]),1))}</div>`;
 const pal=[C.a,C.c,C.b,C.w,C.s];chart('r1',{type:'doughnut',data:{labels:s.map(x=>x.segmento),datasets:[{data:s.map(x=>x.pct_ventas),backgroundColor:pal,borderWidth:0}]},options:{maintainAspectRatio:false,cutout:'70%',plugins:{legend:{position:'bottom',align:'start'}}}})}
async function vModelos(){const d=await api('/api/gerente'),a=d.r.regresion_tiendas,e=d.r.regresion_precio,g=d.r.regresion_diaria;
 const q=(t,r,hacer,tt)=>card('s4',t,'',`<div class="resp">${r}</div><p class="hacer">${hacer}</p>`+det('Detalle técnico',`<p class="note">${tt}</p>`));
 const ms=[...d.mercados].sort((a,b)=>b.por_m2-a.por_m2);
 $('#main').innerHTML=hdr('Análisis','2025')+
 `<div class="kpis">${kpi('Lo que mueve las ventas','El mes','explica el '+Math.round(a.r2*100)+' %')+kpi('Tamaño de tienda',a.p_m2<.05?'Influye':'No influye')+kpi('Precio',e.p<.05?'Influye':'No influye')+kpi('Productos con 80 % de ventas',d.r.pareto_productos.pct_productos_80_ventas+' %')+kpi('Variación entre vendedores',d.r.empleados.cv_pct+' %')}</div>
 <div class="grid">${q('¿Tiendas grandes venden más?','No','No agrandar tiendas.','Regresión ventas = m² + mes; R² = '+a.r2+', p(m²) = '+a.p_m2)}
 ${q('¿El precio cambia las ventas?','Casi no','Probar precios en pocas tiendas.','Regresión log-log; β = '+e.elasticidad+', p = '+e.p)}
 ${q('¿Hay días de más venta?','No','Personal parejo toda la semana.','Día + tendencia; R² = '+g.r2+', variación '+g.cv_diario_pct+' %')}
 ${card('s12','Venta por m² de cada tienda','',barras(ms.map(x=>[x.mercado.replace('Elite Retail - ',''),'£ '+corto(x.por_m2),x.por_m2])))}</div>`}

/* ---------- ADMIN ---------- */
async function vAdmin(){const d=await api('/api/admin'),u=d.bitacora[0]||{};
 $('#main').innerHTML=hdr('Estado del sistema','Carga diaria 02:00')+
 `<div class="kpis">${kpi('Última carga',u.estado||'—',esc(u.inicio||''),u.estado==='OK'?'up':'down')+kpi('Ventas en el DW',N(d.tablas.find(t=>t.tabla==='fact_ventas')?.filas||0))+kpi('Pendientes',d.pendientes.conteos+d.pendientes.devoluciones,'registros de tienda')}</div>
 <div class="grid">${card('s12','Cargas recientes','',`<button class="btn btn-primary mb-3" id="run">Ejecutar carga ahora</button>`+tbl([['#',r=>r.carga_id],['Inicio',r=>r.inicio],['Estado',r=>`<b class="${r.estado==='OK'?'up':'down'}">${r.estado}</b>`],['Cargadas',r=>N(r.filas_cargadas||0),'n'],['Rechazadas',r=>N(r.filas_rechazadas||0),'n']],d.bitacora.slice(0,5))+
   det('Bitácora, calidad y tablas',tbl([['#',r=>r.carga_id],['Inicio',r=>r.inicio],['Estado',r=>r.estado],['Detalle',r=>(r.mensaje||'').slice(0,80)]],d.bitacora)+'<h4>Control de calidad</h4>'+tbl([['Motivo',r=>r.motivo],['Acción',r=>r.accion],['Filas',r=>N(r.filas),'n']],d.rechazos)+'<h4>Tablas del DW</h4>'+tbl([['Tabla',r=>r.tabla],['Filas',r=>N(r.filas),'n']],d.tablas)+'<p class="note">Si algo falla, el sistema vuelve en máx. 4 h y se pierde como mucho 1 día de datos (respaldo diario). Repetir la carga no duplica datos. <small>(ISO 22301: RTO 4 h · RPO 24 h)</small></p>'))}</div>`;
 $('#run').onclick=async()=>{$('#run').textContent='Ejecutando…';$('#run').disabled=true;try{const r=await api('/api/admin/etl',{method:'POST'});toast(r.salida.split('\n').pop());vAdmin()}catch(e){toast(e.message);$('#run').textContent='Ejecutar carga ahora';$('#run').disabled=false}}}

/* ---------- sesión ---------- */
document.querySelectorAll('.roles button').forEach(b=>b.onclick=()=>{$('#lu').value=b.dataset.u;$('#lp').focus()});
$('#fl').onsubmit=async e=>{e.preventDefault();try{start(await api('/api/login',{method:'POST',body:JSON.stringify({usuario:$('#lu').value,clave:$('#lp').value})}))}catch(x){$('#le').textContent=x.message}};
$('#out').onclick=async()=>{window.umaSalir&&umaSalir();await api('/api/logout',{method:'POST'});location.reload()};
api('/api/yo').then(start).catch(()=>{});
// CSP estricta: los anchos de las barras se aplican por JS (CSSOM), no con atributos style
const coma=r=>{const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.nodeValue.replace(/(^|[^\d.,:\-])(\d+)\.(\d{1,2})(?![\d.])/g,'$1$2,$3');if(t!==n.nodeValue)n.nodeValue=t}};
new MutationObserver(()=>{const mm=$('#main');if(mm)coma(mm);document.querySelectorAll('[data-w]').forEach(e=>{e.style.width=e.dataset.w+'%';e.removeAttribute('data-w')});
 // WCAG 1.1.1: cada gráfico es una imagen con el título de su tarjeta como texto alternativo
 document.querySelectorAll('canvas:not([role])').forEach(c=>{const t=c.closest('.card')?.querySelector('h3,.card-title,h4');c.setAttribute('role','img');c.setAttribute('aria-label','Gráfico: '+(t?t.textContent:'datos'))})}).observe(document.body,{childList:true,subtree:true});
