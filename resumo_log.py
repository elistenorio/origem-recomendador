"""Resumo do log de uso dos dados (logs/uso_dados.jsonl).

Mostra quantas vezes cada função foi chamada, quantos erros houve,
quais peças foram mais consultadas e quais nunca foram.

Uso: uv run python resumo_log.py
"""

import json
from collections import Counter

from acesso_dados import CATALOGO, LOG

linhas = [json.loads(texto) for texto in LOG.read_text(encoding="utf-8").splitlines()]

chamadas = Counter(linha["funcao"] for linha in linhas)
erros = [linha for linha in linhas if linha["status"] == "erro"]
consultas = Counter(peca_id for linha in linhas for peca_id in linha["ids"])

# O catálogo é lido direto porque este script não é o módulo de IA:
# usar listar_pecas_disponiveis gravaria linhas novas no próprio log.
todas = [peca["peca_id"] for peca in json.loads(CATALOGO.read_text(encoding="utf-8"))["pecas"]]
nunca = [peca_id for peca_id in todas if peca_id not in consultas]

print("Chamadas por função")
for funcao, total in chamadas.most_common():
    print(f"  {funcao:<26} {total}")

print(f"\nErros: {len(erros)}")
for linha in erros:
    print(f"  {linha['funcao']} {json.dumps(linha['parametros'])} -> {linha.get('detalhe', '')}")

print("\nPeças mais consultadas")
for peca_id, total in consultas.most_common():
    print(f"  {peca_id}  {total}")

print("\nPeças nunca consultadas")
print("  " + (", ".join(nunca) if nunca else "nenhuma"))
