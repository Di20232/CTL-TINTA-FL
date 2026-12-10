#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Estoque — saldo de cada item."""

import reflex as rx

from app_reflex.componentes import (
    badge_tipo, bloco, celula, conteudo_pagina, layout_pagina, page_header, tabela, toast,
)
from app_reflex.componentes.estilos import FALTA, NORMAL, OK, TEXTO
from app_reflex.estados import EstoqueState


def _linha(item: dict) -> rx.Component:
    """Fundo vermelho claro e texto "Repor" quando o saldo chega ao minimo."""
    return rx.table.row(
        celula(item["nome"], font_weight="600"),
        rx.table.cell(badge_tipo(item["tipo"]), padding="0.75rem"),
        celula(item["min_txt"]),
        celula(item["ent_txt"], color=OK),
        celula(item["sai_txt"], color=FALTA),
        celula(item["qtd_txt"], font_weight="700"),
        celula(
            rx.cond(item["baixo"], "Repor", "Em dia"),
            font_weight="700",
            color=rx.cond(item["baixo"], FALTA, OK),
        ),
        background=rx.cond(item["baixo"], "#fdecea", "transparent"),
    )


def estoque() -> rx.Component:
    page = EstoqueState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Estoque", "Saldo de cada item"),
            rx.flex(
                rx.text(f"{page.total_itens} item(s) cadastrados", font_size=NORMAL, color=TEXTO),
                rx.text(
                    f"{page.total_litros} L de tinta e {page.total_unidades} un de toner e cartucho",
                    font_size=NORMAL, color=TEXTO,
                ),
                column_gap="1.5rem",
                wrap="wrap",
            ),
            bloco(
                tabela(
                    ["Item", "Tipo", "Mínimo", "Entradas", "Saídas", "Saldo", "Situação"],
                    rx.foreach(page.estoque, _linha),
                    "Nenhum item cadastrado ainda. Cadastre o primeiro em Cadastros.",
                    page.estoque.length() > 0,  # type: ignore
                ),
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/estoque"), on_mount=page.carregar, width="100%")
