"""Registro local de temas, referências e lacunas do nicho (JSON).

Dados do perfil ficam fora do Git (ver .gitignore).
Uso:
    python3 nicho.py adicionar --arquivo nicho.json --tema "X" --angulo contra-hype --fonte "estudo Y, 2026"
    python3 nicho.py listar --arquivo nicho.json
"""
import argparse
import json
import os


def carregar(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def adicionar(caminho, tema, angulo="", fonte="", tipo="tema"):
    if not tema.strip():
        raise ValueError("tema vazio")
    dados = carregar(caminho)
    if any(d["tema"].lower() == tema.lower() and d["tipo"] == tipo for d in dados):
        raise ValueError(f"já registrado: {tema}")
    registro = {"tema": tema, "angulo": angulo, "fonte": fonte, "tipo": tipo}
    dados.append(registro)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    return registro


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("adicionar")
    ad.add_argument("--arquivo", default="nicho.json")
    ad.add_argument("--tema", required=True)
    ad.add_argument("--angulo", default="")
    ad.add_argument("--fonte", default="")
    ad.add_argument("--tipo", default="tema",
                    choices=["tema", "referencia", "lacuna", "dor"])
    li = sub.add_parser("listar")
    li.add_argument("--arquivo", default="nicho.json")
    a = p.parse_args()
    if a.cmd == "adicionar":
        print(json.dumps(adicionar(a.arquivo, a.tema, a.angulo, a.fonte, a.tipo),
                         ensure_ascii=False))
    else:
        for d in carregar(a.arquivo):
            print(f"[{d['tipo']}] {d['tema']} | {d['angulo']} | {d['fonte']}")


if __name__ == "__main__":
    main()
