const params=new URLSearchParams(location.search);
const market=['ES-MX','ES-CO','PT-BR'].includes(params.get('market'))?params.get('market'):'ES-MX';
const variant=params.get('variant')==='A'?'A':'B';
const $=s=>document.querySelector(s);
async function init(){
let copy;try{const r=await fetch('data/locales.json');if(!r.ok)throw Error();copy=(await r.json())[market];}catch(e){copy={eyebrow:'ORBE BUSINESS · FICTIONAL BRAND',landing_title:'Make operations clearer.',landing_description:'Spec UX experiment',cta_a:'View demo',cta_b:'Explore demo',trust:'Illustrative content',micro:'No customer data.'}};
const lang=market==='PT-BR'?'pt-BR':market==='ES-CO'?'es-CO':'es-MX';document.documentElement.lang=lang;$('#landing-eyebrow').textContent=copy.eyebrow;$('#landing-title').textContent=copy.landing_title;$('#landing-description').textContent=copy.landing_description;$('#landing-cta').textContent=(variant==='A'?copy.cta_a:copy.cta_b)+' ↗';$('#landing-trust').textContent=copy.trust;$('#landing-micro').textContent=copy.micro;
$('#experiment-context').textContent=`Variant ${variant} · Market ${market}. Demo UX actions are tracked separately from synthetic paid-media campaign metrics.`;
try{await fetch('api/demo-event',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({event:'landing_view',market,variant})});}catch(e){}
}
async function simulate(){try{await fetch('api/demo-event',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({event:'cta_click',market,variant})});}catch(e){}$('#result-modal').classList.remove('hidden');}
$('#landing-cta').addEventListener('click',simulate);$('#header-cta').addEventListener('click',simulate);$('#close-modal').addEventListener('click',()=>$('#result-modal').classList.add('hidden'));$('#result-modal').addEventListener('click',e=>{if(e.target.id==='result-modal')$('#result-modal').classList.add('hidden')});init();
