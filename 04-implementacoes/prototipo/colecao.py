"""Extrai os SELECTs da coleção SPARQL com a biblioteca padrão."""

from pathlib import Path
import re


def texto_consulta(numero):
    arquivo = Path(__file__).resolve().parents[2] / "03-consultas/consultas_sparql.rq"
    partes = re.split(r"^# (CQ0[1-5])$",
                      arquivo.read_text(encoding="utf-8"), flags=re.MULTILINE)
    nomes = partes[1::2]
    if nomes != [f"CQ{n:02}" for n in range(1, 6)]:
        raise ValueError("A coleção deve conter CQ01 a CQ05, em ordem.")
    return dict(zip(nomes, partes[2::2]))[f"CQ{numero:02}"].strip()
