#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Estoque — saldo de cada item, com busca."""

import reflex as rx

from app_reflex.componentes import (
    bloco, campo, conteudo_pagina, entrada_texto, layout_pagina, linha_nivel,
    page_header, toast,
)
from app_reflex.componentes.estilos import NORMAL, SUAVE, TEXTO
from app_reflex.estados import EstoqueState


def estoque() -> rx.Component:
    page = EstoqueState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Estoque", "A marca preta na barra é o estoque mínimo"),
            rx.text(
                f"{page.total_litros} L de tinta e {page.total_unidades} un de toner e cartucho. "
                f"{page.total_falta} item(s) para repor.",
                font_size=NORMAL, color=TEXTO,
            ),
            bloco(
                rx.flex(
                    campo("Buscar item", entrada_texto(
                        type="search", placeholder="Nome do toner, tinta ou cartucho",
                        value=page.busca, on_change=page.buscar,
                    )),
                    rx.el.label(
                        rx.checkbox(checked=page.so_falta, on_change=page.mostrar_so_falta, size="3"),
                        rx.text("Só os que precisam repor", font_size=NORMAL, color=TEXTO),
                        display="flex", align_items="center", gap="0.5rem",
                        min_height="44px", cursor="pointer", flex_shrink="0",
                    ),
                    gap="1rem",
                    align="end",
                    wrap="wrap",
                ),
                rx.cond(
                    page.visiveis.length() > 0,
                    rx.box(rx.foreach(page.visiveis, linha_nivel), margin_top="0.5rem"),
                    rx.text(
                        rx.cond(
                            page.estoque.length() > 0,
                            "Nenhum item com esse filtro. Limpe a busca para ver todos.",
                            "Nenhum item cadastrado ainda. Cadastre o primeiro em Cadastros.",
                        ),
                        font_size=NORMAL, color=SUAVE, padding_top="1rem",
                    ),
                ),
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/estoque"), on_mount=page.carregar, width="100%")
