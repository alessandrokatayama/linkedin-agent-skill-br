#!/usr/bin/env python3
"""li — comando único da skill linkedin-agent-skill-br.

Delega aos scripts em scripts/ sem duplicar lógica:
    li calendario --inicio 2026-12-21 --temas "Tema A,Tema B"
    li metricas ranking metricas.json
    li verificar post.txt
    li arte arte.png logo.png saida.png
    li nicho listar --arquivo nicho.json
    li ajuda | li versao

A versão tem fonte única em pyproject.toml ([project] version).
Somente biblioteca padrão.
"""
import importlib.util
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(AQUI, "scripts")
SUBCOMANDOS = ("calendario", "metricas", "verificar", "arte", "nicho")

AJUDA = """li — comando único da skill linkedin-agent-skill-br

Uso:
  li calendario --inicio AAAA-MM-DD --temas "Tema A,Tema B" [--dias 0,1,2,3,4] [--hora 11:00] [--feriados AAAA-MM-DD,...]
  li metricas ranking <arquivo.json|.csv> [--chave comentarios]
  li verificar <post.txt>
  li arte <arte.png> <logo.png> <saida.png> [--posicao inferior-direita] [--escala 0.28]
  li nicho adicionar|listar|buscar|remover [--arquivo nicho.json] [...]
  li ajuda        mostra esta ajuda
  li versao       mostra a versão da skill

Cada subcomando aceita --help com os detalhes. Nada aqui publica ou
agenda: são ferramentas locais; publicação exige aprovação do dono do perfil.
"""


def versao():
    """Lê a versão de pyproject.toml (fonte única de verdade)."""
    caminho = os.path.join(AQUI, "pyproject.toml")
    try:
        with open(caminho, encoding="utf-8") as f:
            texto = f.read()
    except OSError:
        return "desconhecida"
    # tomllib só existe no 3.11+; a skill suporta 3.10, então regex basta
    # para o campo version da seção [project].
    secao = re.search(r"\[project\](.*?)(?:\n\[|\Z)", texto, re.S)
    alvo = secao.group(1) if secao else texto
    m = re.search(r'^\s*version\s*=\s*"([^"]+)"', alvo, re.M)
    return m.group(1) if m else "desconhecida"


def _carregar_script(nome):
    caminho = os.path.join(SCRIPTS, f"{nome}.py")
    spec = importlib.util.spec_from_file_location(f"li_{nome}", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("ajuda", "--help", "-h", "help"):
        print(AJUDA)
        return 0
    if argv[0] in ("versao", "--version", "-V", "version"):
        print(f"linkedin-agent-skill-br {versao()}")
        return 0
    nome, resto = argv[0], argv[1:]
    if nome not in SUBCOMANDOS:
        print(f"li: subcomando desconhecido: {nome}\n", file=sys.stderr)
        print(AJUDA, file=sys.stderr)
        return 2
    modulo = _carregar_script(nome)
    argv_original = sys.argv
    sys.argv = [f"li {nome}"] + resto
    try:
        modulo.main()
    except SystemExit as e:
        return int(e.code or 0)
    finally:
        sys.argv = argv_original
    return 0


if __name__ == "__main__":
    sys.exit(main())
