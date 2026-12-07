// Robô KAIRON: cabeça e olhos acompanham o cursor (computador) ou o toque (celular),
// o reflexo do vidro se move em sentido contrário (sensação de volume)
// e ele "fala" com o visitante conforme o que a pessoa faz na página.
(function () {
  var svg = document.getElementById('robo');
  if (!svg) return;
  var cabeca = svg.querySelector('.cabeca');
  var olhos = svg.querySelector('.olhos');
  var reflexo = svg.querySelector('.reflexo');
  var olhoE = svg.querySelector('.olho-e');
  var olhoD = svg.querySelector('.olho-d');
  var fala = document.getElementById('robo-fala');
  var calmo = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var toque = window.matchMedia('(pointer: coarse)').matches;

  var alvo = { x: 0, y: 0 }, atual = { x: 0, y: 0 };
  var ultimoGesto = 0;
  var abertura = 1, aberturaAlvo = 1;
  var textoAtual = '', timerFala = null, timerOcioso = null;

  function dizer(texto) {
    if (!fala || texto === textoAtual) return;
    textoAtual = texto;
    fala.textContent = texto;
    svg.classList.add('falando');
    clearTimeout(timerFala);
    timerFala = setTimeout(function () { svg.classList.remove('falando'); }, 1400);
  }

  function ocioso() {
    clearTimeout(timerOcioso);
    timerOcioso = setTimeout(function () { dizer('Pronto quando você estiver.'); }, 9000);
  }

  dizer(toque ? 'Olá. Toque na tela que eu acompanho você.' : 'Olá. Estou de olho em você, não nos concorrentes.');

  function olharPara(px, py) {
    var r = svg.getBoundingClientRect();
    var cx = r.left + r.width / 2, cy = r.top + r.height * 0.36;
    var alcance = Math.max(window.innerWidth, window.innerHeight) * 0.5;
    alvo.x = Math.max(-1, Math.min(1, (px - cx) / alcance));
    alvo.y = Math.max(-1, Math.min(1, (py - cy) / alcance));
    ultimoGesto = Date.now();
    ocioso();
  }

  window.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'mouse' || e.pointerType === 'pen') olharPara(e.clientX, e.clientY);
  }, { passive: true });

  window.addEventListener('pointerdown', function (e) {
    olharPara(e.clientX, e.clientY);
    if (e.pointerType === 'touch') {
      aberturaAlvo = 1.35;
      setTimeout(function () { aberturaAlvo = 1; }, 450);
      if (!e.target.closest('a,button,input,select,textarea,label')) dizer('Vi você. O teste é grátis por 7 dias.');
    }
  }, { passive: true });

  // olha e comenta o campo que o visitante está preenchendo
  var frases = {
    nome: 'Prazer. Como devo chamar você?',
    empresa: 'Qual empresa eu vou monitorar?',
    cnpj: 'Com o CNPJ eu já descubro o seu CNAE.',
    atividade: 'Assim eu separo só obras do seu tipo.',
    regiao: 'Onde vale a pena você disputar?',
    whats: 'É por aqui que eu confirmo o teste.',
    email: 'O boletim chega neste e-mail.',
    detalhe: 'Pode pedir. Eu ajusto o filtro.'
  };
  document.addEventListener('focusin', function (e) {
    var el = e.target;
    if (!el || !el.getBoundingClientRect) return;
    var r = el.getBoundingClientRect();
    olharPara(r.left + r.width / 2, r.top + r.height / 2);
    if (frases[el.id]) dizer(frases[el.id]);
  });

  document.querySelectorAll('[data-acao]').forEach(function (el) {
    el.addEventListener('pointerenter', function () {
      aberturaAlvo = 1.3;
      dizer('7 dias grátis. Sem cartão e sem fidelidade.');
    });
    el.addEventListener('pointerleave', function () { aberturaAlvo = 1; });
  });

  // comenta quando o visitante chega a cada parte da página
  if ('IntersectionObserver' in window) {
    var falas = { preco: 'R$ 97 por mês. Uma obra paga anos disso.', teste: 'Leva um minuto. Eu espero.', perguntas: 'Ficou alguma dúvida? Pode chamar no WhatsApp.' };
    var obs = new IntersectionObserver(function (itens) {
      itens.forEach(function (it) { if (it.isIntersecting && falas[it.target.id]) dizer(falas[it.target.id]); });
    }, { threshold: 0.4 });
    Object.keys(falas).forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
  }

  function piscar() {
    if (!calmo) {
      aberturaAlvo = 0.1;
      setTimeout(function () { aberturaAlvo = 1; }, 120);
    }
    setTimeout(piscar, 2600 + Math.random() * 3800);
  }
  setTimeout(piscar, 1800);

  function quadro() {
    if (Date.now() - ultimoGesto > 4000) {
      if (calmo) { alvo.x = 0; alvo.y = 0; }
      else {
        var t = Date.now() / 1000;
        alvo.x = Math.sin(t * 0.5) * 0.3;
        alvo.y = Math.sin(t * 0.8) * 0.1;
      }
    }
    var k = calmo ? 1 : 0.12;
    atual.x += (alvo.x - atual.x) * k;
    atual.y += (alvo.y - atual.y) * k;
    abertura += (aberturaAlvo - abertura) * 0.35;

    var x = atual.x, y = atual.y;
    cabeca.setAttribute('transform',
      'translate(' + (x * 14).toFixed(2) + ' ' + (y * 8).toFixed(2) + ') rotate(' + (x * 6).toFixed(2) + ' 300 494)');
    olhos.setAttribute('transform', 'translate(' + (x * 34).toFixed(2) + ' ' + (y * 30).toFixed(2) + ')');
    if (reflexo) reflexo.setAttribute('transform', 'translate(' + (-x * 12).toFixed(2) + ' ' + (-y * 8).toFixed(2) + ')');
    var s = 'scale(1, ' + abertura.toFixed(3) + ')';
    olhoE.style.transform = s;
    olhoD.style.transform = s;
    requestAnimationFrame(quadro);
  }
  requestAnimationFrame(quadro);
})();
