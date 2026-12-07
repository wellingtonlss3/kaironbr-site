// Formulário do teste grátis: valida, monta a mensagem e abre o WhatsApp da KAIRON.
// Nenhum dado é gravado neste site.
// Medição: envia eventos ao Umami (se estiver ligado) com a variante do teste A/B.
window.kaironEvento = function (nome, dados) {
  try {
    var d = dados || {};
    d.variante = window.KAIRON_VARIANTE || 'a';
    if (window.umami && typeof window.umami.track === 'function') window.umami.track(nome, d);
  } catch (e) {}
};
document.addEventListener('click', function (e) {
  var el = e.target.closest && e.target.closest('[data-evento], a[href^="https://wa.me/"], a[href^="mailto:"]');
  if (!el) return;
  var nome = el.getAttribute('data-evento') ||
    (el.href.indexOf('wa.me') > -1 ? 'clique_whatsapp' : 'clique_email');
  window.kaironEvento(nome, { pagina: location.pathname });
});
window.addEventListener('load', function () {
  // registra em qual variante a visita caiu (precisa da medição ligada)
  setTimeout(function () { window.kaironEvento('visita_variante', { pagina: location.pathname }); }, 800);
});

(function () {
  var WHATS = '5521980050442';
  var EMAIL = 'contato@kaironbr.com';
  var form = document.getElementById('form-teste');
  if (!form) return;

  var LIMITE = { nome: 80, empresa: 120, cnpj: 18, regiao: 160, whats: 20, email: 120, detalhe: 600 };

  function v(id) {
    var el = form.querySelector('#' + id);
    if (!el) return '';
    var s = String(el.value || '').replace(/[\u0000-\u001F\u007F]/g, ' ').trim();
    return LIMITE[id] ? s.slice(0, LIMITE[id]) : s;
  }

  function marcar(id, ruim) {
    var el = form.querySelector('#' + id);
    if (el) el.setAttribute('aria-invalid', ruim ? 'true' : 'false');
    return ruim;
  }

  // máscara leve de CNPJ
  var cnpj = form.querySelector('#cnpj');
  if (cnpj) cnpj.addEventListener('input', function () {
    var d = cnpj.value.replace(/\D/g, '').slice(0, 14);
    cnpj.value = d.replace(/^(\d{2})(\d)/, '$1.$2').replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
      .replace(/\.(\d{3})(\d)/, '.$1/$2').replace(/(\d{4})(\d)/, '$1-$2');
  });

  function mensagem() {
    return 'Olá, KAIRON. Quero testar o Radar de Licitações por 7 dias.\n\n' +
      'Nome: ' + v('nome') + '\n' +
      'Empresa: ' + v('empresa') + '\n' +
      (v('cnpj') ? 'CNPJ: ' + v('cnpj') + '\n' : '') +
      'Atividade: ' + v('atividade') + '\n' +
      'Região de interesse: ' + v('regiao') + '\n' +
      'WhatsApp: ' + v('whats') + '\n' +
      'E-mail para o boletim: ' + v('email') +
      (v('detalhe') ? '\n\nObservação: ' + v('detalhe') : '');
  }

  function validar() {
    var erro = form.querySelector('#form-erro');
    var faltas = [];
    if (marcar('nome', !v('nome'))) faltas.push('seu nome');
    if (marcar('empresa', !v('empresa'))) faltas.push('o nome da empresa');
    if (marcar('regiao', !v('regiao'))) faltas.push('a região de interesse');
    if (marcar('whats', v('whats').replace(/\D/g, '').length < 10)) faltas.push('um WhatsApp com DDD');
    if (marcar('email', !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v('email')))) faltas.push('um e-mail válido');
    var aceite = form.querySelector('#aceite');
    if (aceite && !aceite.checked) faltas.push('a autorização de contato');
    erro.textContent = faltas.length ? faltas.join(', ') + '.' : '';
    if (faltas.length) {
      var primeiro = form.querySelector('[aria-invalid="true"]') || aceite;
      if (primeiro) primeiro.focus();
    }
    return !faltas.length;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!validar()) return;
    window.kaironEvento('envio_formulario', { canal: 'whatsapp', atividade: v('atividade') });
    var destino = 'https://wa.me/' + WHATS + '?text=' + encodeURIComponent(mensagem());
    setTimeout(function () { window.location.href = destino; }, 200);
    var ok = form.querySelector('#form-ok');
    if (ok) ok.hidden = false;
  });

  var porEmail = form.querySelector('#enviar-email');
  if (porEmail) porEmail.addEventListener('click', function (e) {
    e.preventDefault();
    if (!validar()) return;
    window.kaironEvento('envio_formulario', { canal: 'email', atividade: v('atividade') });
    window.location.href = 'mailto:' + EMAIL + '?subject=' +
      encodeURIComponent('Teste de 7 dias do Radar | ' + v('empresa')) + '&body=' + encodeURIComponent(mensagem());
  });
})();
