// Formulário do teste grátis: valida, monta a mensagem e abre o WhatsApp da KAIRON.
// Nenhum dado é gravado neste site.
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
    window.location.href = 'https://wa.me/' + WHATS + '?text=' + encodeURIComponent(mensagem());
    var ok = form.querySelector('#form-ok');
    if (ok) ok.hidden = false;
  });

  var porEmail = form.querySelector('#enviar-email');
  if (porEmail) porEmail.addEventListener('click', function (e) {
    e.preventDefault();
    if (!validar()) return;
    window.location.href = 'mailto:' + EMAIL + '?subject=' +
      encodeURIComponent('Teste de 7 dias do Radar | ' + v('empresa')) + '&body=' + encodeURIComponent(mensagem());
  });
})();
