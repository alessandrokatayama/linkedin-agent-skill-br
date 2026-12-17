"""Compõe o logo oficial do perfil (arquivo) sobre a arte do post.

Requer Pillow (PIL). Sem Pillow, falha com mensagem clara — nunca gera
o nome da marca como texto no lugar do logo.
Uso:
    python3 arte.py arte.png logo.png saida.png --posicao inferior-direita --escala 0.28
"""
import argparse

POSICOES = ("inferior-direita", "inferior-esquerda",
            "superior-direita", "superior-esquerda", "centro-inferior")


def compor_logo(arte, logo, saida, posicao="inferior-direita", escala=0.28,
                margem=0.04):
    # Valida os parâmetros antes de exigir o Pillow: erro de uso deve
    # aparecer mesmo sem a dependência instalada.
    if posicao not in POSICOES:
        raise ValueError(f"posição inválida: {posicao} (use {POSICOES})")
    if not 0 < escala <= 1:
        raise ValueError(f"escala inválida: {escala} (use 0 < escala <= 1)")
    if not 0 <= margem < 0.5:
        raise ValueError(f"margem inválida: {margem} (use 0 <= margem < 0.5)")
    try:
        from PIL import Image
    except ImportError as e:
        raise RuntimeError(
            "Pillow (PIL) não instalado: instale com 'pip install Pillow' "
            "ou componha o logo manualmente. Não gere o logo como texto.") from e
    base = Image.open(arte).convert("RGBA")
    marca = Image.open(logo).convert("RGBA")
    largura = max(1, int(base.width * escala))
    altura = max(1, int(marca.height * largura / marca.width))
    marca = marca.resize((largura, altura))
    mx, my = int(base.width * margem), int(base.height * margem)
    x = {"inferior-direita": base.width - largura - mx,
         "superior-direita": base.width - largura - mx,
         "inferior-esquerda": mx, "superior-esquerda": mx,
         "centro-inferior": (base.width - largura) // 2}[posicao]
    y = my if posicao.startswith("superior") else base.height - altura - my
    base.alpha_composite(marca, (x, y))
    base.convert("RGB").save(saida)
    return saida


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arte"); p.add_argument("logo"); p.add_argument("saida")
    p.add_argument("--posicao", default="inferior-direita", choices=POSICOES)
    p.add_argument("--escala", type=float, default=0.28)
    a = p.parse_args()
    print(compor_logo(a.arte, a.logo, a.saida, a.posicao, a.escala))


if __name__ == "__main__":
    main()
