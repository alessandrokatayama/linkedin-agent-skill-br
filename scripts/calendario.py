"""Gera calendário de posts em dias configuráveis, sem repetir tema no ciclo.

Uso:
    python3 calendario.py --inicio 2026-12-21 --temas "Tema A,Tema B" --hora 11:00
Dias da semana: 0=segunda ... 6=domingo (padrão: dias úteis 0-4).
Feriados (datas a pular) são configuráveis: --feriados 2026-12-25,2027-01-01
"""
import argparse
import json
import re
from datetime import date, timedelta

HORA_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def gerar(inicio, temas, dias_semana=(0, 1, 2, 3, 4), hora="11:00",
          feriados=()):
    """Retorna lista de dicts {data, hora, tema}, um tema por dia válido.

    Temas não se repetem: cada tema aparece no máximo uma vez.
    Datas em `feriados` (objetos date) são puladas, como fins de semana.
    """
    temas = [t.strip() for t in temas if t and t.strip()]
    if not temas:
        raise ValueError("informe ao menos um tema")
    if len(set(temas)) != len(temas):
        raise ValueError("temas repetidos no ciclo")
    if not dias_semana:
        raise ValueError("informe ao menos um dia da semana")
    if any(d < 0 or d > 6 for d in dias_semana):
        raise ValueError("dias da semana devem estar entre 0 (seg) e 6 (dom)")
    if not HORA_RE.match(hora or ""):
        raise ValueError(f"hora inválida: {hora!r} (use HH:MM, 00:00–23:59)")
    feriados = set(feriados)
    resultado = []
    dia = inicio
    for tema in temas:
        while dia.weekday() not in dias_semana or dia in feriados:
            dia += timedelta(days=1)
        resultado.append({"data": dia.isoformat(), "hora": hora, "tema": tema})
        dia += timedelta(days=1)
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inicio", required=True, help="AAAA-MM-DD")
    p.add_argument("--temas", required=True, help="temas separados por vírgula")
    p.add_argument("--dias", default="0,1,2,3,4", help="dias da semana, 0=seg")
    p.add_argument("--hora", default="11:00")
    p.add_argument("--feriados", default="",
                   help="datas AAAA-MM-DD separadas por vírgula, a pular")
    a = p.parse_args()
    temas = [t.strip() for t in a.temas.split(",") if t.strip()]
    dias = tuple(int(d) for d in a.dias.split(",") if d.strip() != "")
    feriados = [date.fromisoformat(d.strip())
                for d in a.feriados.split(",") if d.strip()]
    print(json.dumps(
        gerar(date.fromisoformat(a.inicio), temas, dias, a.hora, feriados),
        ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
