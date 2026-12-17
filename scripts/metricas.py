"""Registra métricas de posts (CSV/JSON) e gera ranking do ciclo.

Nunca invente métrica: campo não visível fica vazio/None e é declarado.
Uso:
    python3 metricas.py ranking metricas.json
"""
import argparse
import csv
import json
import os

CAMPOS = ["post", "data", "formato", "tema", "impressoes", "reacoes",
          "comentarios", "compartilhamentos", "salvamentos", "cliques"]


def engajamento_por_1000(registro):
    """(reações+comentários+compartilhamentos+salvamentos) por 1.000 impressões."""
    imp = registro.get("impressoes")
    if not imp:
        return None
    total = sum(registro.get(c) or 0 for c in
                ("reacoes", "comentarios", "compartilhamentos", "salvamentos"))
    return round(total / imp * 1000, 2)


def ranking(registros, chave="comentarios"):
    """Ordena descrescente pela chave; registros sem a métrica vão ao fim."""
    return sorted(registros,
                  key=lambda r: (r.get(chave) is None, -(r.get(chave) or 0)))


def registrar(caminho, registro):
    """Acrescenta um registro a arquivo .json (lista) ou .csv."""
    if caminho.endswith(".json"):
        dados = []
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                dados = json.load(f)
        dados.append(registro)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
    elif caminho.endswith(".csv"):
        existe = os.path.exists(caminho)
        with open(caminho, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS)
            if not existe:
                w.writeheader()
            w.writerow({c: registro.get(c, "") for c in CAMPOS})
    else:
        raise ValueError("arquivo deve ser .json ou .csv")


def carregar(caminho):
    if caminho.endswith(".json"):
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    with open(caminho, newline="", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for linha in linhas:
        for c in CAMPOS[4:]:
            valor = linha.get(c)
            if valor in ("", None):
                linha[c] = None
            else:
                # Aceita "1200" e "1200.0" (exportações variam).
                linha[c] = int(float(str(valor).replace(",", ".")))
    return linhas


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("ranking")
    r.add_argument("arquivo")
    r.add_argument("--chave", default="comentarios")
    a = p.parse_args()
    for i, reg in enumerate(ranking(carregar(a.arquivo), a.chave), 1):
        print(f"{i}. {reg.get('post')} | {a.chave}={reg.get(a.chave)} | "
              f"eng/1000={engajamento_por_1000(reg)}")


if __name__ == "__main__":
    main()
