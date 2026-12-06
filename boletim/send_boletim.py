#!/usr/bin/env python3
"""Envia o boletim da KAIRON por SMTP (Ubuntu). Python 3.9+, sem dependencias externas.

Uso:
  python3 send_boletim.py --test                 # envia so para TEST_TO, assunto com [TESTE]
  python3 send_boletim.py --dry-run              # mostra o que enviaria, nao envia
  python3 send_boletim.py --send --confirm       # envia para destinatarios.csv
  python3 send_boletim.py --sair email@x.com     # coloca e-mail na lista de descadastro

Variaveis de ambiente (arquivo .env no mesmo diretorio, chmod 600):
  SMTP_HOST, SMTP_PORT (587), SMTP_USER, SMTP_PASS, FROM_ADDR (contato@kaironbr.com),
  FROM_NAME (KAIRON), TEST_TO (wellingtonlssouza@gmail.com), MAX_POR_EXECUCAO (20)
"""
import argparse, csv, os, random, re, smtplib, sys, time, html
from datetime import datetime
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, formataddr
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / "boletim_jb.html"
LEADS = BASE / "destinatarios.csv"          # colunas: email,nome
SUPRIMIDOS = BASE / "suprimidos.txt"        # um e-mail por linha
ENVIADOS = BASE / "enviados.log"            # data;email;assunto
ASSUNTO = "3 obras de edificação abertas em SP no perfil da JB Construções"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_env():
    env = BASE / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def cfg(name, default=None, required=False):
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"Falta a variavel {name} (veja o .env).")
    return v


def lista(path):
    if not path.exists():
        return set()
    return {l.strip().lower() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}


def to_text(html_body):
    t = re.sub(r"(?is)<(script|style|head).*?</\1>", "", html_body)
    t = re.sub(r"(?is)<div style=\"display:none.*?</div>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</table>", "\n", t)
    t = re.sub(r"(?i)<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", r"\2 (\1)", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def build(to_addr, assunto, from_addr, from_name):
    unsub_mailto = f"mailto:{from_addr}?subject={quote('SAIR')}&body={quote('Remover ' + to_addr + ' da lista.')}"
    corpo_html = TEMPLATE.read_text(encoding="utf-8")
    corpo_html = corpo_html.replace("{{UNSUB_URL}}", unsub_mailto).replace("{{ASSUNTO}}", html.escape(assunto))
    if "{{" in corpo_html:
        sys.exit("Template com marcador nao preenchido.")
    msg = EmailMessage()
    msg["From"] = formataddr((from_name, from_addr))
    msg["To"] = to_addr
    msg["Subject"] = assunto
    msg["Reply-To"] = from_addr
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=from_addr.split("@")[1])
    msg["List-Unsubscribe"] = f"<{unsub_mailto}>"
    msg.set_content(to_text(corpo_html))
    msg.add_alternative(corpo_html, subtype="html")
    return msg


def conectar():
    host = cfg("SMTP_HOST", required=True)
    port = int(cfg("SMTP_PORT", "587"))
    s = smtplib.SMTP(host, port, timeout=30)
    s.ehlo(); s.starttls(); s.ehlo()
    s.login(cfg("SMTP_USER", required=True), cfg("SMTP_PASS", required=True))
    return s


def main():
    load_env()
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--test", action="store_true")
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--send", action="store_true")
    g.add_argument("--sair", metavar="EMAIL")
    ap.add_argument("--confirm", action="store_true", help="obrigatorio com --send")
    a = ap.parse_args()

    if a.sair:
        e = a.sair.strip().lower()
        with SUPRIMIDOS.open("a", encoding="utf-8") as f:
            f.write(e + "\n")
        print(f"{e} adicionado a suprimidos.txt")
        return

    from_addr = cfg("FROM_ADDR", "contato@kaironbr.com")
    from_name = cfg("FROM_NAME", "KAIRON")
    if a.test:
        dest = [(cfg("TEST_TO", "wellingtonlssouza@gmail.com"), "")]
        assunto = "[TESTE] " + ASSUNTO
    else:
        if a.send and not a.confirm:
            sys.exit("Use --send --confirm para envio real.")
        sup, ja = lista(SUPRIMIDOS), {l.split(";")[1].lower() for l in ENVIADOS.read_text(encoding="utf-8").splitlines() if ";" in l} if ENVIADOS.exists() else set()
        dest = []
        with LEADS.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                e = (r.get("email") or "").strip().lower()
                if not EMAIL_RE.match(e):
                    print(f"ignorado (invalido): {e!r}"); continue
                if e in sup:
                    print(f"ignorado (descadastrado): {e}"); continue
                if e in ja:
                    print(f"ignorado (ja enviado): {e}"); continue
                dest.append((e, r.get("nome", "")))
        dest = dest[: int(cfg("MAX_POR_EXECUCAO", "20"))]
        assunto = ASSUNTO

    print(f"{len(dest)} destinatario(s) | remetente {from_addr} | assunto: {assunto}")
    if a.dry_run:
        for e, _ in dest:
            print(" ->", e)
        return

    s = conectar()
    try:
        for i, (e, _) in enumerate(dest):
            s.send_message(build(e, assunto, from_addr, from_name))
            print("enviado:", e)
            if not a.test:
                with ENVIADOS.open("a", encoding="utf-8") as f:
                    f.write(f"{datetime.now().isoformat(timespec='seconds')};{e};{assunto}\n")
                if i < len(dest) - 1:
                    time.sleep(random.randint(20, 45))
    finally:
        s.quit()


if __name__ == "__main__":
    main()
