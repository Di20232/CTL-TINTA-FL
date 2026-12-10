"""Pacote de componentes compartilhados — um arquivo por funcao."""

from app_reflex.componentes.base import (
    bloco, botao, botao_excluir, campo, celula, celula_opcional,
    conteudo_pagina, entrada_texto, tabela,
)
from app_reflex.componentes.toast import toast
from app_reflex.componentes.lancamento import (
    busca_lista, celula_estorno, dialogo_estorno, mais_detalhes, medidor,
)
from app_reflex.componentes.menu_lateral import menu_lateral, nav_inferior_movel, layout_pagina
from app_reflex.componentes.cartoes import cartao_stats
from app_reflex.componentes.badges import badge_tipo
from app_reflex.componentes.pg_header import page_header
from app_reflex.componentes.selects import select_de_lista
from app_reflex.componentes.rotas import PAGINAS

__all__ = [
    "bloco", "botao", "botao_excluir", "campo", "celula", "celula_opcional",
    "conteudo_pagina", "entrada_texto", "tabela",
    "busca_lista", "celula_estorno", "dialogo_estorno", "mais_detalhes", "medidor",
    "toast", "menu_lateral", "nav_inferior_movel", "layout_pagina",
    "cartao_stats", "badge_tipo", "page_header", "select_de_lista", "PAGINAS",
]
