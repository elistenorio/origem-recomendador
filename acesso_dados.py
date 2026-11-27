"""Funções de acesso aos dados do catálogo do Origem.

O módulo de recomendação (service.py) chega aos dados só por estas funções:
a rota não abre o arquivo do catálogo diretamente.
"""

import json
from pathlib import Path

CATALOGO = Path(__file__).parent / "dados" / "catalogo.json"


class CatalogoIndisponivel(Exception):
    """O catálogo não existe ou está com formato inválido."""


def _ler_catalogo():
    """Lê todas as peças do catálogo. Uso interno das funções de acesso."""
    try:
        return json.loads(CATALOGO.read_text(encoding="utf-8"))["pecas"]
    except FileNotFoundError:
        raise CatalogoIndisponivel("catalogo_nao_encontrado") from None
    except (json.JSONDecodeError, KeyError, TypeError):
        raise CatalogoIndisponivel("catalogo_invalido") from None


def listar_pecas_disponiveis():
    """Devolve as peças que podem ser recomendadas: com estoque e publicadas.

    Se nenhuma peça estiver disponível, devolve lista vazia.
    Se o catálogo não puder ser lido, levanta CatalogoIndisponivel.
    """
    disponiveis = []
    for peca in _ler_catalogo():
        if peca["estoque"] > 0 and peca["publicada"]:
            disponiveis.append(peca)
    return disponiveis


def buscar_peca(peca_id):
    """Devolve a peça com esse peca_id, esteja ela disponível ou não.

    Se o peca_id não existir no catálogo, devolve None.
    Se o catálogo não puder ser lido, levanta CatalogoIndisponivel.
    """
    for peca in _ler_catalogo():
        if peca["peca_id"] == peca_id:
            return peca
    return None
