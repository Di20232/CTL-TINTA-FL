#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Inicio — o que repor, atalhos e ultimos movimentos."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, conteudo_pagina, layout_pagina, linha_nivel, page_header, toast,
)
from app_reflex.componentes.estilos import NORMAL, OK, PEQUENO, SUAVE, TEXTO, TINTA
from app_reflex.estados import DashboardState


def _movimento(titulo, detalhe, qtd, cor: str) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.text(titulo, font_size=NORMAL, color=TEXTO),
            rx.text(detalhe, font_size=PEQUENO, color=SUAVE),
        ),
        rx.text(qtd, font_size=NORMAL, font_weight="700", color=cor, white_space="nowrap"),
        justify="between",
        align="center",
        gap="1rem",
        width="100%",
        padding="0.5rem 0",
    )


def _recebimento(r: dict) -> rx.Component:
    return _movimento(r["nome"], rx.cond(r["fornecedor"], f"{r['data']}, {r['fornecedor']}", r["data"]),
                      f"+{r['qtd_txt']}", OK)


def _envio(r: dict) -> rx.Component:
    return _movimento(f"{r['filial']}, {r['departamento']}", f"{r['data']}, {r['item']}", r["qtd_txt"], TINTA)


def _lista(titulo: str, itens: list, linha, vazio: str) -> rx.Component:
    return bloco(
        rx.cond(
            itens.length() > 0,
            rx.box(rx.foreach(itens, linha), width="100%"),
            rx.text(vazio, font_size=NORMAL, color=SUAVE),
        ),
        titulo=titulo,
    )


def dashboard() -> rx.Component:
    page = DashboardState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header(
                "Início",
                rx.cond(
                    page.repor.length() > 0,
                    f"{page.repor.length()} de {page.total_itens} itens precisam de reposição",
                    "Tudo acima do estoque mínimo",
                ),
            ),
            rx.flex(
                botao("Enviar para filial", "truck", on_click=rx.redirect("/despacho")),
                botao("Receber material", "package-plus", "secundario", on_click=rx.redirect("/entrada")),
                gap="0.75rem",
                wrap="wrap",
            ),
            rx.cond(
                page.repor.length() > 0,
                bloco(rx.foreach(page.repor, linha_nivel), titulo="Precisa repor"),
            ),
            rx.grid(
                _lista("Últimos envios", page.ult_despachos, _envio, "Nenhum envio registrado ainda."),
                _lista("Últimos recebimentos", page.ult_entradas, _recebimento, "Nenhum recebimento registrado ainda."),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                width="100%",
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/"), on_mount=page.carregar, width="100%")
