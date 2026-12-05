const $=s=>document.querySelector(s), api=async(u,o={})=>{const r=await fetch(u,{headers:{'Content-Type':'application/json','X-CSRF-Token':(U&&U.csrf)||''},...o});const j=await r.json();if(!r.ok)throw new Error(j.error||'Error');return j};
const GBP=n=>n==null?'—':'£ '+Math.round(n).toLocaleString('es-ES'), N=n=>Math.round(n).toLocaleString('es-ES'), P=n=>(n>0?'+':'')+n.toFixed(1)+' %';
const GM=n=>Math.abs(n)>=1e7?'£ '+(n/1e6).toLocaleString('es-ES',{maximumFractionDigits:0})+' millones':GBP(n);
const ym=k=>{const m=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];return m[k%100-1]+' '+String(Math.floor(k/100)).slice(2)};
const toast=t=>{const e=$('#toast');e.textContent=t;e.classList.add('on');setTimeout(()=>e.classList.remove('on'),3200)};
Chart.defaults.font.family=getComputedStyle(document.body).fontFamily;Chart.defaults.font.size=12;Chart.defaults.color='#63636b';Chart.defaults.borderColor='#efefec';Chart.defaults.plugins.legend.labels.boxWidth=10;Chart.defaults.animation=matchMedia('(prefers-reduced-motion: reduce)').matches?false:{duration:250,easing:'easeOutQuart'};
const C={a:'#b45309',b:'#52525b',g:'#15803d',w:'#a1a1aa',r:'#b91c1c',s:'#e4e4e7',c:'#f59e0b'}, charts=[];
const chart=(id,cfg)=>{const c=new Chart(document.getElementById(id),cfg);charts.push(c);return c};
const kill=()=>{while(charts.length)charts.pop().destroy()};
const kpi=(t,v,s='',cls='',pct=null)=>`<div class="kpi"><span>${t}</span><b>${v}</b><small class="${cls}">${s}</small>${pct==null?'':`<div class="prog${pct>=100?' ok':''}"><i data-w="${Math.min(100,pct)}"></i></div>`}</div>`;
const card=(span,t,sub,body)=>`<div class="card ${span}"><div class="card-body"><h3>${t}</h3>${sub?`<div class="sub">${sub}</div>`:'<div class="sub"></div>'}${body}</div></div>`;
const esc=v=>typeof v==='string'?v.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])):v;
const limpio=r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,esc(v)]));
const tbl=(cols,rows)=>`<div class="table-responsive"><table class="table table-sm table-vcenter"><tr>${cols.map(c=>`<th class="${c[2]||''}">${c[0]}</th>`).join('')}</tr>${rows.map(limpio).map(r=>`<tr>${cols.map(c=>`<td class="${c[2]||''}">${c[1](r)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const hdr=(t,eyebrow,lead)=>`<div class="top"><div class="eyebrow">${eyebrow}</div><h1>${t}</h1>${lead?`<p class="lead">${lead}</p>`:''}</div>`;
// lista simple: [título, detalle, valor, barra%]
const lista=items=>`<ul class="lista">${items.map(([t,d,v,b])=>`<li><div class="t"><b>${esc(String(t))}</b>${d?`<small>${d}</small>`:''}</div>${b==null?'':`<div class="bar"><i data-w="${b}"></i></div>`}<div class="v">${v??''}</div></li>`).join('')}</ul>`;
// acciones numeradas: [qué hacer, por qué]
const acciones=items=>`<ol class="acc">${items.map(([a,p])=>`<li><b>${a}</b><span>${p}</span></li>`).join('')}</ol>`;
const det=(t,html)=>`<details class="det"><summary>${t}</summary><div>${html}</div></details>`;
const tec=t=>`<div class="note">Detalle técnico: ${t}</div>`;
const corto=n=>{const a=Math.abs(n);return a>=1e6?(n/1e6).toFixed(a>=1e8?0:1)+' M':a>=1e3?Math.round(n/1e3)+' k':String(n)};
const ejeGBP={ticks:{callback:v=>'£ '+corto(v),maxRotation:0,maxTicksLimit:6}};
const barCfg=(labels,data,color=C.a,h=false,extra={})=>({type:'bar',data:{labels,datasets:[{data,backgroundColor:color,borderRadius:4,maxBarThickness:18}]},options:{maintainAspectRatio:false,indexAxis:h?'y':'x',plugins:{legend:{display:false}},scales:{x:{grid:{display:false},...(h?ejeGBP:{})},y:{grid:{display:!h},border:{display:false},...(h?{}:ejeGBP)}},...extra}});
const lineaMeta=(id,m,tipo='bar')=>chart(id,{type:tipo,data:{labels:m.map(r=>ym(r.tiempo_key)),datasets:[{label:'Ventas',data:m.map(r=>r.ventas),backgroundColor:tipo==='bar'?C.a:'rgba(180,83,9,.08)',borderColor:C.a,borderRadius:4,maxBarThickness:22,fill:tipo!=='bar',tension:.3,pointRadius:0},{label:'Meta',type:'line',data:m.map(r=>r.meta),borderColor:'#a1a1aa',borderDash:[5,4],pointRadius:0,borderWidth:1.5}]},options:{maintainAspectRatio:false,plugins:{legend:{position:'bottom',align:'start'}},scales:{x:{grid:{display:false},ticks:{maxRotation:0,autoSkipPadding:8}},y:{border:{display:false},...ejeGBP}}}});

const VISTAS={
 vendedor:{niv:'Nivel operativo',tabs:[['Mi desempeño',vVendedor]]},
 encargado:{niv:'Nivel operativo / táctico',tabs:[['Mi tienda',vEncargado],['Registrar',vRegistro]]},
 compras:{niv:'Nivel táctico',tabs:[['Proveedores',vCompras],['Precios',vPrecios]]},
 gerente:{niv:'Nivel estratégico',tabs:[['Resumen',vGerente],['Clientes',vClientes],['Decisiones',vAlternativas],['Análisis',vModelos],['Calidad de datos',vCalidad]]},
 admin:{niv:'Nivel técnico · continuidad',tabs:[['Estado del sistema',vAdmin]]}};
let U=null;
async function start(u){U=u;$('#login').style.display='none';$('#app').style.display='grid';$('#wrol').textContent=u.rol;$('#wnom').textContent=u.nombre;$('#wniv').textContent=VISTAS[u.rol].niv;
 $('#nav').innerHTML=VISTAS[u.rol].tabs.map((t,i)=>`<button type="button" data-i="${i}" class="${i?'':'on'}"${i?'':' aria-current="page"'}>${t[0]}</button>`).join('');
 $('#nav').querySelectorAll('button').forEach(b=>b.onclick=()=>{const a=$('#nav .on');a.classList.remove('on');a.removeAttribute('aria-current');b.classList.add('on');b.setAttribute('aria-current','page');go(+b.dataset.i).then(()=>$('#main').focus())});go(0)}
async function go(i){kill();$('#main').innerHTML='<div class="mut" role="status">Cargando…</div>';try{await VISTAS[U.rol].tabs[i][1]()}catch(e){$('#main').innerHTML=`<div class="insight b">${esc(e.message)}</div>`}const m=$('#main');m.classList.remove('entra');void m.offsetWidth;m.classList.add('entra')}

/* ---------- VENDEDOR ---------- */
async function vVendedor(){const d=await api('/api/vendedor'),a=d.actual,cum=a?100*a.ventas/a.meta:0;
 $('#main').innerHTML=hdr('Mi desempeño','James Perkins · Cajero · East Jamesbury',`En diciembre llevas el <b>${cum.toFixed(0)} %</b> de tu meta${cum>=100?': ¡meta cumplida!':'.'} Datos hasta ${d.corte}.`)+
 `<div class="kpis">${kpi('Ventas de diciembre',GBP(a.ventas),'meta '+GBP(a.meta),cum>=100?'up':'',cum)+kpi('Ventas realizadas',N(a.facturas))+kpi('Clientes atendidos',N(a.clientes))}</div>
 <div class="grid">${card('s8','Ventas de cada mes frente a la meta','','<div class="ch"><canvas id="g1"></canvas></div>')}
 ${card('s4','Llama esta semana','Te compraron y hace más de 60 días que no vuelven',lista(d.llamar.slice(0,6).map(r=>['Cliente '+r.customer_id,r.dias_sin_comprar+' días sin comprar',GBP(r.total)]))+
   det('Ver mis mejores clientes y productos',`<h4>Mejores clientes</h4>${tbl([['Cliente',r=>r.customer_id],['País',r=>r.country],['Nivel',r=>r.nivel],['Total',r=>GBP(r.total),'n']],d.clientes_top)}<h4>Lo que más vendo (3 meses)</h4>${tbl([['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.productos)}`))}</div>`;
 lineaMeta('g1',d.mes)}

/* ---------- ENCARGADO ---------- */
async function vEncargado(){const d=await api('/api/encargado'),last=d.mes.find(r=>r.tiempo_key===202512)||{},cum=100*last.ventas/last.meta;
 $('#main').innerHTML=hdr(d.mercado.replace('Elite Retail - ',''),'Mi tienda · Encargado',`La tienda va al <b>${cum.toFixed(0)} %</b> de la meta de diciembre. Datos hasta ${d.corte}.`)+
 `<div class="kpis">${kpi('Ventas de diciembre',GBP(last.ventas),'meta '+GBP(last.meta),cum>=100?'up':'',cum)+kpi('Margen bruto',GBP(last.margen))+kpi('Exactitud de inventario',d.exactitud==null?'Sin conteos':d.exactitud+' %','objetivo: 98 % o más')}</div>
 <div class="grid">${card('s8','Ventas de cada mes frente a la meta','La meta es el promedio de la tienda + 5 %','<div class="ch"><canvas id="e1"></canvas></div>')}
 ${card('s4','Que no falten en el estante','Los que más salen por semana',lista(d.rotacion.slice(0,6).map(r=>[r.product_name,r.sku_code,N(r.por_semana)+' /sem']))+
   det('Ver conteos y devoluciones',`<h4>Últimos conteos</h4>${d.conteos.length?tbl([['Fecha',r=>r.fecha.slice(0,10)],['Producto',r=>r.product_name],['Diferencia',r=>`<b class="${r.diferencia<0?'down':''}">${r.diferencia}</b>`,'n']],d.conteos):'<p class="mut">Todavía no hay conteos.</p>'}<h4>Devoluciones</h4>${d.devoluciones.length?tbl([['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.devoluciones):'<p class="mut">Todavía no hay devoluciones.</p>'}`))}</div>`;
 lineaMeta('e1',d.mes,'line')}
async function vRegistro(){const d=await api('/api/encargado');
 const f=(id,extra)=>`<div class="form" id="${id}"><div class="sug"><label for="${id}-q">Producto</label><input id="${id}-q" class="form-control q" autocomplete="off" placeholder="Escribe el código o el nombre"><ul hidden></ul></div>${extra}<button class="btn btn-primary">Guardar</button></div>`;
 $('#main').innerHTML=hdr('Registrar en la tienda',d.mercado.replace('Elite Retail - ',''),'Lo que guardes aparece en los tableros al día siguiente.')+
 `<div class="grid">${card('s6','Conteo de inventario','Lo que dice el sistema y lo que hay en el estante',f('fc','<div><label for="fc-s">Según el sistema</label><input id="fc-s" class="form-control s" type="number" min="0"></div><div><label for="fc-k">Contado</label><input id="fc-k" class="form-control k" type="number" min="0"></div>'))}
 ${card('s6','Devolución','Producto que el cliente devolvió',f('fd','<div><label for="fd-k">Cantidad</label><input id="fd-k" class="form-control k" type="number" min="1" value="1"></div><div><label for="fd-m">Motivo</label><select id="fd-m" class="form-select m"><option>Producto dañado</option><option>No era lo pedido</option><option>Llegó tarde</option><option>Cliente cambió de opinión</option></select></div>'))}
 ${card('s12','Lo último que se registró','',d.conteos.length||d.devoluciones_registradas.length?lista([...d.conteos.slice(0,4).map(r=>[r.product_name,'Conteo · '+esc(r.registrado_por),`<span class="${r.diferencia<0?'down':''}">${r.diferencia>0?'+':''}${r.diferencia}</span>`]),...d.devoluciones_registradas.slice(0,4).map(r=>[r.product_name,'Devolución · '+esc(r.motivo),r.quantity+' u.'])]):'<p class="mut">Todavía no registraste nada.</p>')}</div>`;
 for(const id of['fc','fd']){const box=$('#'+id),q=box.querySelector('.q'),ul=box.querySelector('ul');let pid=null,t;
  q.oninput=()=>{pid=null;clearTimeout(t);t=setTimeout(async()=>{if(q.value.length<2){ul.hidden=true;return}const r=await api('/api/producto?q='+encodeURIComponent(q.value));ul.setAttribute('role','listbox');ul.innerHTML=r.map(limpio).map(p=>`<li role="option" tabindex="0" data-id="${p.product_id}">${p.sku_code} · ${p.product_name}</li>`).join('');ul.hidden=!r.length;ul.querySelectorAll('li').forEach(li=>{li.onclick=()=>{pid=li.dataset.id;q.value=li.textContent;ul.hidden=true;q.focus()};li.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();li.onclick()}}})},200)};
  box.querySelector('.btn').onclick=async()=>{if(!pid)return toast('Elige un producto de la lista');try{const r=id==='fc'?await api('/api/conteo',{method:'POST',body:JSON.stringify({product_id:pid,stock_sistema:box.querySelector('.s').value,stock_contado:box.querySelector('.k').value})}):await api('/api/devolucion',{method:'POST',body:JSON.stringify({product_id:pid,quantity:box.querySelector('.k').value,motivo:box.querySelector('.m').value})});toast(r.mensaje);vRegistro()}catch(e){toast(e.message)}}}}

/* ---------- COMPRAS ---------- */
async function vCompras(){const d=await api('/api/compras'),pv=d.proveedores_resumen,tot=d.proveedores.reduce((s,r)=>s+r.ventas,0);
 $('#main').innerHTML=hdr('Proveedores y categorías','Jefe de compras',`Compramos a <b>${pv.n} proveedores en ${pv.paises} países</b> y ninguno pesa más del 2 %: hay espacio para negociar mejor.`)+
 `<div class="kpis">${kpi('Proveedores',N(pv.n),'en '+pv.paises+' países')+kpi('Peso de los 3 mayores',pv.top3_pct+' %','de las ventas')+kpi('Productos dados de baja que se venden',N(d.inactivos.productos),d.inactivos.pct+' % de las ventas','down')}</div>
 <div class="grid">${card('s7','Ventas por categoría','','<div class="ch"><canvas id="c1"></canvas></div>')}
 ${card('s5','Qué hacer',''
   ,acciones([['Concentrar compras en menos proveedores','Hoy son '+pv.n+'; menos proveedores = mejor precio y menos riesgo.'],['Adelantar pedidos de lo que acelera',d.tendencia.length+' productos venden más que el trimestre anterior.'],['Limpiar el catálogo',N(d.inactivos.productos)+' productos “de baja” se siguen vendiendo.']]))}
 ${card('s6','Productos que se venden más que antes','Oct–dic frente a jul–sep',lista(d.tendencia.slice(0,5).map(r=>[r.product_name,N(r.prev_90)+' → '+N(r.ult_90)+' unidades',`<span class="up">${P(100*(r.ult_90/r.prev_90-1))}</span>`])))}
 ${card('s6','Proveedores principales','Parte de las ventas y margen',lista(d.proveedores.slice(0,5).map(r=>[r.proveedor,'margen '+(100*r.margen/r.ventas).toFixed(0)+' %',(100*r.ventas/tot).toFixed(1)+' %',100*r.ventas/d.proveedores[0].ventas]))+
   det('Ver todos los proveedores y productos',tbl([['Proveedor',r=>r.proveedor],['% ventas',r=>(100*r.ventas/tot).toFixed(1),'n'],['Margen',r=>(100*r.margen/r.ventas).toFixed(0)+' %','n']],d.proveedores)+`<h4>Productos que más venden</h4><p class="mut">Hace falta el ${d.pareto.pct_productos_80_ventas} % de los productos para llegar al 80 % de las ventas: no hay productos estrella.</p>`+tbl([['Producto',r=>r.product_name],['Ventas',r=>GBP(r.ventas),'n']],d.pareto.top10)))}</div>`;
 chart('c1',barCfg(d.categorias.map(r=>r.categoria),d.categorias.map(r=>r.ventas),C.a,true))}
async function vPrecios(){const d=await api('/api/compras'),e=d.regresion_precio,o=d.optimizacion,s=d.escenario;
 $('#main').innerHTML=hdr('Precios y promociones','Jefe de compras','El precio casi no cambia cuánto se vende. Conviene poner el dinero de promoción donde más rinde.')+
 `<div class="kpis">${kpi('Ganancia con el reparto sugerido',GBP(o.margen_neto_optimo),'repartiendo igual: '+GBP(o.margen_neto_uniforme),'up')+kpi('Si los 3 mayores suben costos 10 %',GBP(-s.perdida),'el margen baja a '+s.margen_pct_nuevo+' %','down')}</div>
 <div class="grid">${card('s7','Cómo repartir £ '+N(o.presupuesto)+' de promoción','Las barras naranjas reciben la mayor parte','<div class="ch"><canvas id="o1"></canvas></div><div class="note">Supuesto: '+o.supuesto+'.</div>'+tec('programación lineal'))}
 ${card('s5','¿Subir el precio baja las ventas?','Analizados '+N(e.n)+' productos',`<div class="resp">Casi nada.</div><p class="mut">Subir o bajar el precio apenas mueve las unidades vendidas.</p>`+'<p class="hacer">Qué hacer: <b>probar precios en pocas tiendas</b> y comparar con las demás.</p>'+tec('regresión log(unidades) = β·log(precio); β = '+e.elasticidad+', p = '+e.p+', R² = '+e.r2))}</div>`;
 chart('o1',barCfg(o.reparto.map(r=>r.categoria),o.reparto.map(r=>r.presupuesto),o.reparto.map(r=>r.presupuesto>25000?C.a:C.s),true))}

/* ---------- GERENTE ---------- */
async function vGerente(){const d=await api('/api/gerente'),k=d.r.kpis,r=d.r,t=r.tiendas,q=r.calidad,riesgo=r.segmentos.find(s=>s.segmento.startsWith('En riesgo'));
 $('#main').innerHTML=hdr('Resumen del año','Gerencia general',`Vendimos <b>${GM(k.ventas)}</b> en 2025 y el segundo semestre ${k.crecimiento_pct>=0?'creció':'cayó'} ${Math.abs(k.crecimiento_pct).toFixed(1)} %. Lo urgente no es vender más: es medir bien.`)+
 `<div class="kpis">${kpi('Ventas 2025',GM(k.ventas),N(k.transacciones)+' ventas')+kpi('Crecimiento',P(k.crecimiento_pct),'2.º semestre frente al 1.º',k.crecimiento_pct>0?'up':'down')+kpi('Margen bruto',k.margen_pct+' %')+kpi('Clientes',N(k.clientes),'compra promedio '+GBP(k.ticket_promedio))}</div>
 <div class="grid">${card('s7','Ventas de cada mes frente a la meta','Ventas muy parejas todo el año','<div class="ch"><canvas id="m1"></canvas></div>')}
 ${card('s5','Decisiones prioritarias','Ordenadas por impacto',acciones([
   ['Validar tienda y vendedor en la caja',`El ${q.problemas[0].pct} % de las ventas lo registra personal de otra tienda.`],
   ['Revisar el espacio de las tiendas grandes',`Tiendas ${t.m2_max_min} veces más grandes venden casi lo mismo.`],
   ['Recuperar clientes que se están yendo',`${N(riesgo.clientes)} buenos clientes dejaron de comprar.`],
   ['Rediseñar el programa de fidelidad','Todos los niveles gastan lo mismo: hoy no motiva.']]))}</div>`;
 lineaMeta('m1',d.mes)}
async function vCalidad(){const d=await api('/api/gerente'),q=d.r.calidad,max=Math.max(...q.problemas.map(x=>x.pct||0));
 $('#main').innerHTML=hdr('Calidad de los datos','Gerencia general',`El <b>${q.ventas_con_algun_problema_pct} %</b> de las ventas tiene algún dato a revisar. Igual se cuentan en los totales: se marcan para corregir el sistema de ventas.`)+
 `<div class="grid">${card('s12','Qué se encontró','Porcentaje de ventas afectadas',lista(q.problemas.filter(x=>x.pct!=null).map(x=>[x.motivo,x.accion==='ADVERTENCIA'?'Se cuenta y se marca':'No se carga',x.pct+' %',100*x.pct/max]))+
   det('Ver tabla técnica',tbl([['Tabla',x=>x.tabla],['Problema',x=>x.motivo],['Acción',x=>x.accion],['Filas',x=>N(x.filas),'n'],['%',x=>x.pct==null?'':x.pct+' %','n']],q.problemas)))}</div>`}
async function vAlternativas(){const d=await api('/api/gerente'),f=d.r.fin_mkt,a=d.r.alternativas,s=d.r.escenario_costo_10,top=a.tabla[0],mx=Math.max(...a.tabla.map(x=>x.puntaje));
 $('#main').innerHTML=hdr('¿En qué invertir?','Gerencia general',`La mejor opción es <b>${esc(top.alternativa.toLowerCase())}</b>: cuesta ${GBP(top.inversion)} y deja ${GM(top.beneficio)} al año, con poco riesgo.`)+
 `<div class="grid">${card('s7','Alternativas ordenadas','Puntaje de 1 a 5: rentabilidad, riesgo y facilidad',lista(a.tabla.map(x=>[x.alternativa,'Invertir '+GBP(x.inversion)+' · gana '+GBP(x.beneficio)+' al año',x.puntaje.toFixed(1),100*x.puntaje/mx]))+
   det('Ver matriz completa y supuestos',tbl([['Alternativa',x=>x.alternativa],['Inversión',x=>GBP(x.inversion),'n'],['Beneficio anual',x=>GBP(x.beneficio),'n'],['ROI',x=>N(x.roi_pct)+' %','n'],['Riesgo',x=>x.riesgo,'n'],['Facilidad',x=>x.facilidad,'n'],['Puntaje',x=>x.puntaje.toFixed(2),'n']],a.tabla)+`<p class="note">${a.tabla.map(x=>'<b>'+esc(x.alternativa)+':</b> '+esc(x.supuesto)).join('<br>')}</p><p class="note">Puntaje = 50 % rentabilidad + 25 % riesgo bajo + 25 % facilidad.</p>`))}
 ${card('s5','Números del negocio','',lista([['Margen bruto','',f.margen_bruto_pct+' %'],['Gasto anual por cliente',f.frecuencia_media+' compras al año',GBP(f.gasto_anual_cliente)],['Clientes que vuelven','compraron en los dos semestres',f.retencion_pct+' %'],['Valor de un cliente','lo que deja en toda su relación',GBP(f.clv)],['Si suben 10 % los costos','3 proveedores principales',`<span class="down">${GBP(-s.perdida)}</span>`]]))}</div>`}
async function vClientes(){const d=await api('/api/gerente'),s=d.r.segmentos,f=d.r.fidelidad,acc={'Campeones':'Programa VIP y preventas','En riesgo (eran buenos)':'Llamada del vendedor + descuento','Necesitan atención':'Correo con novedades','Nuevos / prometedores':'Incentivo para la 2.ª compra','Perdidos':'Solo campañas masivas baratas'};
 $('#main').innerHTML=hdr('Clientes','Gerencia general',`${N(d.r.kpis.clientes)} clientes en 5 grupos. Los <b>campeones</b> son el ${s[0].pct_clientes} % y dejan el ${s[0].pct_ventas} % de las ventas.`)+
 `<div class="grid">${card('s5','Ventas por grupo','','<div class="ch"><canvas id="r1"></canvas></div>')}
 ${card('s7','Qué hacer con cada grupo','',lista(s.map(x=>[x.segmento,acc[x.segmento]||'',x.pct_ventas+' % ventas']))+det('Ver tabla completa',tbl([['Grupo',x=>x.segmento],['Clientes',x=>N(x.clientes),'n'],['% clientes',x=>x.pct_clientes+' %','n'],['% ventas',x=>x.pct_ventas+' %','n'],['Días sin comprar',x=>N(x.recencia_media),'n']],s)+tec('segmentación RFM (recencia, frecuencia, monto) por cuartiles')))}
 ${card('s12','El programa de fidelidad no cambia el gasto','Gasto promedio por cliente según su nivel','<div class="ch"><canvas id="r2"></canvas></div>')}</div>`;
 const pal=[C.a,C.c,C.b,C.w,C.s];chart('r1',{type:'doughnut',data:{labels:s.map(x=>x.segmento),datasets:[{data:s.map(x=>x.pct_ventas),backgroundColor:pal,borderWidth:0}]},options:{maintainAspectRatio:false,cutout:'68%',plugins:{legend:{position:'bottom',align:'start'}}}});
 chart('r2',barCfg(f.map(x=>x.nivel),f.map(x=>x.ventas_por_cliente),C.b))}
async function vModelos(){const d=await api('/api/gerente'),a=d.r.regresion_tiendas,e=d.r.regresion_precio,g=d.r.regresion_diaria;
 const q=(t,r,txt,hacer,tt)=>card('s4',t,'',`<div class="resp">${r}</div><p class="mut">${txt}</p>`+`<p class="hacer">Qué hacer: <b>${hacer}</b></p>`+tec(tt));
 $('#main').innerHTML=hdr('Qué explica las ventas','Gerencia general','Tres preguntas que respondimos con los datos del año.')+
 `<div class="grid">${q('¿Las tiendas grandes venden más?','No.','El tamaño no explica las ventas.','No agrandar tiendas esperando vender más','regresión ventas = m² + mes; R² = '+a.r2+', efecto m² = '+a.coef_m2+', p = '+a.p_m2)}
 ${q('¿El precio cambia lo que se vende?','Casi no.','Subir o bajar precios apenas mueve las unidades.','Probar precios en pocas tiendas','regresión log-log; β = '+e.elasticidad+', p = '+e.p+', R² = '+e.r2)}
 ${q('¿Hay días que se vende más?','No.',`Todos los días se vende parecido (varía ${g.cv_diario_pct} %).`,'Repartir al personal igual toda la semana','regresión día + tendencia; R² = '+g.r2+', p = '+g.p_modelo)}
 ${card('s12','Venta por metro cuadrado de cada tienda','En rojo, las que aprovechan peor su espacio','<div class="ch"><canvas id="m2"></canvas></div>')}</div>`;
 const ms=[...d.mercados].sort((a,b)=>b.por_m2-a.por_m2);chart('m2',barCfg(ms.map(x=>x.mercado.replace('Elite Retail - ','')),ms.map(x=>x.por_m2),ms.map(x=>x.por_m2<60000?C.r:C.a),true))}

/* ---------- ADMIN ---------- */
async function vAdmin(){const d=await api('/api/admin'),u=d.bitacora[0]||{};
 $('#main').innerHTML=hdr('Estado del sistema','Administrador',`La última carga terminó <b class="${u.estado==='OK'?'up':'down'}">${u.estado==='OK'?'bien':esc(u.estado||'—')}</b> el ${esc(u.inicio||'—')}. La carga corre sola cada noche a las 02:00.`)+
 `<div class="kpis">${kpi('Última carga',u.estado||'—',u.segundos!=null?u.segundos+' s':'',u.estado==='OK'?'up':'down')+kpi('Ventas en el DW',N(d.tablas.find(t=>t.tabla==='fact_ventas')?.filas||0))+kpi('Registros de tienda por cargar',d.pendientes.conteos+d.pendientes.devoluciones,'se cargan esta noche')}</div>
 <div class="grid">${card('s12','Cargas recientes','Cada carga queda registrada, también los errores',`<button class="btn btn-primary mb-3" id="run">Ejecutar carga ahora</button>`+tbl([['#',r=>r.carga_id],['Inicio',r=>r.inicio],['Estado',r=>`<b class="${r.estado==='OK'?'up':'down'}">${r.estado}</b>`],['Leídas',r=>N(r.filas_leidas||0),'n'],['Cargadas',r=>N(r.filas_cargadas||0),'n'],['Rechazadas',r=>N(r.filas_rechazadas||0),'n']],d.bitacora.slice(0,5))+
   det('Ver bitácora completa, control de calidad y tablas',tbl([['#',r=>r.carga_id],['Inicio',r=>r.inicio],['Seg.',r=>r.segundos??'','n'],['Estado',r=>r.estado],['Detalle',r=>(r.mensaje||'').slice(0,80)]],d.bitacora)+'<h4>Control de calidad</h4><p class="mut">RECHAZADA = no entra · ADVERTENCIA = entra marcada</p>'+tbl([['Motivo',r=>r.motivo],['Acción',r=>r.accion],['Filas',r=>N(r.filas),'n']],d.rechazos)+'<h4>Tablas del DW</h4>'+tbl([['Tabla',r=>r.tabla],['Filas',r=>N(r.filas),'n']],d.tablas)+'<p class="note">Continuidad (ISO 22301): RTO 4 h · RPO 24 h · respaldo diario · ETL incremental e idempotente.</p>'))}</div>`;
 $('#run').onclick=async()=>{$('#run').textContent='Ejecutando…';$('#run').disabled=true;try{const r=await api('/api/admin/etl',{method:'POST'});toast(r.salida.split('\n').pop());vAdmin()}catch(e){toast(e.message);$('#run').textContent='Ejecutar carga ahora';$('#run').disabled=false}}}

/* ---------- sesión ---------- */
document.querySelectorAll('.roles button').forEach(b=>b.onclick=()=>{$('#lu').value=b.dataset.u;$('#lp').focus()});
$('#fl').onsubmit=async e=>{e.preventDefault();try{start(await api('/api/login',{method:'POST',body:JSON.stringify({usuario:$('#lu').value,clave:$('#lp').value})}))}catch(x){$('#le').textContent=x.message}};
$('#out').onclick=async()=>{await api('/api/logout',{method:'POST'});location.reload()};
api('/api/yo').then(start).catch(()=>{});
// CSP estricta: los anchos de las barras se aplican por JS (CSSOM), no con atributos style
new MutationObserver(()=>{document.querySelectorAll('[data-w]').forEach(e=>{e.style.width=e.dataset.w+'%';e.removeAttribute('data-w')});
 // WCAG 1.1.1: cada gráfico es una imagen con el título de su tarjeta como texto alternativo
 document.querySelectorAll('canvas:not([role])').forEach(c=>{const t=c.closest('.card')?.querySelector('h3,.card-title,h4');c.setAttribute('role','img');c.setAttribute('aria-label','Gráfico: '+(t?t.textContent:'datos'))})}).observe(document.body,{childList:true,subtree:true});
