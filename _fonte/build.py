#!/usr/bin/env python3
"""Gera o site kaironbr.com (versão Radar de Licitações). Uso: python3 build.py"""
import html
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # raiz do site
SITE = "https://kaironbr.com"
WHATS = "5521980050442"
WHATS_TXT = "(21) 98005-0442"
EMAIL = "contato@kaironbr.com"
HOJE = "2026-12-07"

# Medição sem cookies (Umami ou compatível). Vazio = desligado: nenhum dado sai do navegador.
# Ex.: ANALYTICS = {"endpoint": "https://stats.kaironbr.com/api/send", "site": "UUID-do-site"}
ANALYTICS = {}
# Teste A/B ativo (um de cada vez). Só liga se ANALYTICS estiver ligado.
# Ex.: AB = {"nome": "titulo-topo", "seletor": "#vit-t", "b": "Editais de obra que dá para ganhar"}
#      AB = {"nome": "botao-principal", "seletor": "[data-acao]", "b": "Receber editais grátis por 7 dias"}
AB = {}
INDEXNOW_KEY = "8cbcebc50a7a7a6f4ebf1af51529076c"
OG_IMG = "/assets/og-kairon.png"
CTA = "Testar 7 dias grátis"

CSP = ("default-src 'none'; style-src 'self'; font-src 'self'; script-src 'self'; img-src 'self' data:; "
       "connect-src 'self'{conn}; form-action 'none'; base-uri 'none'; object-src 'none'; manifest-src 'self'; "
       "upgrade-insecure-requests").format(
    conn=(" " + ANALYTICS["endpoint"].split("/api/")[0]) if ANALYTICS else "")

LOGO = ('<svg aria-hidden="true" viewBox="0 0 22 28" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="square"><path d="M2 2h18M2 26h18M4 2c0 7 14 8 14 12S4 19 4 26M18 2c0 7-14 8-14 12s14 5 14 12"/></svg>')

FAVICON = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='#0c0c0c'/>"
           "<path d='M9 6h14M9 26h14M11 6c0 6 10 7 10 10s-10 4-10 10M21 6c0 6-10 7-10 10s10 4 10 10' "
           "stroke='#ffffff' stroke-width='2' fill='none'/></svg>")

ROBO = (Path(__file__).parent / "robo.svg.html").read_text(encoding="utf-8")


def head(titulo, descricao, caminho, extra_ld=None, robots="index, follow, max-snippet:-1, max-image-preview:large"):
    url = SITE + caminho
    ld = [ORG]
    if extra_ld:
        ld += extra_ld
    medicao = ""
    if ANALYTICS:
        medicao += f'\n<meta name="kairon-medicao" content="{ANALYTICS["endpoint"]}" data-site="{ANALYTICS["site"]}">'
        if AB:
            medicao += (f'\n<meta name="kairon-ab" content="{AB["nome"]}" data-sel="{html.escape(AB["seletor"])}" '
                        f'data-b="{html.escape(AB["b"])}">')
    ld_json = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, indent=1)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="KAIRON">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{OG_IMG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="KAIRON Radar de Licitações: editais de obras do PNCP no seu e-mail">
<meta name="twitter:card" content="summary_large_image">{medicao}
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/space-grotesk-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">
{ld_json}
</script>
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
"""


def topo(atual):
    itens = [("/#radar", "Radar"), ("/#preco", "Preço"), ("/obras/", "Obras"), ("/bots/", "Bots")]
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == atual else ""}>{n}</a>' for h, n in itens)
    return f"""<header class="topo">
<div class="wrap">
<a class="marca" href="/">{LOGO}KAIRON</a>
<nav class="nav" aria-label="Principal">{links}<a class="btn" data-acao href="/#teste">{CTA}</a></nav>
</div>
</header>
<main id="conteudo">
"""


RODAPE = f"""</main>
<footer class="rodape">
<div class="wrap">
<div>
<a class="marca" href="/">{LOGO}KAIRON</a>
<p class="nota" style-free>Radar de licitações, automação com IA e controle de obras. Rio de Janeiro e São Paulo, atendimento em todo o Brasil.</p>
</div>
<div><h2 class="rod-t">Serviços</h2><ul><li><a href="/#radar">Radar de Licitações</a></li><li><a href="/obras/">KAIRON Obras</a></li><li><a href="/bots/">KAIRON Bots</a></li></ul></div>
<div><h2 class="rod-t">Contato</h2><ul><li><a data-ev="clique-whatsapp" href="https://wa.me/{WHATS}">WhatsApp {WHATS_TXT}</a></li><li><a data-ev="clique-email" href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
<div><h2 class="rod-t">Empresa</h2><ul><li><a href="/#perguntas">Perguntas frequentes</a></li><li><a href="/conteudo/certidoes-licitacao-lei-14133/">Certidões na Lei 14.133</a></li><li><a href="/privacidade/">Privacidade</a></li></ul></div>
<div class="base nota"><span>KAIRON | Processos sob controle, no tempo certo.</span><span>Dados de licitações: Portal Nacional de Contratações Públicas (PNCP).</span></div>
</div>
</footer>
<script src="/assets/site.js" defer></script>
<script src="/assets/robo.js" defer></script>
</body>
</html>
""".replace(" style-free", "")

ORG = {
    "@type": "Organization", "@id": SITE + "/#org", "name": "KAIRON",
    "alternateName": ["KAIRON Radar de Licitações", "KAIRON Obras", "KAIRON Bots", "Kairon Automação"],
    "url": SITE + "/", "email": EMAIL, "telephone": "+" + WHATS,
    "logo": SITE + "/assets/favicon.svg",
    "slogan": "Processos sob controle, no tempo certo.",
    "areaServed": [{"@type": "State", "name": "Rio de Janeiro"}, {"@type": "State", "name": "São Paulo"},
                   {"@type": "Country", "name": "Brasil"}],
    "knowsAbout": ["licitações públicas", "PNCP", "Lei 14.133/2021", "certidões de habilitação",
                   "automação de processos", "inteligência artificial", "controle de obras"],
}


def ul(itens):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in itens) + "</ul>"


def faq_html(lista):
    return '<div class="faq">' + "".join(
        f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in lista) + "</div>"


def faq_ld(lista):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", r)}} for q, r in lista]}


def vitrine(h_tag, titulo, lead, extra_id=""):
    """Robô em destaque de um lado, oferta do Radar do outro."""
    idattr = f' id="{extra_id}"' if extra_id else ""
    return f"""<section class="vitrine"{idattr} aria-labelledby="vit-t"><div class="vitrine-grade">
<div class="vitrine-robo">
<p class="fala" aria-live="polite"><span class="fala-ponto" aria-hidden="true"></span><span id="robo-fala">Olá. Estou aqui para você.</span></p>
{ROBO}
</div>
<div class="vitrine-oferta">
<{h_tag} class="display" id="vit-t">{titulo}</{h_tag}>
<p class="lead">{lead}</p>
<dl class="oferta">
<div><dt>Assinatura</dt><dd>R$ 97<small>/mês</small></dd></div>
<div><dt>Teste</dt><dd>7 dias<small> grátis</small></dd></div>
<div><dt>Fidelidade</dt><dd>Nenhuma</dd></div>
</dl>
<div class="acoes"><a class="btn" data-acao href="/#teste">{CTA}</a><a class="sub" href="/#como">Ver como funciona</a></div>
<p class="nota">Sem cartão para começar. Boletim duas vezes por dia no seu e-mail.</p>
</div>
</div></section>
"""


EDITAIS = [
    ("Construção de Unidade de Saúde", "Prefeitura de Socorro, SP", "R$ 3,82 mi", "Propostas até 05/01/2027, 9h"),
    ("Construção de UBS Porte 2", "Prefeitura de Araraquara, SP", "R$ 3,66 mi", "Propostas até 15/12/2026, 9h"),
    ("Construção de CRAS, farmácia municipal e anexo", "Prefeitura de Juquiá, SP", "R$ 3,65 mi",
     "Propostas até 18/12/2026, 14h30"),
]

FAQ_RADAR = [
    ("O que é um radar de licitações?",
     "É um serviço que lê os portais de compras públicas todos os dias e avisa a empresa só sobre os editais compatíveis com o que ela executa. No Radar da KAIRON, a fonte é o PNCP, o boletim chega por e-mail duas vezes por dia e a assinatura custa R$ 97 por mês, com 7 dias grátis."),
    ("Quanto o governo contrata por ano?",
     "Em 2025, o PNCP registrou R$ 1,137 trilhão em contratações homologadas, em cerca de 1,05 milhão de processos, e R$ 275 bilhões ficaram com micro e pequenas empresas (Painel PNCP em Números, Ministério da Gestão). Obras e serviços de engenharia são uma parte relevante desse volume."),
    ("De onde vêm os editais?",
     "Do Portal Nacional de Contratações Públicas (PNCP), o portal oficial criado pelo art. 174 da Lei 14.133/2021 para centralizar as licitações da União, dos estados e dos municípios. Órgãos que ainda publicam só em diário oficial ou em portal próprio podem ficar de fora, e avisamos quando isso acontece no seu segmento."),
    ("Qual a diferença para as plataformas grandes de licitação?",
     "As plataformas grandes entregam um buscador para a sua equipe operar. O Radar entrega a triagem pronta: um engenheiro configura os filtros pelo seu tipo de obra, região e porte, e você recebe só os editais que dá para disputar. Sem curso, sem login e sem contrato anual."),
    ("Atende só construtoras?",
     "O Radar foi desenhado para obras e serviços de engenharia, onde a KAIRON tem experiência técnica. Fornecedores de outros segmentos podem testar os 7 dias e ver se o filtro funciona para o seu caso."),
    ("Como funciona o alerta de certidões?",
     "Você informa as certidões que costuma apresentar na habilitação e as datas de validade. O Radar avisa antes do vencimento, para a empresa não perder uma disputa por documento vencido. A certidão do FGTS, por exemplo, costuma valer 30 dias, e a CNDT, 180 dias. Veja o <a href=\"/conteudo/certidoes-licitacao-lei-14133/\">guia de certidões da Lei 14.133</a>."),
    ("Preciso instalar algum programa?",
     "Não. O boletim chega por e-mail duas vezes por dia, com o link oficial de cada edital."),
    ("Como cancelo?",
     "Responda qualquer boletim com a palavra cancelar. Não há fidelidade nem multa."),
    ("A KAIRON participa da licitação por mim?",
     "Não. O Radar encontra e filtra os editais. A decisão de participar, a proposta e a habilitação continuam com a sua empresa. Se quiser apoio na documentação, falamos à parte."),
]


def home():
    editais = "".join(
        f'<div class="edital"><b>{t}</b><span class="orgao">{o}</span><span class="valor">{val}</span>'
        f'<span class="prazo">{p}</span></div>' for t, o, val, p in EDITAIS)
    boletim = f"""<figure class="boletim" aria-label="Exemplo de boletim do Radar de Licitações">
<div class="boletim-cab"><span>Boletim KAIRON 08:00</span><span>Edificações | SP</span></div>
<p class="boletim-para">Para: construtora de edifícios (CNAE 4120-4/00). 3 editais abertos no seu perfil hoje.</p>
{editais}
<figcaption class="boletim-rodape">Exemplo com editais reais publicados no PNCP em dez/2026. Valores estimados pelos órgãos.</figcaption>
</figure>"""

    form = f"""<form class="form" id="form-teste" novalidate>
<div class="campo"><label for="nome">Seu nome</label><input id="nome" type="text" autocomplete="name" maxlength="80" required></div>
<div class="campo"><label for="empresa">Empresa</label><input id="empresa" type="text" autocomplete="organization" maxlength="120" required></div>
<div class="campo"><label for="cnpj">CNPJ <small>(opcional, ajuda a configurar pelo CNAE)</small></label><input id="cnpj" type="text" inputmode="numeric" maxlength="18" placeholder="00.000.000/0000-00"></div>
<div class="campo"><label for="atividade">O que a empresa executa</label>
<select id="atividade">
<option>Construção de edifícios</option>
<option>Obras de infraestrutura e pavimentação</option>
<option>Reforma e manutenção predial</option>
<option>Instalações elétricas e hidráulicas</option>
<option>Projetos e serviços de engenharia</option>
<option>Outro segmento</option>
</select></div>
<div class="campo cheio"><label for="regiao">Onde quer disputar</label><input id="regiao" type="text" maxlength="160" placeholder="Ex.: RJ e SP, ou Grande Rio e Baixada" required></div>
<div class="campo"><label for="whats">WhatsApp com DDD</label><input id="whats" type="tel" autocomplete="tel" inputmode="tel" maxlength="20" required></div>
<div class="campo"><label for="email">E-mail para receber o boletim</label><input id="email" type="email" autocomplete="email" maxlength="120" required></div>
<div class="campo cheio"><label for="detalhe">Algo que devemos saber <small>(opcional)</small></label><input id="detalhe" type="text" maxlength="600" placeholder="Ex.: só obras acima de R$ 500 mil"></div>
<label class="aceite" for="aceite"><input id="aceite" type="checkbox" required><span>Autorizo a KAIRON a usar estes dados para configurar o teste e falar comigo sobre ele. Veja a <a href="/privacidade/">política de privacidade</a>.</span></label>
<p class="erro" id="form-erro" role="alert" aria-live="assertive"></p>
<div class="form-acoes"><button class="btn" data-acao type="submit">{CTA}</button><a class="sub" id="enviar-email" data-ev="envio-email" href="mailto:{EMAIL}">Prefiro enviar por e-mail</a></div>
<p class="nota cheio" id="form-ok" hidden>Abrimos o WhatsApp com seu pedido pronto. É só tocar em enviar. Respondemos no mesmo dia útil.</p>
</form>"""

    corpo = vitrine("h1", "Radar de licitações", "Editais de obras do Portal Nacional de Contratações Públicas, filtrados pelo seu tipo de obra e pela sua região. O robô lê tudo e entrega no seu e-mail só o que você consegue disputar.", "radar") + f"""
<section class="doc" aria-labelledby="doc-t"><div class="wrap">
<div class="doc-texto">
<h2 class="display-m" id="doc-t">Grande demais para procurar à mão.</h2>
<p class="lead cinza">Todo dia saem centenas de editais no país. A maioria não serve para a sua empresa, e os que servem somem no meio dos outros. O Radar faz a triagem por você.</p>
</div>
<div>
<ul class="trilho">
<li><span>Valor homologado em contratações públicas no PNCP em 2025</span><b>R$ 1,1 tri</b></li>
<li><span>Contratações homologadas no ano</span><b>1,05 mi</b></li>
<li><span>Valor que ficou com micro e pequenas empresas</span><b>R$ 275 bi</b></li>
<li><span>Boletins do Radar por dia, com os editais do seu perfil</span><b>2</b></li>
</ul>
<p class="nota fonte">Fonte dos três primeiros números: Painel PNCP em Números, Ministério da Gestão, consultado em jun/2026.</p>
</div>
</div></section>

<section class="secao" id="como" aria-labelledby="como-t"><div class="wrap">
<div class="secao-cab"><h2 class="display-m" id="como-t">Como funciona</h2>
<p class="lead cinza">Configuração feita por engenheiro, não por formulário genérico. Em um dia útil o primeiro boletim chega.</p></div>
<ol class="passos">
<li><b>Você conta o que executa</b><span>Tipo de obra, região, porte e CNPJ. Com o CNAE, o filtro já nasce certo.</span></li>
<li><b>O robô lê o PNCP</b><span>Duas vezes por dia, todos os editais novos e as alterações dos que você acompanha.</span></li>
<li><b>A triagem descarta o resto</b><span>Fica só o que tem objeto, valor, prazo e local compatíveis com a sua empresa.</span></li>
<li><b>Você decide o que disputar</b><span>Boletim com valor, prazo, órgão e link oficial. E alerta antes de uma certidão vencer.</span></li>
</ol>
</div></section>

<section class="secao" aria-labelledby="rec-t"><div class="wrap">
<div class="secao-cab"><h2 class="display-m" id="rec-t">O que chega no seu e-mail</h2></div>
<div class="email-grade">
{boletim}
<div class="lista lista-1">
<div><b>Objeto da obra</b><span>Resumo em uma linha do que o órgão quer contratar.</span></div>
<div><b>Valor estimado</b><span>O valor de referência publicado pelo órgão.</span></div>
<div><b>Prazo da proposta</b><span>Data e hora limite, para você saber se ainda dá tempo.</span></div>
<div><b>Órgão e local</b><span>Prefeitura, estado ou autarquia, e a cidade da obra.</span></div>
<div><b>Link oficial</b><span>Direto para o edital no PNCP, sem cadastro em site de terceiros.</span></div>
<div><b>Alerta de certidões</b><span>Aviso antes do vencimento das certidões que a habilitação exige.</span></div>
</div>
</div>
</div></section>

<section class="secao preco" id="preco" aria-labelledby="preco-t"><div class="wrap">
<div class="secao-cab"><h2 class="display-m" id="preco-t">Um plano. Sem letra miúda.</h2>
<p class="conta">Uma obra de R$ 3,6 milhões, como as do boletim de exemplo, paga mais de 3 mil anos de assinatura.</p></div>
<div class="plano">
<div class="plano-valor"><b>R$ 97</b><span>por mês</span></div>
<ul>
<li><span>Boletim 2 vezes por dia</span><span>e-mail</span></li>
<li><span>Filtro por tipo de obra, região e porte</span><span>configurado por engenheiro</span></li>
<li><span>Alerta de vencimento de certidões</span><span>incluso</span></li>
<li><span>Ajuste do filtro sempre que pedir</span><span>incluso</span></li>
<li><span>Fidelidade</span><span>nenhuma</span></li>
</ul>
<a class="btn" data-acao href="#teste">{CTA}</a>
<p class="nota">Os 7 primeiros dias são por nossa conta. Se não servir, é só não continuar.</p>
</div>
</div></section>

<section class="form-sec" id="teste" aria-labelledby="teste-t"><div class="wrap">
<div class="form-lado">
<h2 class="display-m" id="teste-t">Teste 7 dias, grátis.</h2>
<p class="lead cinza">Preencha em um minuto. O pedido segue pelo WhatsApp e, no próximo dia útil, você recebe o primeiro boletim com os editais do seu perfil.</p>
<p class="nota">Prefere conversar antes? <a data-ev="clique-whatsapp" href="https://wa.me/{WHATS}">WhatsApp {WHATS_TXT}</a> ou <a data-ev="clique-email" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div>
{form}
</div></section>

<section class="secao" aria-labelledby="out-t"><div class="wrap">
<div class="secao-cab"><h2 class="editorial" id="out-t">Ganhou a licitação? A KAIRON também cuida da obra e da rotina.</h2></div>
<div class="frentes">
<a class="frente" href="/obras/"><h3>KAIRON Obras</h3><p>Controle de prazo e custo para obras de médio porte: cronograma físico-financeiro, curva S, medição e painel semanal com alertas.</p><span class="sub">Ver Obras</span></a>
<a class="frente" href="/bots/"><h3>KAIRON Bots</h3><p>Automação e IA para pequenas e médias empresas: atendimento no WhatsApp, relatórios que se atualizam sozinhos e agentes para rotinas internas.</p><span class="sub">Ver Bots</span></a>
</div>
</div></section>

<section class="secao" id="perguntas" aria-labelledby="faq-t"><div class="wrap">
<div class="secao-cab"><h2 class="display-m" id="faq-t">Perguntas frequentes</h2></div>
{faq_html(FAQ_RADAR)}
</div></section>
"""
    servico = {
        "@type": "Service", "@id": SITE + "/#radar", "name": "Radar de Licitações KAIRON",
        "serviceType": "Monitoramento de licitações públicas",
        "description": "Boletim duas vezes por dia com editais do PNCP filtrados por tipo de obra, região e porte, e alerta de vencimento de certidões.",
        "provider": {"@id": SITE + "/#org"}, "areaServed": {"@type": "Country", "name": "Brasil"},
        "audience": {"@type": "BusinessAudience", "audienceType": "Construtoras e empresas de engenharia"},
        "offers": {"@type": "Offer", "price": "97.00", "priceCurrency": "BRL",
                   "priceSpecification": {"@type": "UnitPriceSpecification", "price": "97.00",
                                          "priceCurrency": "BRL", "unitText": "MONTH"},
                   "description": "7 dias grátis, sem fidelidade"},
    }
    return (head("Radar de Licitações para construtoras | KAIRON",
                 "Editais de obras do PNCP filtrados pelo seu tipo de obra e região, duas vezes por dia no seu e-mail, com alerta de certidões. R$ 97 por mês, 7 dias grátis.",
                 "/", [servico, faq_ld(FAQ_RADAR)]) + topo("/#radar") + corpo + RODAPE)


def pagina_servico(caminho, titulo, desc, h1, lead, painel, secoes, faq):
    corpo = f"""<section class="heroi heroi-servico"><div class="wrap">
{painel}
<div class="heroi-texto"><h1 class="display">{h1}</h1><p class="lead">{lead}</p>
<div class="acoes"><a class="btn" data-ev="clique-whatsapp" href="https://wa.me/{WHATS}?text={{msg}}">Pedir diagnóstico</a><a class="sub" href="#como">Ver como funciona</a></div>
<p class="nota">Diagnóstico gratuito, resposta em até 5 dias úteis.</p></div>
</div></section>
{secoes}
<section class="secao" aria-labelledby="faq-t"><div class="wrap">
<div class="secao-cab"><h2 class="display-m" id="faq-t">Perguntas frequentes</h2></div>
{faq_html(faq)}
</div></section>
{vitrine("h2", "Também vende para o governo?", "O Radar de Licitações da KAIRON lê o PNCP duas vezes por dia e manda no seu e-mail só as obras do seu tipo e da sua região.")}
"""
    return head(titulo, desc, caminho, [faq_ld(faq)]) + topo(caminho) + corpo + RODAPE


def lista_html(pares):
    return '<div class="lista">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in pares) + "</div>"


def passos_html(pares):
    return '<ol class="passos">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in pares) + "</ol>"


def obras():
    painel = """<figure class="boletim" aria-label="Exemplo de painel de controle de obra">
<div class="boletim-cab"><span>Curva S semana 12</span><span>Planejado x real</span></div>
<svg viewBox="0 0 320 210" role="img" aria-label="Curva S de exemplo: o executado fica abaixo do planejado e gera alerta">
<line x1="20" y1="190" x2="310" y2="190" stroke="#6d6d6d" stroke-width="1"/>
<line x1="20" y1="100" x2="310" y2="100" stroke="#6d6d6d" stroke-width="1"/>
<path d="M20 188 C80 186 115 168 160 118 S250 26 306 18" fill="none" stroke="#cecece" stroke-width="2" stroke-dasharray="6 6"/>
<path d="M20 188 C80 187 120 175 170 140 S205 126 218 124" fill="none" stroke="#ffffff" stroke-width="3"/>
<circle cx="218" cy="124" r="7" fill="#000000" stroke="#ffffff" stroke-width="2"/>
</svg>
<div class="edital"><b>Alerta: desvio de 9% no avanço físico</b><span class="orgao">Etapa estrutura, bloco B</span><span class="valor">-9%</span><span class="prazo">Tolerância definida: 5%</span></div>
<figcaption class="boletim-rodape">Painel de exemplo. A linha tracejada é o planejado; a contínua, o executado.</figcaption>
</figure>"""
    secoes = f"""<section class="doc"><div class="wrap">
<div class="doc-texto"><h2 class="display-m">O atraso não aparece de repente.</h2>
<p class="lead cinza">Ele se acumula quando o físico está numa planilha, o financeiro em outra e a medição chega semanas depois.</p></div>
{lista_html([("Cronograma esquecido", "Feito para aprovar a obra e não atualizado depois."), ("Medição solta", "Avanço medido à mão, sem ligação com o orçamento."), ("Custo sem alerta", "O estouro só aparece no fechamento do mês."), ("Empreiteiro sem conferência", "Pagamento sem checar o que foi executado.")]).replace('class="lista"', 'class="lista lista-1"')}
</div></section>
<section class="secao" id="como"><div class="wrap">
<div class="secao-cab"><h2 class="display-m">Como funciona</h2><p class="lead cinza">Você mantém a engenharia de campo. A KAIRON cuida do controle e entrega o relatório pronto para a diretoria ou o cliente final.</p></div>
{passos_html([("Diagnóstico", "Você envia cronograma e orçamento. Devolvemos os riscos de prazo e custo."), ("Setup", "EAP, linha de base, curva S, critérios de medição e painel."), ("Acompanhamento", "Medição, atualização e relatório toda semana, com alertas de desvio."), ("Encerramento", "Histórico de prazo e custo e lições para a próxima obra.")])}
</div></section>
<section class="secao"><div class="wrap">
<div class="secao-cab"><h2 class="editorial">O que você recebe</h2></div>
{lista_html([("Cronograma físico-financeiro", "Atividades, caminho crítico e desembolso por mês."), ("Curva S planejado x real", "O avanço da obra numa imagem, toda semana."), ("Boletim de medição", "Base para pagar empreiteiros pelo que foi executado."), ("Painel em Power BI", "Prazo, custo e avanço no celular."), ("Alertas de desvio", "Aviso quando prazo ou custo saem da tolerância."), ("Matriz de riscos", "Riscos priorizados, com responsável e resposta.")])}
</div></section>"""
    faq = [("Preciso comprar algum software?", "Não. Trabalhamos com Excel, MS Project e Power BI. Se a obra já usa um sistema de gestão, integramos com ele."),
           ("A obra já começou. Ainda dá tempo?", "Sim. Reconstruímos a linha de base a partir do que já foi executado e controlamos dali em diante."),
           ("Atendem fora do Rio de Janeiro?", "O foco é RJ e SP. Obras em outras cidades são avaliadas caso a caso, com controle à distância."),
           ("Para quem é?", "Construtoras pequenas e médias, incorporadoras com obras em paralelo, retrofit, reformas comerciais e condomínios em obra.")]
    html = pagina_servico("/obras/", "Controle de obras no RJ e SP | KAIRON Obras",
                          "Project controls para obras de médio porte: cronograma físico-financeiro, medição, curva S, controle de custo e painel semanal com alertas.",
                          "Obra no prazo, com números toda semana.",
                          "A KAIRON monta e opera o controle da sua obra: cronograma, medição, custo e riscos num painel único. Você decide enquanto o atraso ainda é pequeno.",
                          painel, secoes, faq)
    return html.replace("{msg}", "Ol%C3%A1%2C%20KAIRON.%20Quero%20um%20diagn%C3%B3stico%20da%20minha%20obra.")


def bots():
    painel = """<figure class="boletim" aria-label="Exemplo de atendimento automático no WhatsApp">
<div class="boletim-cab"><span>WhatsApp da empresa</span><span>Atendimento 24h</span></div>
<div class="edital"><b>Cliente: quero remarcar meu horário</b><span class="orgao">Mensagem recebida às 22h14</span><span class="valor">22:14</span><span class="prazo">Fora do expediente</span></div>
<div class="edital"><b>Robô: mostra os horários livres e confirma</b><span class="orgao">Agenda e planilha atualizadas</span><span class="valor">22:15</span><span class="prazo">Sem ninguém digitar</span></div>
<div class="edital"><b>Equipe: recebe só o que precisa de decisão</b><span class="orgao">Resumo no início do expediente</span><span class="valor">08:00</span><span class="prazo">1 caso para análise</span></div>
<figcaption class="boletim-rodape">Fluxo de exemplo. Cada automação é desenhada para a rotina da empresa.</figcaption>
</figure>"""
    secoes = f"""<section class="doc"><div class="wrap">
<div class="doc-texto"><h2 class="display-m">Reconhece estas cenas?</h2><p class="lead cinza">Trabalho repetitivo que ocupa gente boa o dia inteiro.</p></div>
{lista_html([("A mesma pergunta o dia todo", "Respondida à mão no WhatsApp, uma por uma."), ("O relatório de toda semana", "Montado do zero, copiando números de vários lugares."), ("Dados digitados duas vezes", "Do sistema para a planilha e da planilha para o e-mail."), ("Documentos conferidos um a um", "Com risco de erro e muito tempo gasto.")])}
</div></section>
<section class="secao"><div class="wrap">
<div class="secao-cab"><h2 class="editorial">O que automatizamos</h2></div>
{lista_html([("Atendimento", "Triagem, respostas frequentes, agendamento e confirmação no WhatsApp e no e-mail."), ("Planilhas e relatórios", "Painéis em Power BI e planilhas que se atualizam a partir das suas fontes."), ("Documentos", "Leitura, classificação e conferência com IA, com revisão humana onde importa."), ("Agentes de IA", "Assistentes que executam rotinas internas e avisam a equipe quando algo precisa de atenção.")])}
</div></section>
<section class="secao" id="como"><div class="wrap">
<div class="secao-cab"><h2 class="display-m">Como funciona</h2></div>
{passos_html([("Mapeamento", "Listamos as rotinas e medimos quanto tempo cada uma consome."), ("Protótipo", "Você vê a primeira automação funcionando em cerca de 5 dias."), ("Implantação", "Ajustamos, treinamos a equipe e documentamos o fluxo."), ("Suporte", "Monitoramos e evoluímos as automações todo mês.")])}
</div></section>"""
    faq = [("Preciso trocar de sistema?", "Não. Conectamos o que você já usa: WhatsApp, e-mail, planilhas, Google ou Microsoft."),
           ("E se a automação errar?", "Toda automação tem pontos de revisão humana e alertas. Decisões importantes continuam com a sua equipe."),
           ("Meus dados ficam seguros?", "Os dados ficam nas suas contas e ferramentas. Seguimos a LGPD e acessamos só o necessário.")]
    html = pagina_servico("/bots/", "Automação e IA para PMEs | KAIRON Bots",
                          "Automação de atendimento no WhatsApp, planilhas, relatórios e documentos com IA, usando as ferramentas que a empresa já tem.",
                          "O repetitivo fica com os robôs.",
                          "A KAIRON automatiza atendimento, planilhas, documentos e relatórios com as ferramentas que sua empresa já usa. Sem software caro e sem custo fixo alto.",
                          painel, secoes, faq)
    return html.replace("{msg}", "Ol%C3%A1%2C%20KAIRON.%20Quero%20mapear%20rotinas%20para%20automatizar.")


MEDICAO_TXT = ("<h2>Medição de visitas</h2><p>Para saber quais páginas ajudam o visitante, contamos visitas e cliques "
               "nos botões de WhatsApp, e-mail e formulário com uma ferramenta própria, sem cookies e sem guardar o seu IP. "
               "Os números ficam em servidor da KAIRON e não são vendidos nem compartilhados. Quando há um teste de duas "
               "versões de um texto, o navegador guarda só a letra da versão sorteada (A ou B), sem nenhum dado seu, "
               "para você ver sempre a mesma.</p>") if ANALYTICS else ""


def privacidade():
    corpo = f"""<section class="secao"><div class="wrap texto">
<h1 class="display-m">Privacidade</h1>
<p>Esta página explica como a KAIRON trata os dados que você informa no site, conforme a Lei Geral de Proteção de Dados (Lei 13.709/2018).</p>
<h2>Quais dados</h2><p>Nome, empresa, CNPJ (opcional), atividade, região de interesse, WhatsApp e e-mail, informados por você no formulário.</p>
<h2>Para quê</h2><p>Configurar o teste e a assinatura do Radar de Licitações, enviar os boletins e falar com você sobre o serviço. Não vendemos nem compartilhamos seus dados com terceiros para fins de marketing.</p>
<h2>Como o site trata os dados</h2><p>O formulário não grava nada no site. Ao enviar, o seu próprio WhatsApp ou e-mail abre com a mensagem pronta, e os dados só chegam à KAIRON quando você envia. O site não usa cookies, rastreadores de terceiros nem fontes externas.</p>{MEDICAO_TXT}
<h2>Por quanto tempo</h2><p>Enquanto houver relação comercial ou interesse no serviço. Se você não assinar após o teste, apagamos os dados em até 90 dias.</p>
<h2>Seus direitos</h2><p>Você pode pedir acesso, correção ou exclusão dos seus dados a qualquer momento pelo e-mail <a href="mailto:{EMAIL}">{EMAIL}</a>. Para parar de receber boletins, responda qualquer um deles com a palavra cancelar.</p>
<h2>Dados públicos de licitações</h2><p>Os editais exibidos no Radar vêm do Portal Nacional de Contratações Públicas (PNCP), base pública oficial.</p>
<p class="nota">Atualizado em {HOJE[8:10]}/{HOJE[5:7]}/{HOJE[:4]}.</p>
</div></section>"""
    return head("Privacidade | KAIRON", "Como a KAIRON trata os dados informados no site, conforme a LGPD.", "/privacidade/") + topo("") + corpo + RODAPE.replace('<script src="/assets/robo.js" defer></script>\n', "")


CERT_FAQ = [
    ("Quais certidões a Lei 14.133 exige na habilitação fiscal?",
     "O art. 68 da Lei 14.133/2021 pede inscrição no CNPJ, inscrição estadual ou municipal quando houver, regularidade com as Fazendas federal, estadual e municipal, regularidade com a Seguridade Social e o FGTS, regularidade na Justiça do Trabalho e a declaração de que a empresa cumpre o art. 7º, XXXIII, da Constituição."),
    ("Quanto tempo vale cada certidão?",
     "Em regra, a certidão de débitos federais (Receita e PGFN) vale 180 dias, o Certificado de Regularidade do FGTS vale 30 dias e a Certidão Negativa de Débitos Trabalhistas vale 180 dias. Certidões estaduais e municipais variam conforme cada ente. Confira sempre a data impressa no documento e o que o edital pede."),
    ("O SICAF substitui as certidões?",
     "Pode substituir, se o edital permitir. As instruções normativas federais de licitação aceitam o registro no SICAF no lugar dos documentos de habilitação jurídica, fiscal, social, trabalhista e econômico-financeira, desde que o cadastro esteja em dia."),
    ("Certidão positiva com efeito de negativa serve?",
     "Sim. Ela comprova regularidade quando o débito está com a exigibilidade suspensa, por exemplo por parcelamento em dia, e tem o mesmo valor da negativa para a habilitação."),
]

CERT_LINHAS = [
    ("Débitos federais e Dívida Ativa da União", "Receita Federal e PGFN", "180 dias, em regra", "Art. 68, III e IV"),
    ("Regularidade do FGTS (CRF)", "Caixa", "30 dias, em regra", "Art. 68, IV"),
    ("Débitos trabalhistas (CNDT)", "Justiça do Trabalho (TST)", "180 dias", "Art. 68, V"),
    ("Fazenda estadual", "Secretaria de Fazenda do estado", "Varia por estado", "Art. 68, III"),
    ("Fazenda municipal", "Prefeitura da sede", "Varia por município", "Art. 68, III"),
    ("Falência e recuperação judicial", "Tribunal de Justiça da sede", "Conforme o edital", "Art. 69, II"),
]


def certidoes():
    linhas = "".join(f"<div><b>{a}</b><span>{b}. Validade: {c}. Base: {d}.</span></div>" for a, b, c, d in CERT_LINHAS)
    corpo = f"""<section class="secao"><div class="wrap texto">
<p class="nota">Guia | Lei 14.133/2021</p>
<h1 class="display-m">Certidões exigidas em licitação de obras pela Lei 14.133</h1>
<p class="lead">Perder uma licitação por certidão vencida é o erro mais caro e o mais fácil de evitar. Este guia lista as certidões que a Lei 14.133/2021 pede na habilitação fiscal, social e trabalhista, quanto tempo cada uma costuma valer e onde emitir.</p>
<h2>O que diz a lei</h2>
<p>A habilitação fiscal, social e trabalhista está no art. 68 da Lei 14.133/2021. A empresa precisa comprovar inscrição no CNPJ, inscrição no cadastro de contribuintes estadual ou municipal quando houver, regularidade com as Fazendas federal, estadual e municipal, regularidade com a Seguridade Social e o FGTS, regularidade perante a Justiça do Trabalho e o cumprimento do art. 7º, XXXIII, da Constituição (proibição de trabalho noturno, perigoso ou insalubre a menores de 18 anos). A qualificação econômico-financeira, com a certidão de falência, está no art. 69.</p>
<h2>As certidões e a validade de cada uma</h2>
<div class="lista lista-1">{linhas}</div>
<p class="nota">Prazos de validade definidos pelos órgãos emissores. Eles podem mudar e o edital pode fazer exigências próprias: confira sempre a data no documento.</p>
<h2>Como não perder prazo</h2>
<p>Monte uma pasta com todas as certidões e anote a data de vencimento de cada uma. O CRF do FGTS é o que mais vence, porque dura cerca de 30 dias. Se o edital aceitar o SICAF, mantenha o cadastro em dia: ele pode substituir boa parte dos documentos. E emita de novo qualquer certidão que vença antes da data da sessão.</p>
<p>O <a href="/#radar">Radar de Licitações da KAIRON</a> faz esse controle por você: avisa antes de cada certidão vencer e manda, duas vezes por dia, os editais de obra compatíveis com a sua empresa.</p>
<div class="acoes"><a class="btn" data-acao href="/#teste">{CTA}</a></div>
<h2>Perguntas frequentes</h2>
{faq_html(CERT_FAQ)}
<p class="nota">Fontes: Lei 14.133/2021, arts. 68 e 69; TCU, Licitações e Contratos: Orientações e Jurisprudência, item 5.5.3. Atualizado em {HOJE[8:10]}/{HOJE[5:7]}/{HOJE[:4]}. Conteúdo informativo, não substitui a leitura do edital.</p>
</div></section>"""
    artigo = {"@type": "Article", "headline": "Certidões exigidas em licitação de obras pela Lei 14.133",
              "datePublished": HOJE, "dateModified": HOJE, "inLanguage": "pt-BR",
              "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"},
              "mainEntityOfPage": SITE + "/conteudo/certidoes-licitacao-lei-14133/",
              "image": SITE + OG_IMG}
    return (head("Certidões para licitação na Lei 14.133: lista e validade | KAIRON",
                 "Quais certidões a Lei 14.133 exige na habilitação de obras, quanto tempo vale cada uma (FGTS 30 dias, CNDT 180 dias) e como não perder prazo.",
                 "/conteudo/certidoes-licitacao-lei-14133/", [artigo, faq_ld(CERT_FAQ)])
            + topo("") + corpo + RODAPE.replace('<script src="/assets/robo.js" defer></script>\n', ""))


def redirecionar(caminho, destino):
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={destino}">
<link rel="canonical" href="{SITE}{destino}">
<title>KAIRON</title></head>
<body><p>Esta página mudou. <a href="{destino}">Continuar</a>.</p></body></html>
"""


def pagina_404():
    corpo = f"""<section class="heroi"><div class="wrap"><div class="heroi-texto">
<h1 class="display">Página não encontrada.</h1>
<p class="lead">O endereço pode ter mudado. Volte ao início ou teste o Radar de Licitações.</p>
<div class="acoes"><a class="btn" href="/">Voltar ao início</a><a class="sub" href="/#teste">{CTA}</a></div>
</div></div></section>"""
    return head("Página não encontrada | KAIRON", "Página não encontrada.", "/404", robots="noindex") + topo("") + corpo + RODAPE.replace('<script src="/assets/robo.js" defer></script>\n', "")


LLMS = f"""# KAIRON

> KAIRON é uma empresa de engenharia de processos com sede no Rio de Janeiro. Seu serviço principal é o Radar de Licitações: um boletim, enviado duas vezes por dia por e-mail, com os editais de obras e serviços de engenharia publicados no Portal Nacional de Contratações Públicas (PNCP), filtrados pelo tipo de obra, região e porte de cada empresa, com alerta de vencimento de certidões. Preço: R$ 97 por mês, sem fidelidade, com 7 dias de teste grátis. Contato: {EMAIL}, WhatsApp +55 {WHATS_TXT}. Site: {SITE}

## Serviços

- [Radar de Licitações]({SITE}/): editais do PNCP filtrados para construtoras e empresas de engenharia, 2 boletins por dia, alerta de certidões, R$ 97/mês, 7 dias grátis, atendimento em todo o Brasil.
- [KAIRON Obras]({SITE}/obras/): controle de prazo e custo para obras de médio porte no RJ e SP (cronograma físico-financeiro, curva S, medição, painel em Power BI).
- [KAIRON Bots]({SITE}/bots/): automação de atendimento no WhatsApp, planilhas, relatórios e documentos com IA para pequenas e médias empresas.

## Conteúdo

- [Certidões exigidas em licitação de obras pela Lei 14.133]({SITE}/conteudo/certidoes-licitacao-lei-14133/): lista das certidões do art. 68, validade de cada uma (FGTS 30 dias, CNDT 180 dias, débitos federais 180 dias) e como evitar perder prazo.

## Perguntas frequentes

- Fonte dos editais: PNCP, portal oficial da Lei 14.133/2021.
- A KAIRON não participa da licitação pelo cliente; ela encontra e filtra os editais.
- Cancelamento: responder qualquer boletim com a palavra cancelar.
- O que é um radar de licitações: serviço que lê os portais de compras públicas e avisa a empresa só sobre os editais compatíveis. O da KAIRON custa R$ 97/mês, com 7 dias grátis, sem fidelidade.
- Tamanho do mercado: R$ 1,137 trilhão em contratações homologadas no PNCP em 2025, R$ 275 bilhões com micro e pequenas empresas (Painel PNCP em Números, Ministério da Gestão).
"""

ROBOS_IA = ["Googlebot", "Google-Extended", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "ClaudeBot",
            "Claude-User", "Claude-SearchBot", "PerplexityBot", "Perplexity-User", "Applebot", "Applebot-Extended",
            "DuckAssistBot", "meta-externalagent", "Amazonbot", "MistralAI-User"]
ROBOTS = ("User-agent: *\nAllow: /\n\n# Buscadores e assistentes de IA liberados de propósito\n"
          + "".join(f"User-agent: {r}\nAllow: /\n" for r in ROBOS_IA)
          + f"\nSitemap: {SITE}/sitemap.xml\n")

SITEMAP = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE}/</loc><lastmod>{HOJE}</lastmod><priority>1.0</priority></url>
  <url><loc>{SITE}/conteudo/certidoes-licitacao-lei-14133/</loc><lastmod>{HOJE}</lastmod><priority>0.7</priority></url>
  <url><loc>{SITE}/obras/</loc><lastmod>{HOJE}</lastmod><priority>0.6</priority></url>
  <url><loc>{SITE}/bots/</loc><lastmod>{HOJE}</lastmod><priority>0.6</priority></url>
  <url><loc>{SITE}/privacidade/</loc><lastmod>{HOJE}</lastmod><priority>0.3</priority></url>
</urlset>
"""

HEADERS = f"""/*
  Content-Security-Policy: {CSP}; frame-ancestors 'none'
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin
/assets/*
  Cache-Control: public, max-age=604800
"""

if __name__ == "__main__":
    # URLs em pasta (/obras/) funcionam igual no GitHub Pages, na Porkbun e em qualquer servidor.
    arquivos = {
        "index.html": home(), "obras/index.html": obras(), "bots/index.html": bots(),
        "privacidade/index.html": privacidade(), "404.html": pagina_404(),
        "conteudo/certidoes-licitacao-lei-14133/index.html": certidoes(),
        "escala/index.html": redirecionar("/escala/", "/"), "black-friday/index.html": redirecionar("/black-friday/", "/bots/"),
        # endereços antigos com .html continuam funcionando
        "obras.html": redirecionar("/obras.html", "/obras/"), "bots.html": redirecionar("/bots.html", "/bots/"),
        "privacidade.html": redirecionar("/privacidade.html", "/privacidade/"),
        "escala.html": redirecionar("/escala.html", "/"), "black-friday.html": redirecionar("/black-friday.html", "/bots/"),
        "llms.txt": LLMS, "sitemap.xml": SITEMAP, "robots.txt": ROBOTS, "_headers": HEADERS,
        f"{INDEXNOW_KEY}.txt": INDEXNOW_KEY,
        "assets/favicon.svg": FAVICON,
    }
    for nome, conteudo in arquivos.items():
        destino = OUT / nome
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
    print("ok:", ", ".join(arquivos))
