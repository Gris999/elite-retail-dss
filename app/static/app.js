const $=s=>document.querySelector(s), api=async(u,o={})=>{const r=await fetch(u,{headers:{'Content-Type':'application/json','X-CSRF-Token':(U&&U.csrf)||''},...o});const j=await r.json();if(!r.ok)throw new Error(j.error||'Error');return j};
const GBP=n=>n==null?'—':'£ '+Math.round(n).toLocaleString('es-ES'), N=n=>Math.round(n).toLocaleString('es-ES'), P=n=>(n>0?'+':'')+n.toFixed(1)+' %';
const ym=k=>{const m=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];return m[k%100-1]+' '+String(Math.floor(k/100)).slice(2)};
const toast=t=>{const e=$('#toast');e.textContent=t;e.classList.add('on');setTimeout(()=>e.classList.remove('on'),3200)};
Chart.defaults.font.family='system-ui';Chart.defaults.color='#78716c';Chart.defaults.borderColor='#f0efee';Chart.defaults.plugins.legend.labels.boxWidth=10;Chart.defaults.animation=matchMedia('(prefers-reduced-motion: reduce)').matches?false:{duration:250,easing:'easeOutQuart'};
const C={a:'#b45309',b:'#57534e',g:'#15803d',w:'#a8a29e',r:'#b91c1c',s:'#d6d3d1'}, charts=[];
const chart=(id,cfg)=>{const c=new Chart(document.getElementById(id),cfg);charts.push(c);return c};
const kill=()=>{while(charts.length)charts.pop().destroy()};
const kpi=(t,v,s='',cls='')=>`<div class="kpi"><span>${t}</span><b>${v}</b><small class="${cls}">${s}</small></div>`;
const card=(span,t,sub,body)=>`<div class="card ${span}"><div class="card-body"><h3>${t}</h3><div class="sub">${sub}</div>${body}</div></div>`;
const esc=v=>typeof v==='string'?v.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])):v;
const limpio=r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,esc(v)]));
const tbl=(cols,rows)=>`<div class="table-responsive"><table class="table table-sm table-vcenter"><tr>${cols.map(c=>`<th class="${c[2]||''}">${c[0]}</th>`).join('')}</tr>${rows.map(limpio).map(r=>`<tr>${cols.map(c=>`<td class="${c[2]||''}">${c[1](r)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const hdr=(t,sub,tag)=>`<div class="top"><div><div class="mut">${sub}</div><h1>${t}</h1></div><span class="tag">${tag}</span></div>`;
const barCfg=(labels,data,color=C.a,h=false,extra={})=>({type:'bar',data:{labels,datasets:[{data,backgroundColor:color,borderRadius:0,maxBarThickness:22}]},options:{indexAxis:h?'y':'x',plugins:{legend:{display:false}},scales:{x:{grid:{display:!h}},y:{grid:{display:h}}},...extra}});

const VISTAS={
 vendedor:{niv:'Nivel operativo',tabs:[['Mi desempeño',vVendedor]]},
 encargado:{niv:'Nivel operativo / táctico',tabs:[['Mi tienda',vEncargado],['Registrar en tienda',vRegistro]]},
 compras:{niv:'Nivel táctico',tabs:[['Proveedores y categorías',vCompras],['Precios y optimización',vPrecios]]},
 gerente:{niv:'Nivel estratégico',tabs:[['Resumen',vGerente],['Calidad',vCalidad],['Clientes',vClientes],['Finanzas',vAlternativas],['Modelos',vModelos],['Vendedor',vVendedor],['Encargado',vEncargado],['Compras',vCompras],['Sistema',vAdmin]]},
 admin:{niv:'Nivel técnico · continuidad',tabs:[['Estado del sistema',vAdmin]]}};
let U=null;
async function start(u){U=u;$('#login').style.display='none';$('#app').style.display='grid';$('#wrol').textContent=u.rol;$('#wnom').textContent=u.nombre;$('#wniv').textContent=VISTAS[u.rol].niv;
 $('#nav').innerHTML=VISTAS[u.rol].tabs.map((t,i)=>`<button type="button" data-i="${i}" class="${i?'':'on'}"${i?'':' aria-current="page"'}>${t[0]}</button>`).join('');
 $('#nav').querySelectorAll('button').forEach(b=>b.onclick=()=>{const a=$('#nav .on');a.classList.remove('on');a.removeAttribute('aria-current');b.classList.add('on');b.setAttribute('aria-current','page');go(+b.dataset.i).then(()=>$('#main').focus())});go(0)}
async function go(i){kill();$('#main').innerHTML='<div class="mut">Cargando…</div>';try{await VISTAS[U.rol].tabs[i][1]()}catch(e){$('#main').innerHTML=`<div class="insight b">${esc(e.message)}</div>`}const m=$('#main');m.classList.remove('entra');void m.offsetWidth;m.classList.add('entra')}

/* ---------- VENDEDOR ---------- */
async function vVendedor(){const d=await api('/api/vendedor'),a=d.actual,cum=a?100*a.ventas/a.meta:0;
 $('#main').innerHTML=hdr('Mi desempeño','Cajero · James Perkins · Elite Retail - East Jamesbury','Datos hasta '+d.corte)+
 `<div class="kpis">${kpi('Ventas dic-2025',GBP(a.ventas))+kpi('Meta del mes',GBP(a.meta),(cum>=100?'✔ ':'')+cum.toFixed(0)+' % cumplido',cum>=100?'up':'down')+kpi('Transacciones',N(a.facturas))+kpi('Clientes atendidos',N(a.clientes))}</div>
 <div class="grid">${card('s8','Ventas vs meta por mes','Meta = meta de la tienda repartida entre su personal','<canvas id="g1"></canvas>')}
 ${card('s4','Clientes a contactar','Compraron conmigo y llevan más de 60 días sin volver',tbl([['Cliente',r=>r.customer_id],['Días',r=>r.dias_sin_comprar,'n'],['Total',r=>GBP(r.total),'n']],d.llamar)+'<div class="note">Decisión: priorizar contactos por valor del cliente.</div>')}
 ${card('s6','Mis mejores clientes','Total comprado en 2025',tbl([['Cliente',r=>r.customer_id],['País',r=>r.country],['Nivel',r=>`<span class="pill">${r.nivel}</span>`],['Total',r=>GBP(r.total),'n']],d.clientes_top))}
 ${card('s6','Lo que más vendo (últimos 3 meses)','Para ofrecer a mis clientes',tbl([['SKU',r=>r.sku_code],['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.productos))}</div>
 <div class="insight w">Dato de calidad: el 95 % de las ventas del sistema las registra personal de <b>otra</b> tienda. Por eso la meta individual hoy no es confiable: el sistema debe validar tienda + empleado al vender.</div>`;
 const m=d.mes;chart('g1',{type:'bar',data:{labels:m.map(r=>ym(r.tiempo_key)),datasets:[{label:'Ventas',data:m.map(r=>r.ventas),backgroundColor:C.a,borderRadius:0},{label:'Meta',type:'line',data:m.map(r=>r.meta),borderColor:C.w,pointRadius:2}]}})}

/* ---------- ENCARGADO ---------- */
async function vEncargado(){const d=await api('/api/encargado'),last=d.mes.find(r=>r.tiempo_key===202512)||{},cum=100*last.ventas/last.meta;
 $('#main').innerHTML=hdr(d.mercado,'Encargado de tienda','Datos hasta '+d.corte)+
 `<div class="kpis">${kpi('Ventas dic-2025',GBP(last.ventas))+kpi('Cumplimiento de meta',cum.toFixed(0)+' %','',cum>=100?'up':'down')+kpi('Margen bruto',GBP(last.margen),'costos reales del catálogo')+kpi('Exactitud de inventario',d.exactitud==null?'Sin conteos':d.exactitud+' %','meta ≥ 98 %')}</div>
 <div class="grid">${card('s8','Ventas y meta mensual','Meta = promedio mensual de la tienda × 1,05 (supuesto: la fuente no trae metas)','<canvas id="e1"></canvas>')}
 ${card('s4','Devoluciones registradas en tienda','La fuente original no tenía devoluciones: ahora se capturan desde la app',d.devoluciones.length?tbl([['Producto',r=>r.product_name],['Unid.',r=>N(r.unidades),'n']],d.devoluciones):'<div class="insight w">Todavía no hay devoluciones en los tableros. Las que registres aparecen aquí al día siguiente.</div>')}
 ${card('s6','Mayor rotación (90 días)','Asegurar stock de estos productos',tbl([['SKU',r=>r.sku_code],['Producto',r=>r.product_name],['Unid./sem',r=>N(r.por_semana),'n']],d.rotacion))}
 ${card('s6','Últimos conteos registrados','Ingresados por el encargado desde la app',d.conteos.length?tbl([['Fecha',r=>r.fecha.slice(0,10)],['Producto',r=>r.product_name],['Sist.',r=>r.stock_sistema,'n'],['Cont.',r=>r.stock_contado,'n'],['Dif.',r=>`<b class="${r.diferencia<0?'down':''}">${r.diferencia}</b>`,'n']],d.conteos):'<div class="insight w">Aún no hay conteos. Regístrelos en “Registrar en tienda”.</div>')}</div>`;
 const m=d.mes;chart('e1',{type:'line',data:{labels:m.map(r=>ym(r.tiempo_key)),datasets:[{label:'Ventas',data:m.map(r=>r.ventas),borderColor:C.a,backgroundColor:'rgba(180,83,9,.06)',fill:true,tension:.3},{label:'Meta',data:m.map(r=>r.meta),borderColor:C.w,borderDash:[5,4],pointRadius:0}]}})}
async function vRegistro(){const d=await api('/api/encargado');
 const f=(id,extra)=>`<div class="form" id="${id}"><div class="sug"><label for="${id}-q">Producto (SKU o nombre)</label><input id="${id}-q" class="form-control q" autocomplete="off" placeholder="Ej.: RD-7904 o dynamic"><ul hidden></ul></div>${extra}<button class="btn btn-primary">Registrar</button></div>`;
 $('#main').innerHTML=hdr('Registrar en tienda',d.mercado,'Se ve en los tableros al día siguiente')+
 `<div class="insight g">Esto cubre lo que el sistema original no tenía: <b>inventario</b> y <b>devoluciones</b>. Lo que registres aparece en los tableros al día siguiente (la actualización es automática cada noche).</div>
 <div class="grid">${card('s12','Conteo de inventario','Compare el stock del sistema con lo que realmente hay en el estante',f('fc','<div><label for="fc-s">Stock sistema</label><input id="fc-s" class="form-control s" type="number" min="0"></div><div><label for="fc-k">Stock contado</label><input id="fc-k" class="form-control k" type="number" min="0"></div>'))}
 ${card('s12','Devolución recibida','Registre producto, cantidad y motivo',f('fd','<div><label for="fd-k">Cantidad</label><input id="fd-k" class="form-control k" type="number" min="1" value="1"></div><div><label for="fd-m">Motivo</label><select id="fd-m" class="form-select m"><option>Producto dañado</option><option>No era lo pedido</option><option>Llegó tarde</option><option>Cliente cambió de opinión</option></select></div>'))}
 ${card('s6','Conteos recientes','',tbl([['Producto',r=>r.product_name],['Dif.',r=>r.diferencia,'n'],['Por',r=>r.registrado_por]],d.conteos))}
 ${card('s6','Devoluciones registradas','',tbl([['Producto',r=>r.product_name],['Cant.',r=>r.quantity,'n'],['Motivo',r=>r.motivo]],d.devoluciones_registradas))}</div>`;
 for(const id of['fc','fd']){const box=$('#'+id),q=box.querySelector('.q'),ul=box.querySelector('ul');let pid=null,t;
  q.oninput=()=>{pid=null;clearTimeout(t);t=setTimeout(async()=>{if(q.value.length<2){ul.hidden=true;return}const r=await api('/api/producto?q='+encodeURIComponent(q.value));ul.setAttribute('role','listbox');ul.innerHTML=r.map(limpio).map(p=>`<li role="option" tabindex="0" data-id="${p.product_id}">${p.sku_code} · ${p.product_name}</li>`).join('');ul.hidden=!r.length;ul.querySelectorAll('li').forEach(li=>{li.onclick=()=>{pid=li.dataset.id;q.value=li.textContent;ul.hidden=true;q.focus()};li.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();li.onclick()}}})},200)};
  box.querySelector('.btn').onclick=async()=>{if(!pid)return toast('Elija un producto de la lista');try{const r=id==='fc'?await api('/api/conteo',{method:'POST',body:JSON.stringify({product_id:pid,stock_sistema:box.querySelector('.s').value,stock_contado:box.querySelector('.k').value})}):await api('/api/devolucion',{method:'POST',body:JSON.stringify({product_id:pid,quantity:box.querySelector('.k').value,motivo:box.querySelector('.m').value})});toast(r.mensaje);vRegistro()}catch(e){toast(e.message)}}}}

/* ---------- COMPRAS ---------- */
async function vCompras(){const d=await api('/api/compras'),pv=d.proveedores_resumen,tot=d.proveedores.reduce((s,r)=>s+r.ventas,0);
 $('#main').innerHTML=hdr('Proveedores y categorías','Jefe de compras','Datos hasta '+d.corte)+
 `<div class="kpis">${kpi('Proveedores',N(pv.n),'en '+pv.paises+' países','down')+kpi('Top 3 proveedores',pv.top3_pct+' %','de las ventas')+kpi('Productos inactivos vendidos',N(d.inactivos.productos),d.inactivos.pct+' % de las ventas','down')+kpi('Margen por producto',d.margen_rango.min+'–'+d.margen_rango.max+' %',N(d.margen_rango.bajo_60)+' productos bajo 60 %')}</div>
 <div class="insight w">Compras muy dispersas: ${pv.n} proveedores en ${pv.paises} países y ninguno pesa más del 2 %. Oportunidad: consolidar proveedores para negociar mejor y reducir riesgo logístico.</div>
 <div class="grid">${card('s7','Ventas por categoría','10 categorías del catálogo','<canvas id="c1"></canvas>')}
 ${card('s5','Proveedores principales','Margen con costos reales',tbl([['Proveedor',r=>r.proveedor],['Part.',r=>`<div class="bar"><i data-w="${100*r.ventas/d.proveedores[0].ventas}"></i></div>`],['%',r=>(100*r.ventas/tot).toFixed(1),'n'],['Margen',r=>(100*r.margen/r.ventas).toFixed(0)+' %','n']],d.proveedores.slice(0,12)))}
 ${card('s6','Productos que aceleran','Unidades oct–dic vs jul–sep 2025',tbl([['Producto',r=>r.product_name],['Antes',r=>N(r.prev_90),'n'],['Ahora',r=>N(r.ult_90),'n'],['Var.',r=>`<b class="up">${P(100*(r.ult_90/r.prev_90-1))}</b>`,'n']],d.tendencia)+'<div class="note">Decisión: adelantar pedidos de estos productos.</div>')}
 ${card('s6','Pareto de productos','Los que más venden',`<div class="insight">Se necesita el <b>${d.pareto.pct_productos_80_ventas} %</b> de los productos para llegar al 80 % de las ventas: no hay “estrellas”, el surtido es plano.</div>`+tbl([['SKU',r=>r.sku_code],['Producto',r=>r.product_name],['Ventas',r=>GBP(r.ventas),'n']],d.pareto.top10.slice(0,6)))}</div>`;
 chart('c1',barCfg(d.categorias.map(r=>r.categoria),d.categorias.map(r=>r.ventas),C.a,true))}
const tec=t=>`<div class="note">Detalle técnico: ${t}</div>`;
async function vPrecios(){const d=await api('/api/compras'),e=d.regresion_precio,o=d.optimizacion,s=d.escenario;
 $('#main').innerHTML=hdr('Precios y optimización','Jefe de compras','Modelos sobre los datos del caso')+
 `<div class="kpis">${kpi('¿Subir precio baja ventas?',Math.abs(e.elasticidad)<0.1?'Casi nada':'Sí','analizados '+N(e.n)+' productos')+kpi('Costos +10 % (top 3)',GBP(s.perdida),'margen pasa a '+s.margen_pct_nuevo+' %','down')+kpi('Margen neto óptimo',GBP(o.margen_neto_optimo),'vs '+GBP(o.margen_neto_uniforme)+' reparto igual','up')}</div>
 <div class="grid">${card('s6','¿El precio explica cuánto se vende?','Relación entre precio y unidades vendidas',`<div class="insight b">El precio casi no cambia cuánto se vende de cada producto.</div><div class="insight">Qué hacer: los precios hoy no siguen a la demanda. Antes de cambiarlos, <b>probar</b> en algunas tiendas y comparar con las demás.</div>${tec('regresión log(unidades) = β·log(precio); β = '+e.elasticidad+', p = '+e.p+', R² = '+e.r2)}`)}
 ${card('s6','Reparto óptimo del presupuesto de promoción','Cómo repartir £ '+N(o.presupuesto)+' para ganar más','<canvas id="o1"></canvas><div class="note">Supuesto: '+o.supuesto+'.</div>'+tec('programación lineal'))}</div>`;
 chart('o1',barCfg(o.reparto.map(r=>r.categoria),o.reparto.map(r=>r.presupuesto),o.reparto.map(r=>r.presupuesto>25000?C.a:C.s),true))}

/* ---------- GERENTE ---------- */
async function vGerente(){const d=await api('/api/gerente'),k=d.r.kpis,r=d.r,t=r.tiendas,q=r.calidad;
 $('#main').innerHTML=hdr('Resumen ejecutivo','Gerencia general · visión estratégica',r.fuente)+
 `<div class="kpis">${kpi('Ventas 2025',GBP(k.ventas),N(k.transacciones)+' transacciones')+kpi('Crecimiento',P(k.crecimiento_pct),'2º vs 1º semestre',k.crecimiento_pct>0?'up':'down')+kpi('Ticket promedio',GBP(k.ticket_promedio))+kpi('Clientes',N(k.clientes))+kpi('Margen bruto',k.margen_pct+' %','costos reales')+kpi('Ventas con datos a revisar',q.ventas_con_algun_problema_pct+' %','avisos leves: la venta sí se cuenta','down')}</div>
 <div class="grid">${card('s8','Ventas y meta mensual','Variación mensual de solo '+r.variacion_mensual_cv_pct+' %: sin estacionalidad','<canvas id="m1"></canvas>')}
 ${card('s4','Hallazgos para decidir','Del análisis de los datos del caso',
  `<div class="insight b"><b>${q.problemas[0].pct} %</b> de las ventas las registra personal de otra tienda: no se puede medir a vendedores ni tiendas.</div>
   <div class="insight w">Tiendas de tamaño muy distinto (×${t.m2_max_min}) venden casi igual (dif. ${t.dif_mejor_peor_pct} %): el espacio está mal aprovechado.</div>
   <div class="insight w">El nivel de fidelidad no cambia el gasto (~£ 86 mil por cliente en todos): el programa no funciona.</div>
   <div class="insight">Se venden ${N(r.inactivos.productos)} productos “inactivos” (${r.inactivos.pct} % de ventas): catálogo desactualizado.</div>`)}
 ${card('s6','Ventas por m² de cada tienda','Mismo nivel de venta, tamaños muy distintos','<canvas id="m2"></canvas>')}
 ${card('s6','Recomendaciones','',`<ol class="lista-reco"><li>Validar en caja tienda + empleado + producto activo (corrige la captura).</li><li>Redimensionar o reasignar las tiendas grandes con baja venta por m².</li><li>Rediseñar el programa de fidelidad con beneficios por nivel.</li><li>Retener a los ${N(r.segmentos.find(s=>s.segmento.startsWith('En riesgo')).clientes)} clientes “en riesgo”.</li><li>Consolidar ${r.proveedores.n} proveedores de ${r.proveedores.paises} países.</li></ol>`)}</div>`;
 chart('m1',{type:'bar',data:{labels:d.mes.map(x=>ym(x.tiempo_key)),datasets:[{label:'Ventas',data:d.mes.map(x=>x.ventas),backgroundColor:C.a,borderRadius:0},{label:'Meta',type:'line',data:d.mes.map(x=>x.meta),borderColor:C.w,pointRadius:0}]}});
 const ms=[...d.mercados].sort((a,b)=>b.por_m2-a.por_m2);chart('m2',barCfg(ms.map(x=>x.mercado.replace('Elite Retail - ','')),ms.map(x=>x.por_m2),ms.map(x=>x.por_m2<60000?C.r:C.a),true))}
async function vCalidad(){const d=await api('/api/gerente'),q=d.r.calidad;
 $('#main').innerHTML=hdr('Calidad de datos','El problema de fondo: el sistema de ventas acepta datos inconsistentes','Revisión automática cada noche')+
 `<div class="insight b">${q.ventas_con_algun_problema_pct} % de las ventas tiene algún dato a revisar (por ejemplo, vendida por personal de otra tienda). <b>Igual se cuentan</b> en los totales; se marcan para corregir el sistema de ventas.</div>
 <div class="grid">${card('s12','Problemas detectados','Qué se encontró y qué se hizo con cada caso',tbl([['Tabla',x=>x.tabla],['Problema',x=>x.motivo],['Acción',x=>`<span class="pill">${x.accion}</span>`],['Filas',x=>N(x.filas),'n'],['%',x=>x.pct==null?'':x.pct+' %','n']],q.problemas))}</div>`}
async function vAlternativas(){const d=await api('/api/gerente'),f=d.r.fin_mkt,a=d.r.alternativas;
 $('#main').innerHTML=hdr('Finanzas y alternativas','Evaluación de decisiones · fase 4','Supuestos declarados')+
 `<div class="kpis">${kpi('Margen bruto',f.margen_bruto_pct+' %')+kpi('Ventas por m²',GBP(f.ventas_por_m2))+kpi('Gasto anual por cliente',GBP(f.gasto_anual_cliente),f.frecuencia_media+' compras/año')+kpi('Retención',f.retencion_pct+' %','compró en ambos semestres')+kpi('Valor de un cliente',GBP(f.clv),'lo que deja en toda su relación')}</div>
 <div class="grid">${card('s12','Matriz de decisión','Puntaje = 50 % ROI + 25 % riesgo bajo + 25 % facilidad (escala 1–5)',tbl([['Alternativa',x=>`<b>${x.alternativa}</b>`],['Inversión',x=>GBP(x.inversion),'n'],['Beneficio anual (margen)',x=>GBP(x.beneficio),'n'],['ROI',x=>N(x.roi_pct)+' %','n'],['Riesgo',x=>x.riesgo,'n'],['Facilidad',x=>x.facilidad,'n'],['Puntaje',x=>`<b>${x.puntaje.toFixed(2)}</b>`,'n']],a.tabla)+`<div class="note">${a.tabla.map(x=>'<b>'+x.alternativa+':</b> '+x.supuesto).join('<br>')}</div>`)}
 ${card('s12','Puntaje por alternativa','La mejor alternativa es la de mayor puntaje, no solo la de mayor ROI','<canvas id="a1"></canvas>')}</div>`;
 chart('a1',barCfg(a.tabla.map(x=>x.alternativa),a.tabla.map(x=>x.puntaje),a.tabla.map((x,i)=>i?C.s:C.a),true))}
async function vClientes(){const d=await api('/api/gerente'),s=d.r.segmentos,f=d.r.fidelidad;
 $('#main').innerHTML=hdr('Clientes','Grupos según qué tan seguido, hace cuánto y cuánto compran',N(d.r.kpis.clientes)+' clientes')+
 `<div class="grid">${card('s6','% de ventas por segmento','','<canvas id="r1"></canvas>')}${card('s6','Gasto por cliente según nivel de fidelidad','Si el programa funcionara, Platinum gastaría más','<canvas id="r2"></canvas>')}
 ${card('s12','Acción por segmento','',tbl([['Segmento',x=>`<b>${x.segmento}</b>`],['Clientes',x=>N(x.clientes),'n'],['% clientes',x=>x.pct_clientes+' %','n'],['% ventas',x=>x.pct_ventas+' %','n'],['Días desde última compra',x=>N(x.recencia_media),'n'],['Decisión',x=>({'Campeones':'Programa VIP, preventa','En riesgo (eran buenos)':'Contacto del vendedor + descuento de reactivación','Necesitan atención':'Campaña por email con novedades','Nuevos / prometedores':'Bienvenida y segunda compra con incentivo','Perdidos':'No invertir; campaña masiva de bajo costo'})[x.segmento]||'']],s))}</div>`;
 const pal=[C.a,C.w,C.b,C.g,C.s];chart('r1',{type:'doughnut',data:{labels:s.map(x=>x.segmento),datasets:[{data:s.map(x=>x.pct_ventas),backgroundColor:pal}]},options:{cutout:'62%'}});
 chart('r2',barCfg(f.map(x=>x.nivel),f.map(x=>x.ventas_por_cliente),C.b))}
async function vModelos(){const d=await api('/api/gerente'),a=d.r.regresion_tiendas,e=d.r.regresion_precio,g=d.r.regresion_diaria,s=d.r.escenario_costo_10;
 $('#main').innerHTML=hdr('Modelos estadísticos','Qué explica las ventas y qué pasaría si…','Datos del caso')+
 `<div class="grid">${card('s6','¿Las tiendas grandes venden más?','Tamaño de la tienda y mes',`<div class="insight b"><b>No.</b> El tamaño de la tienda no explica sus ventas; las tiendas grandes no rinden más.</div><div class="insight">Qué hacer: no abrir tiendas más grandes esperando vender más.</div>${tec('regresión ventas = m² + mes, 240 obs.; R² = '+a.r2+' (ajustado '+a.r2_aj+'), efecto m² = '+a.coef_m2+', p = '+a.p_m2)}`)}
 ${card('s6','¿El precio cambia cuánto se vende?','Precio y unidades por producto',`<div class="insight b"><b>Casi no.</b> Subir o bajar el precio apenas cambia las unidades vendidas.</div><div class="insight">Qué hacer: probar cambios de precio en pocas tiendas antes de aplicarlos a todas.</div>${tec('regresión log(unidades) = β·log(precio); β = '+e.elasticidad+', p = '+e.p+', R² = '+e.r2+', '+e.n+' productos')}`)}
 ${card('s6','¿Hay días que se vende más?','Ventas de cada día del año',`<div class="insight b"><b>No.</b> Las ventas son parejas todos los días (varían solo ${g.cv_diario_pct} %).</div><div class="insight">Qué hacer: el personal puede repartirse igual toda la semana.</div>${tec('regresión día de la semana + tendencia; R² = '+g.r2+', p = '+g.p_modelo+', '+g.n+' días')}`)}
 ${card('s6','Escenario: costos +10 %','3 proveedores principales (costo real)',`<div class="kpis">${kpi('Pérdida de margen',GBP(s.perdida),'','down')+kpi('Margen nuevo',s.margen_pct_nuevo+' %')}</div><div class="note">${s.proveedores.join(' · ')}</div>`)}</div>`}

/* ---------- ADMIN ---------- */
async function vAdmin(){const d=await api('/api/admin');
 $('#main').innerHTML=hdr('Estado del sistema','Administrador · continuidad (ISO 22301)','ETL nocturno automático')+
 `<div class="kpis">${kpi('Última carga',d.bitacora[0]?.estado||'—',d.bitacora[0]?.inicio||'',d.bitacora[0]?.estado==='OK'?'up':'down')+kpi('Filas en fact_ventas',N(d.tablas.find(t=>t.tabla==='fact_ventas')?.filas||0))+kpi('Pendientes de cargar',d.pendientes.conteos+d.pendientes.devoluciones,'registros de tienda')}</div>
 <div class="grid">${card('s12','Bitácora del ETL','Cada carga queda registrada; los errores también',`<button class="btn btn-primary mb-2" id="run">▶ Ejecutar carga ahora</button>`+tbl([['#',r=>r.carga_id],['Inicio',r=>r.inicio],['Seg.',r=>r.segundos??'','n'],['Estado',r=>`<b class="${r.estado==='OK'?'up':'down'}">${r.estado}</b>`],['Leídas',r=>N(r.filas_leidas||0),'n'],['Cargadas',r=>N(r.filas_cargadas||0),'n'],['Rechazadas',r=>N(r.filas_rechazadas||0),'n'],['Detalle',r=>(r.mensaje||'').slice(0,70)]],d.bitacora))}
 ${card('s6','Control de calidad','RECHAZADA = no entra · ADVERTENCIA = entra marcada',tbl([['Motivo',r=>r.motivo],['Acción',r=>`<span class="pill">${r.accion}</span>`],['Filas',r=>N(r.filas),'n']],d.rechazos))}
 ${card('s6','Tablas del DW','',tbl([['Tabla',r=>r.tabla],['Filas',r=>N(r.filas),'n']],d.tablas))}
 ${card('s12','Plan de continuidad','ISO 22301',`<div class="insight">RTO 4 h · RPO 24 h · respaldo completo diario + bitácora · el ETL es incremental e idempotente (re-ejecutarlo no duplica) · usuarios por rol con contraseñas cifradas.</div>`)}</div>`;
 $('#run').onclick=async()=>{$('#run').textContent='Ejecutando…';$('#run').disabled=true;const r=await api('/api/admin/etl',{method:'POST'});toast(r.salida.split('\n').pop());vAdmin()}}

/* ---------- sesión ---------- */
document.querySelectorAll('.roles button').forEach(b=>b.onclick=()=>{$('#lu').value=b.dataset.u;$('#lp').focus()});
$('#fl').onsubmit=async e=>{e.preventDefault();try{start(await api('/api/login',{method:'POST',body:JSON.stringify({usuario:$('#lu').value,clave:$('#lp').value})}))}catch(x){$('#le').textContent=x.message}};
$('#out').onclick=async()=>{await api('/api/logout',{method:'POST'});location.reload()};
api('/api/yo').then(start).catch(()=>{});
// CSP estricta: los anchos de las barras se aplican por JS (CSSOM), no con atributos style
new MutationObserver(()=>{document.querySelectorAll('[data-w]').forEach(e=>{e.style.width=e.dataset.w+'%';e.removeAttribute('data-w')});
 // WCAG 1.1.1: cada gráfico es una imagen con el título de su tarjeta como texto alternativo
 document.querySelectorAll('canvas:not([role])').forEach(c=>{const t=c.closest('.card')?.querySelector('h3,.card-title,h4');c.setAttribute('role','img');c.setAttribute('aria-label','Gráfico: '+(t?t.textContent:'datos'))})}).observe(document.body,{childList:true,subtree:true});
