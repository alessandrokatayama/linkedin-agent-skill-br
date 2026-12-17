"""Registro local de temas, referências e lacunas do nicho (JSON).

Dados do perfil ficam fora do Git (ver .gitignore).
Uso:
    python3 nicho.py adicionar --arquivo nicho.json --tema "X" --angulo contra-hype --fonte "estudo Y, 2026"
    python3 nicho.py listar --arquivo nicho.json
    python3 nicho.py buscar --arquivo nicho.json --termo "automação"
    python3 nicho.py remover --arquivo nicho.json --tema "X"
"""
import argparse
import json
import os

TIPOS = ("tema", "referencia", "lacuna", "dor")


def carregar(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _salvar(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def adicionar(caminho, tema, angulo="", fonte="", tipo="tema"):
    if not tema.strip():
        raise ValueError("tema vazio")
    if tipo not in TIPOS:
        raise ValueError(f"tipo inválido: {tipo} (use {TIPOS})")
    dados = carregar(caminho)
    if any(d["tema"].lower() == tema.lower() and d["tipo"] == tipo for d in dados):
        raise ValueError(f"já registrado: {tema}")
    registro = {"tema": tema, "angulo": angulo, "fonte": fonte, "tipo": tipo}
    dados.append(registro)
    _salvar(caminho, dados)
    return registro


def buscar(caminho, termo):
    """Busca por trecho (sem diferenciar maiúsculas) em tema/ângulo/fonte."""
    termo = termo.strip().lower()
    if not termo:
        raise ValueError("termo de busca vazio")
    return [d for d in carregar(caminho)
            if termo in d["tema"].lower()
            or termo in (d.get("angulo") or "").lower()
            or termo in (d.get("fonte") or "").lower()]


def remover(caminho, tema, tipo="tema"):
    """Remove o registro tema+tipo. Retorna True se removeu algo."""
    dados = carregar(caminho)
    restantes = [d for d in dados
                 if not (d["tema"].lower() == tema.lower() and d["tipo"] == tipo)]
    if len(restantes) == len(dados):
        return False
    _salvar(caminho, restantes)
    return True


def _imprimir(registros):
    for d in registros:
        print(f"[{d['tipo']}] {d['tema']} | {d['angulo']} | {d['fonte']}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("adicionar")
    ad.add_argument("--arquivo", default="nicho.json")
    ad.add_argument("--tema", required=True)
    ad.add_argument("--angulo", default="")
    ad.add_argument("--fonte", default="")
    ad.add_argument("--tipo", default="tema", choices=list(TIPOS))
    li = sub.add_parser("listar")
    li.add_argument("--arquivo", default="nicho.json")
    bu = sub.add_parser("buscar")
    bu.add_argument("--arquivo", default="nicho.json")
    bu.add_argument("--termo", required=True)
    re_ = sub.add_parser("remover")
    re_.add_argument("--arquivo", default="nicho.json")
    re_.add_argument("--tema", required=True)
    re_.add_argument("--tipo", default="tema", choices=list(TIPOS))
    a = p.parse_args()
    if a.cmd == "adicionar":
        print(json.dumps(adicionar(a.arquivo, a.tema, a.angulo, a.fonte, a.tipo),
                         ensure_ascii=False))
    elif a.cmd == "listar":
        _imprimir(carregar(a.arquivo))
    elif a.cmd == "buscar":
        _imprimir(buscar(a.arquivo, a.termo))
    else:
        print("removido" if remover(a.arquivo, a.tema, a.tipo)
              else "não encontrado")


if __name__ == "__main__":
    main()
