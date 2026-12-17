"""Verifica texto de post antes da aprovação.

Detecta: engagement bait, hashtags em excesso, link no corpo e
número/promessa sem fonte indicada. Retorna lista de alertas (vazia = ok).
Uso:
    python3 verificar.py post.txt
"""
import argparse
import re
import sys

BAIT = [
    r"comente\s+(sim|eu quero|quero|aqui|\w{1,12})\s+(para|pra|e receba)",
    r"coment[ae]\s+.{0,30}?\bpara\s+(receber|ganhar|baixar)\b",
    r"digite\s+[\"'“]?\w+[\"'”]?\s+(nos\s+coment[áa]rios|aqui|abaixo)",
    r"responda\s+(s[oó]\s+)?(a\s+)?letra",
    r"responda\s+(s[oó]\s+)?[a-d](\s*,\s*[a-d])*\s+ou\s+[a-d]\b",
    r"comente\s+[\"'“]?\w+[\"'”]?\s+para\s+receber",
    r"curt[ae]\s+e\s+compartilh[ae]\s+para",
    r"marque\s+\d+\s+amigos",
    r"compartilhe\s+(para|pra)\s+(ganhar|receber|concorrer)",
]
NUMERO_SEM_FONTE = re.compile(
    r"(\d+([.,]\d+)?\s*%|\d+([.,]\d+)?\s*x\b|R\$\s*\d)", re.IGNORECASE)
FONTE = re.compile(r"(fonte|segundo|estudo|pesquisa|dados d)", re.IGNORECASE)


def verificar(texto, max_hashtags=2):
    alertas = []
    baixo = texto.lower()
    for padrao in BAIT:
        if re.search(padrao, baixo):
            alertas.append("engagement bait detectado (demovido pela plataforma)")
            break
    hashtags = re.findall(r"#\w+", texto)
    if len(hashtags) > max_hashtags:
        alertas.append(f"hashtags em excesso: {len(hashtags)} (máx. recomendado {max_hashtags})")
    if re.search(r"https?://|www\.", baixo):
        alertas.append("link no corpo do post (reduz alcance; use perfil/comentário)")
    if NUMERO_SEM_FONTE.search(texto) and not FONTE.search(texto):
        alertas.append("número/promessa sem fonte indicada")
    if len(texto.strip()) < 200:
        alertas.append("texto muito curto (posts curtos tendem a performar pior)")
    return alertas


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arquivo")
    a = p.parse_args()
    with open(a.arquivo, encoding="utf-8") as f:
        alertas = verificar(f.read())
    if alertas:
        print("\n".join(f"- {x}" for x in alertas))
        sys.exit(1)
    print("ok: nenhum alerta")


if __name__ == "__main__":
    main()
