const params = new URLSearchParams(location.search);
const supportedMarkets = ['ES-MX', 'ES-CO', 'PT-BR'];
const market = supportedMarkets.includes(params.get('market')) ? params.get('market') : 'ES-MX';
const variant = params.get('variant') === 'A' ? 'A' : 'B';
const $ = selector => document.querySelector(selector);
const isPortuguese = market === 'PT-BR';
const text = isPortuguese ? {
  disclosure: 'Marca fictícia · Simulação de conversão',
  back: 'Voltar ao PULSO ↗',
  learn: 'Sobre o experimento',
  console: 'ORBE / PAINEL OPERACIONAL',
  spend: 'Despesas operacionais',
  sample: 'USD · Valor ilustrativo',
  recon: 'Conciliação mensal',
  tracked: 'Em acompanhamento',
  expenses: 'Despesas da equipe',
  organized: 'Organizadas',
  experiment: 'Sobre esta simulação',
  separation: 'A ação nesta página fica separada das métricas de campanha do laboratório. Nenhum dado pessoal é solicitado.',
  success: 'Ação simulada',
  close: 'Fechar janela',
  pageTitle: 'ORBE Business · Landing experimental do PULSO',
  unavailable: 'Não foi possível carregar o conteúdo deste mercado.',
} : {
  disclosure: 'Marca ficticia · Simulación de conversión',
  back: 'Volver a PULSO ↗',
  learn: 'Sobre el experimento',
  console: 'ORBE / PANEL DE OPERACIÓN',
  spend: 'Gasto operativo',
  sample: 'USD · Importe ilustrativo',
  recon: 'Conciliación mensual',
  tracked: 'En seguimiento',
  expenses: 'Gastos de equipo',
  organized: 'Organizados',
  experiment: 'Sobre esta simulación',
  separation: 'La acción de esta página queda separada de las métricas de campaña del laboratorio. No se solicitan datos personales.',
  success: 'Acción simulada',
  close: 'Cerrar ventana',
  pageTitle: 'ORBE Business · Landing experimental de PULSO',
  unavailable: 'No se pudo cargar el contenido de este mercado.',
};

async function recordDemoEvent(event) {
  try {
    await fetch('api/demo-event', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({event, market, variant}),
    });
  } catch {
    // The same interaction works on the static demo without a local event log.
  }
}

async function init() {
  document.documentElement.lang = {'ES-MX': 'es-MX', 'ES-CO': 'es-CO', 'PT-BR': 'pt-BR'}[market];
  document.title = text.pageTitle;
  document.body.dataset.variant = variant;
  for (const element of document.querySelectorAll('[data-copy]')) {
    element.textContent = text[element.dataset.copy];
  }
  $('#experiment-context').textContent = `Variante ${variant} · ${market}`;
  $('#close-modal').setAttribute('aria-label', text.close);
  const button = $('#landing-cta');

  try {
    const response = await fetch('data/locales.json');
    if (!response.ok) throw new Error('Locale data unavailable');
    const copy = (await response.json())[market];
    $('#landing-eyebrow').textContent = copy.eyebrow;
    $('#landing-title').textContent = copy.landing_title;
    $('#landing-description').textContent = copy.landing_description;
    $('#landing-trust').textContent = copy.trust;
    $('#landing-micro').textContent = copy.micro;
    button.textContent = (variant === 'A' ? copy.cta_a : copy.cta_b) + ' ↗';
    button.disabled = false;
    recordDemoEvent('landing_view');
  } catch {
    $('#landing-micro').textContent = text.unavailable;
  }

  const dialog = $('#result-modal');
  button.addEventListener('click', () => {
    dialog.showModal();
    recordDemoEvent('cta_click');
  });
  dialog.addEventListener('close', () => button.focus());
}

init();
