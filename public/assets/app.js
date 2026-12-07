const $=s=>document.querySelector(s);
const $$=s=>[...document.querySelectorAll(s)];
const state={market:'ALL',variant:'B',dataset:'synthetic',view:'overview',dashboard:null,staticMode:false};
const titles = {
  overview: ['Visión general', 'Explora la adquisición y compara el rendimiento creativo de ORBE Business.'],
  experiments: ['Experimentos A/B', 'Compara hipótesis, variantes y métricas antes de decidir qué volver a probar.'],
  studio: ['Creative Studio', 'Revisa la pieza, su mensaje por mercado y la landing asociada.'],
  localization: ['Localización LATAM', 'Explora la adaptación de mensajes para México, Colombia y Brasil.'],
  operations: ['Operaciones', 'Revisa alertas, registra decisiones e identifica la fuente de los datos.'],
};
const currency=(n,d=0)=>n==null?'—':new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:d,maximumFractionDigits:d}).format(n);
const fmt=(n,d=0)=>n==null?'—':new Intl.NumberFormat('en-US',{maximumFractionDigits:d,minimumFractionDigits:d}).format(n);
const pct=(n,d=2)=>n==null?'—':`${(n*100).toFixed(d)}%`;
const delta=n=>n==null?'—':`${n>0?'+':''}${(n*100).toFixed(1)}%`;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let toastTimeout;
function toast(message){const t=$('#toast');t.textContent=message;t.classList.add('show');clearTimeout(toastTimeout);toastTimeout=setTimeout(()=>t.classList.remove('show'),4000)}
const endpoints={dashboard(m,dataset){return `api/dashboard?market=${encodeURIComponent(m)}&dataset=${encodeURIComponent(dataset)}`;},brief:'api/ai/brief',alerts:'api/alerts',audit:'api/audit',health:'api/health'};
async function getDashboard(market){try{const resp=await fetch(endpoints.dashboard(market,state.dataset),{cache:'no-store'});if(!resp.ok)throw Error('API unavailable');state.staticMode=false;return await resp.json()}catch(e){if(state.dataset==='uploaded')throw Error('Importado no disponible: ejecuta la API local y sube un CSV válido.');state.staticMode=true;const resp=await fetch(`data/dashboard-${market}.json`);if(!resp.ok)throw Error('No bundled demo data');return resp.json()}}
async function getApi(path){if(state.staticMode)throw Error('API not available in static preview');const r=await fetch(path,{cache:'no-store'});if(!r.ok)throw Error(`API ${r.status}`);return r.json()}
async function postApi(path,obj){if(state.staticMode)throw Error('Backend is not running in static preview');const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});const data=await r.json();if(!r.ok)throw Error(data.error||`Error ${r.status}`);return data}
function toggleMenu(open) {
  $('#sidebar').classList.toggle('open', open);
  const button = $('#mobile-menu');
  button.setAttribute('aria-expanded', String(open));
  button.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
}

function setView(name) {
  if (!Object.hasOwn(titles, name)) return;
  state.view = name;
  $$('.view').forEach(section => section.classList.toggle('active', section.id === `view-${name}`));
  $$('.nav-link').forEach(link => {
    const active = link.dataset.view === name;
    link.classList.toggle('active', active);
    if (active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  const [title, description] = titles[name];
  $('#section-title').textContent = title;
  $('#section-description').textContent = description;
  $('#page-crumb').textContent = title.toUpperCase();
  toggleMenu(false);
  window.scrollTo({top: 0, behavior: 'instant'});
  $('#section-title').focus({preventScroll: true});
  if (name === 'operations') renderAudit();
}

async function refresh() {
  const market = $('#market-select');
  const source = $('#dataset-select');
  const exportButton = $('#export-button');
  market.disabled = source.disabled = exportButton.disabled = true;
  try {
    try {
      state.dashboard = await getDashboard(state.market);
    } catch (error) {
      if (state.dataset !== 'uploaded') throw error;
      toast(error.message);
      state.dataset = source.value = 'synthetic';
      state.dashboard = await getDashboard(state.market);
    }
    render();
    $('#api-indicator').innerHTML = `<span class="tiny-dot"></span>${state.staticMode ? 'Demo estática' : 'API local'}`;
    source.querySelector('[value="uploaded"]').disabled = state.staticMode;
    $('#csv-file').disabled = $('#import-csv').disabled = state.staticMode;
    $('#import-result').textContent = state.staticMode
      ? 'La importación CSV está disponible al iniciar el servidor local.'
      : 'Los CSV se etiquetan como datos aportados por el usuario, sin verificar.';
    if (state.staticMode) $('#review-result').textContent = 'La demo guarda las revisiones en este navegador.';
  } catch (error) {
    $('#api-indicator').textContent = 'Datos no disponibles';
    toast('No se pudieron cargar los datos: ' + error.message);
  } finally {
    market.disabled = source.disabled = false;
    exportButton.disabled = !state.dashboard;
  }
}
function render(){const d=state.dashboard;if(!d)return;const k=d.kpis;const imported=d.meta.dataset==='uploaded';$('#source-label').textContent=imported?'CSV IMPORTADO · SIN VERIFICAR':'EJERCICIO · DATOS SINTÉTICOS';$('#source-disclosure').textContent=imported?'Archivo local de procedencia sin verificar.':'Campañas y métricas simuladas para un ejercicio de portafolio.';$('#dataset-legend').textContent=imported?'CSV sin verificar':'Datos sintéticos';
 $('#kpi-spend').textContent=currency(k.spend_usd);
 $('#kpi-ctr').textContent=pct(k.ctr);
 $('#kpi-cvr').textContent=pct(k.customer_cvr);
 $('#kpi-cpa').textContent=currency(k.cpa,2);
 $('#date-range').textContent=`${esc(d.meta.from)} → ${esc(d.meta.to)} · ${fmt(d.meta.row_count)} observaciones ${imported?'importadas':'sintéticas'}`;
 $('#dataset-name').textContent=imported?'UPLOADED · UNVERIFIED':(state.staticMode?'STATIC FIXTURE':'LOCAL API');
 renderTrend(d.series);renderMarkets(d.markets);renderOverviewExperiments(d.experiments,d.specs);renderInsights(d.insights);renderExperimentOptions(d.specs);renderExperimentDetail();renderLocalization(d.copy);renderStudio();
}
function renderTrend(series){const svg=$('#trend-chart');if(!series?.length){svg.innerHTML='';return}const w=760,h=250,left=64,right=33,top=22,bottom=38;
 const yvals=series.map(x=>x.clicks),lo=0,hi=Math.max(1,...yvals)*1.12;
 const xx=i=>left+(w-left-right)*(i/(Math.max(1,series.length-1)));
 const yy=y=>top+(h-top-bottom)*(1-(y-lo)/Math.max(1,hi-lo));
 const coords=yvals.map((v,i)=>[xx(i),yy(v)]);
 const path=coords.map(([x,y],i)=>`${i?'L':'M'}${x.toFixed(2)},${y.toFixed(2)}`).join(' ');
 const area=`${path} L${coords.at(-1)[0].toFixed(2)},${h-bottom} L${coords[0][0].toFixed(2)},${h-bottom} Z`;
 const grid=Array.from({length:4},(_,i)=>{const y=top+(h-top-bottom)*i/3;return `<line x1="${left}" y1="${y}" x2="${w-right}" y2="${y}" stroke="#E5DCD7" stroke-dasharray="4 5"/><text x="${left-10}" y="${y+3}" text-anchor="end" font-size="15" fill="#655B69">${Math.round(hi-(hi-lo)*i/3)}</text>`}).join('');
 const labels = [...new Set([0, Math.floor((coords.length-1)/2), coords.length-1])].map(index => {
   const [x] = coords[index];
   return `<text x="${x}" y="${h-13}" text-anchor="middle" font-size="15" fill="#655B69">${esc(series[index].date.slice(5))}</text>`;
 }).join('');
 const last=coords.at(-1);
 svg.innerHTML=`<defs><linearGradient id="pulsoArea" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stop-color="#FF8055" stop-opacity=".25"/><stop offset="100%" stop-color="#FF8055" stop-opacity="0"/></linearGradient></defs>${grid}<path d="${area}" fill="url(#pulsoArea)"/><path d="${path}" fill="none" stroke="#A5432F" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>${coords.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="3" fill="#FFF" stroke="#A5432F" stroke-width="2"/>`).join('')}<circle cx="${last[0]}" cy="${last[1]}" r="7" fill="#A5432F" fill-opacity=".15"/>${labels}`;
 $('#trend-note').textContent=`Pico diario: ${fmt(Math.max(...yvals))} clicks`;
}
function renderMarkets(markets){const parent=$('#market-bars');const max=Math.max(1,...markets.map(x=>x.cpa||0));const names={'ES-MX':['MÉXICO','ES-MX'],'ES-CO':['COLOMBIA','ES-CO'],'PT-BR':['BRASIL','PT-BR']};parent.innerHTML=markets.map(x=>`<div class="market-item"><div class="market-line"><strong>${names[x.key]?.[0]||esc(x.key)}</strong><span>${currency(x.cpa,2)} <small>/ CPA</small></span></div><div class="bar-bg"><div class="bar-fill" style="width:${Math.max(3,(x.cpa||0)/max*100).toFixed(1)}%"></div></div></div>`).join('')||'<p class="muted">Sin datos</p>'}
function renderOverviewExperiments(experiments,specs){const names=Object.fromEntries(specs.map(x=>[x.id,x]));$('#overview-experiments').innerHTML=experiments.map(e=>{const good=e.cpa_change!=null&&e.cpa_change<0;return `<div class="exp-overview-row"><div><span class="expid">${esc(e.id)} / ${esc(names[e.id]?.channel||'—')}</span><strong>${esc(names[e.id]?.name||e.id)}</strong><small>A vs B · CPA primary metric</small></div><div><span class="exp-n ${good?'positive':'negative'}">${delta(e.cpa_change)}</span><small>CPA ∆</small></div><div><span class="exp-n">${delta(e.ctr_lift)}</span><small>CTR ∆</small></div><div><span class="exp-n">${delta(e.customer_cvr_lift)}</span><small>CVR ∆</small></div></div>`}).join('')}
function renderInsights(insights){$('#insight-feed').innerHTML=(insights||[]).map((c,i)=>`<div class="learning-item ${esc(c.severity)}"><div class="learning-number">${String(i+1).padStart(2,'0')}</div><div><strong>${esc(c.title)}</strong><p>${esc(c.body)}</p><p><b>RULES ENGINE</b> · Not an AI model recommendation</p></div></div>`).join('')||'<p class="muted">Sin recomendaciones</p>'}
function renderExperimentOptions(specs){const current=$('#experiment-select').value||'EXP-101';$('#experiment-select').innerHTML=specs.map(s=>`<option value="${esc(s.id)}">${esc(s.id)} · ${esc(s.name)}</option>`).join('');$('#experiment-select').value=specs.some(s=>s.id===current)?current:'EXP-101'}
function renderExperimentDetail(){const d=state.dashboard;if(!d)return;const id=$('#experiment-select').value||'EXP-101',e=d.experiments.find(x=>x.id===id),s=d.specs.find(x=>x.id===id);if(!e||!s)return;const arms=[['A','Control',s.control,e.a],['B','Challenger',s.challenger,e.b]];
 $('#experiment-detail').innerHTML=`<div class="compare-grid">${arms.map(([key,type,angle,v])=>`<div class="compare-card ${key==='B'?'challenger':''}"><div class="arm">VARIANT ${key} <span>${type.toUpperCase()}</span></div><h4>${esc(angle)}</h4><p>${esc(s.channel)} · ${esc(d.meta.market)} · ${d.meta.dataset === 'uploaded' ? 'CSV importado · sin verificar' : 'Datos sintéticos'}</p><div class="arm-metrics"><div><b>${pct(v.ctr)}</b><small>CTR</small></div><div><b>${pct(v.customer_cvr)}</b><small>Customer CVR</small></div><div><b>${currency(v.cpa,2)}</b><small>CPA</small></div></div></div>`).join('')}</div><div class="test-lift"><div><h4>Cost per acquisition · B vs A</h4><p>${esc(s.hypothesis)}</p></div><div class="lift-number ${e.cpa_change>0?'bad':''}">${delta(e.cpa_change)}</div></div><div class="experiment-metrics"><div class="stat-chip">CTR lift: <strong>${delta(e.ctr_lift)}</strong></div><div class="stat-chip">CVR lift: <strong>${delta(e.customer_cvr_lift)}</strong></div><div class="stat-chip">MQL rate ∆: <strong>${delta(e.mql_rate_change)}</strong></div><div class="stat-chip">CVR test p-value: <strong>${e.cvr_test.p_value==null?'—':e.cvr_test.p_value.toFixed(4)}</strong></div><div class="stat-chip">Assumptions: <strong>${e.cvr_test.eligible?'Expected counts adequate':'Low expected counts'}</strong></div></div><div class="stat-note">${d.meta.dataset === 'uploaded' ? 'CSV local de procedencia sin verificar.' : 'Datos sintéticos.'} Two-sided, unadjusted pooled z-test; independence/random assignment assumed by the fictional experiment design. No real-world causal inference, power analysis, sequential testing correction or multiple-comparison adjustment. Statistical significance alone is not a deployment decision.</div>`;
}
function renderLocalization(copy){const markets=[['ES-MX','México','01'],['ES-CO','Colombia','02'],['PT-BR','Brasil','03']];$('#locale-cards').innerHTML=markets.map(([code,name,n])=>{const c=copy[code];return `<article class="locale-card"><div class="locale-head"><span class="locale-code">${esc(code)} / ${n}</span><h3>${name}</h3><p>${esc(c.locale)} · Editorial draft</p></div><div class="locale-main" lang="${esc(c.locale)}"><span class="label" lang="en">CREATIVE ANGLE / BENEFIT</span><h4>${esc(c.headline_b)}</h4><span class="label" lang="en">SUPPORTING PROOF (NON-QUANTIFIED)</span><p>${esc(c.proof_b)}</p><div class="locale-actions"><span>${esc(c.cta_b)} ↗</span><a href="landing.html?market=${code}&variant=B" target="_blank" rel="noopener">Landing ↗</a></div></div><div class="locale-footer">HUMAN CULTURAL REVIEW REQUIRED · ${esc(c.short)}</div></article>`}).join('')}
function renderStudio(){if (!state.dashboard) return;const m=state.market==='ALL'?'ES-MX':state.market;const c=state.dashboard.copy[m],v=state.variant;$('.ad-frame').dataset.variant=v;$('.ad-copy-area').lang=c.locale;$('#ad-eyebrow').textContent=c.eyebrow;$('#ad-headline').textContent=v==='A'?c.headline_a:c.headline_b;$('#ad-support').textContent=v==='A'?c.proof_a:c.proof_b;$('#ad-cta').textContent=(v==='A'?c.cta_a:c.cta_b)+' ↗';$('#preview-market').textContent=m;$('#landing-link').href=`landing.html?market=${m}&variant=${v}`}
async function creativeBrief(){if (!state.dashboard) return;const market=state.market==='ALL'?'ES-MX':state.market;const button=$('#generate-brief');button.disabled=true;button.textContent='Procesando…';try{let data;try{data=await postApi('api/ai/brief',{market,variant:state.variant})}catch(e){const d=state.dashboard.copy[market];data={mode:'rules_engine',disclaimer:'Offline template suggestion; no AI model was invoked.',brief:{market,target:'B2B financial decision makers (fictional)',constraints:['Human review','No invented statistics','Localized copy']},assets:{headline:state.variant==='A'?d.headline_a:d.headline_b,supporting:state.variant==='A'?d.proof_a:d.proof_b,cta:state.variant==='A'?d.cta_a:d.cta_b}}}
 $('#brief-result').innerHTML=`<strong>${data.mode==='openai_api'?'OPENAI API · AI-GENERATED':'RULES ENGINE · NOT GENERATIVE AI'}</strong><p>${esc(data.disclaimer)}</p><p><b>Headline</b><br>${esc(data.assets.headline)}</p><p><b>Supporting</b><br>${esc(data.assets.supporting)}</p><p><b>CTA</b><br>${esc(data.assets.cta)}</p>${data.ai_text?`<p><b>AI suggestions (verify claims)</b></p><pre>${esc(data.ai_text)}</pre>`:''}<p><b>Next:</b> human review → design QA → controlled test.</p>`;
 toast('Creative brief listo. Requiere revisión editorial.');
 }finally{button.disabled=false;button.textContent='Generar brief ↗'}}
async function alertsPreview(){if (!state.dashboard) return;let data;try{data=await getApi('api/alerts?market='+state.market)}catch(e){data={mode:'static preview',alerts:state.dashboard.insights.filter(x=>x.severity==='warning').map(x=>({experiment_id:x.experiment_id,message:'[Synthetic] '+x.body}))}}$('#alert-preview').innerHTML=`<strong>${data.mode.toUpperCase()}</strong><p>Slack / notifications never sent automatically.</p>`+(data.alerts.length?data.alerts.map(a=>`<p>↳ <b>${esc(a.experiment_id)}</b> · ${esc(a.message)}</p>`).join(''):'<p>No high-priority issues in selected synthetic scenario.</p>')}
const reviewKey = 'pulso_static_reviews';

async function recordReview() {
  const result = $('#review-result');
  const button = $('#record-review');
  const body = {
    experiment_id: $('#decision-experiment').value,
    market: state.market,
    variant: $('#decision-variant').value,
    note: $('#decision-note').value.trim(),
  };
  button.disabled = true;
  try {
    if (state.staticMode) {
      const reviews = JSON.parse(localStorage.getItem(reviewKey) || '[]');
      reviews.push({at: new Date().toISOString(), ...body});
      localStorage.setItem(reviewKey, JSON.stringify(reviews.slice(-50)));
      result.textContent = 'Revisión simulada guardada en este navegador.';
    } else {
      await postApi('api/decision', body);
      result.textContent = 'Revisión registrada en la auditoría local. Las campañas externas no se modificaron.';
    }
    await renderAudit();
  } catch (error) {
    result.textContent = 'No se pudo registrar la revisión: ' + error.message;
  } finally {
    button.disabled = false;
  }
}

async function renderAudit() {
  const list = $('#audit-list');
  try {
    const events = state.staticMode
      ? JSON.parse(localStorage.getItem(reviewKey) || '[]').map(review => ({
          at: review.at, event: 'Revisión en navegador · ' + review.experiment_id,
        }))
      : (await getApi('api/audit')).events;
    list.innerHTML = events.length
      ? events.slice(-12).reverse().map(event => `<div class="audit-row"><strong>${esc(event.event.replace(/_/g, ' '))}</strong><small>${esc(event.at.slice(0, 16).replace('T', ' '))} UTC</small></div>`).join('')
      : '<p class="muted">Todavía no hay acciones registradas.</p>';
  } catch {
    list.textContent = 'No se pudo consultar el historial.';
  }
}
async function importCsv(){const file=$('#csv-file').files[0];if(!file){toast('Selecciona un CSV compatible.');return}if(file.size>2_000_000){toast('CSV demasiado grande: máximo 2 MB.');return}try{const text=await file.text();const r=await postApi('api/import',{csv:text,filename:file.name});$('#import-result').textContent=`${r.rows} filas importadas en servidor local. Etiquetadas USER-UPLOADED · UNVERIFIED; el dataset sintético permanece independiente.`;state.dataset='uploaded';$('#dataset-select').value='uploaded';await refresh();toast('Importación terminada y fuente cambiada a CSV importado.');renderAudit();}catch(e){$('#import-result').textContent=`No se pudo guardar: ${e.message}. Usa el servidor Python local; GitHub Pages funciona solo en modo estático.`}}
function exportOverview(){const d=state.dashboard;if(!d)return;const safe=v=>{let str=String(v??'');if(/^[=+@-]/.test(str.trimStart()))str="'"+str;return '"'+str.replaceAll('"','""')+'"';};const rows=[['dataset','market','period_from','period_to','impressions','clicks','leads','mqls','customers','spend_usd','ctr','customer_cvr','cpa'],[d.meta.data_label,d.meta.market,d.meta.from,d.meta.to,...['impressions','clicks','leads','mqls','customers','spend_usd','ctr','customer_cvr','cpa'].map(x=>d.kpis[x])]];const blob=new Blob([rows.map(r=>r.map(safe).join(',')).join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`pulso-${d.meta.dataset}-summary-${state.market}.csv`;a.click();URL.revokeObjectURL(url);toast('Resumen exportado con etiqueta de origen.')}
function wireEvents() {
  $$('.nav-link').forEach(link => link.addEventListener('click', () => setView(link.dataset.view)));
  $$('[data-goto]').forEach(link => link.addEventListener('click', () => {
    if (link.dataset.experiment && state.dashboard) {
      $('#experiment-select').value = link.dataset.experiment;
      renderExperimentDetail();
    }
    if (link.dataset.goto === 'operations') {
      $('#decision-experiment').value = $('#experiment-select').value || 'EXP-101';
    }
    setView(link.dataset.goto);
  }));
  $('#market-select').addEventListener('change', event => {
    state.market = event.target.value;
    refresh();
  });
  $('#dataset-select').addEventListener('change', event => {
    state.dataset = event.target.value;
    refresh();
  });
  $('#variant-select').addEventListener('change', event => {
    state.variant = event.target.value;
    renderStudio();
  });
  $('#experiment-select').addEventListener('change', renderExperimentDetail);
  $('#generate-brief').addEventListener('click', creativeBrief);
  $('#preview-alerts').addEventListener('click', alertsPreview);
  $('#record-review').addEventListener('click', recordReview);
  $('#import-csv').addEventListener('click', importCsv);
  $('#export-button').addEventListener('click', exportOverview);
  const explain = () => toast('Ejercicio independiente. ORBE Business y las campañas son ficticias. Los CSV importados se muestran por separado.');
  $('#about-sim').addEventListener('click', explain);
  $('#header-help').addEventListener('click', explain);
  const menu = $('#mobile-menu');
  menu.addEventListener('click', () => {
    const open = !$('#sidebar').classList.contains('open');
    toggleMenu(open);
    if (open) $('.side-nav .active').focus();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && $('#sidebar').classList.contains('open')) {
      toggleMenu(false);
      menu.focus();
    }
  });
}

wireEvents();
refresh();
