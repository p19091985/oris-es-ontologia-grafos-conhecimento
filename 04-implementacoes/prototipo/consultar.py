"""Executa uma questão de competência ou imprime seu texto para um editor SPARQL."""

import argparse
import json
from colecao import texto_consulta


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cq", choices=[f"CQ{n:02}" for n in range(1, 6)])
    parser.add_argument("--perfil", choices=["direto", "gufo"], default="direto")
    parser.add_argument("--pessoa")
    parser.add_argument("--saida")
    parser.add_argument("--texto", action="store_true", help="Imprime o SELECT com os parâmetros originais.")
    args = parser.parse_args()
    numero = int(args.cq[2:])
    if args.texto:
        if args.pessoa or args.saida:
            parser.error("--texto usa os pares de referência do arquivo de consultas.")
        print(texto_consulta(numero))
    else:
        from avaliar import carregar, consulta, linhas

        ontologia, dados, _ = carregar(args.perfil)
        try:
            resposta = consulta(ontologia + dados, numero, args.pessoa, args.saida)
        except ValueError as erro:
            parser.error(str(erro))
        print(json.dumps(linhas(resposta), ensure_ascii=False, indent=2))
