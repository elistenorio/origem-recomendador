"""Funções de acesso aos dados do catálogo do Origem.

O módulo de recomendação (service.py) chega aos dados só por estas funções:
a rota não abre o arquivo do catálogo diretamente.

Cada chamada a uma função de acesso acrescenta uma linha em logs/uso_dados.jsonl,
sem apagar as anteriores.
"""

import json
from datetime import datetime
from pathlib import Path

CATALOGO = Path(__file__).parent / "dados" / "catalogo.json"
LOG = Path(__file__).parent / "logs" / "uso_dados.jsonl"


def _ler_catalogo():
    """Lê todas as peças do catálogo. Uso interno das funções de acesso."""
    return json.loads(CATALOGO.read_text(encoding="utf-8"))["pecas"]


def _registrar(funcao, chamador, parametros, ids, status, detalhe=None):
    """Acrescenta uma linha JSON no log de uso dos dados."""
    linha = {
        "data_hora": datetime.now().astimezone().isoformat(timespec="seconds"),
        "funcao": funcao,
        "chamador": chamador,
        "parametros": parametros,
        "registros": len(ids),
        "ids": ids,
        "status": status,
    }
    if detalhe:
        linha["detalhe"] = detalhe
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(linha, ensure_ascii=False) + "\n")


def listar_pecas_disponiveis(chamador):
    """Devolve as peças que podem ser recomendadas: com estoque e publicadas.

    Se nenhuma peça estiver disponível, devolve lista vazia.
    """
    disponiveis = [p for p in _ler_catalogo() if p["estoque"] > 0 and p["publicada"]]
    _registrar("listar_pecas_disponiveis", chamador, {}, [p["peca_id"] for p in disponiveis], "sucesso")
    return disponiveis


def buscar_peca(peca_id, chamador):
    """Devolve a peça com esse peca_id, esteja ela disponível ou não.

    Se o peca_id não existir no catálogo, devolve None (e o log registra o erro).
    """
    for peca in _ler_catalogo():
        if peca["peca_id"] == peca_id:
            _registrar("buscar_peca", chamador, {"peca_id": peca_id}, [peca_id], "sucesso")
            return peca
    _registrar("buscar_peca", chamador, {"peca_id": peca_id}, [], "erro", "peca_nao_encontrada")
    return None
