// Teste A/B sem servidor: sorteia a variante uma vez por visitante e guarda no aparelho.
// Roda no <head>, antes de a página aparecer, para não piscar a versão errada.
// Forçar uma variante para conferir: adicione ?v=a ou ?v=b ao endereço.
(function () {
  var CHAVE = 'kairon_ab_titulo-topo';
  var v = null;
  try {
    var m = /[?&]v=(a|b)\b/.exec(location.search);
    if (m) { v = m[1]; localStorage.setItem(CHAVE, v); }
    else { v = localStorage.getItem(CHAVE); }
  } catch (e) { /* armazenamento bloqueado: segue sem guardar */ }
  if (v !== 'a' && v !== 'b') {
    v = Math.random() < 0.5 ? 'a' : 'b';
    try { localStorage.setItem(CHAVE, v); } catch (e) {}
  }
  document.documentElement.setAttribute('data-v', v);
  window.KAIRON_VARIANTE = v;
})();
