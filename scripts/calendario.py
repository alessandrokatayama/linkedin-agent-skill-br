"""Gera calendário de posts em dias configuráveis, sem repetir tema no ciclo.

Uso:
    python3 calendario.py --inicio 2026-12-21 --temas "Tema A,Tema B" --hora 11:00
Dias da semana: 0=segunda ... 6=domingo (padrão: dias úteis 0-4).
"""
import argparse
import json
from datetime import date, timedelta


def gerar(inicio, temas, dias_semana=(0, 1, 2, 3, 4), hora="11:00"):
    """Retorna lista de dicts {data, hora, tema}, um tema por dia válido.

    Temas não se repetem: cada tema aparece no máximo uma vez.
    """
    if not temas:
        raise ValueError("informe ao menos um tema")
    if len(set(temas)) != len(temas):
        raise ValueError("temas repetidos no ciclo")
    if not dias_semana:
        raise ValueError("informe ao menos um dia da semana")
    resultado = []
    dia = inicio
    for tema in temas:
        while dia.weekday() not in dias_semana:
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
    a = p.parse_args()
    temas = [t.strip() for t in a.temas.split(",") if t.strip()]
    dias = tuple(int(d) for d in a.dias.split(","))
    print(json.dumps(gerar(date.fromisoformat(a.inicio), temas, dias, a.hora),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
