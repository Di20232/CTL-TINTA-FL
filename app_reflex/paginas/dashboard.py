#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Inicio — niveis de cada item como cartuchos, e o que entrou e saiu."""

import reflex as rx

from app_reflex.componentes import botao, conteudo_pagina, layout_pagina, toast
from app_reflex.componentes.estilos import (
    FALTA, LINHA, NORMAL, OK, PAPEL, PEQUENO, SUAVE, TEXTO, TINTA,
)
from app_reflex.estados import DashboardState

TINTA_CLARA = "#4f86f7"
FALTA_CLARA = "#e2574c"


def _destaque() -> rx.Component:
    """Frase de abertura: o numero que importa, grande, na cor da situacao."""
    page = DashboardState
    falta = page.total_repor > 0
    return rx.flex(
        rx.box(
            rx.text(
                rx.cond(page.hoje_txt != "", f"{page.saudacao_txt}, {page.usuario_nome}. Hoje é {page.hoje_txt}.", " "),
                font_size=NORMAL, color=SUAVE, min_height="1.5em",
            ),
            rx.heading(
                rx.cond(
                    falta,
                    rx.fragment(
                        rx.el.span(page.total_repor, color=FALTA),
                        rx.cond(page.total_repor == 1, " item precisa de reposição", " itens precisam de reposição"),
                    ),
                    rx.el.span("Tudo acima do estoque mínimo", color=OK),
                ),
                as_="h1",
                font_size=["1.75rem", "2.25rem"],
                line_height="1.15",
                letter_spacing="-0.01em",
                color=TEXTO,
                margin_top="0.25rem",
            ),
            max_width="40rem",
        ),
        rx.flex(
            botao("Enviar para filial", "truck", on_click=rx.redirect("/despacho")),
            botao("Receber material", "package-plus", "secundario", on_click=rx.redirect("/entrada")),
            gap="0.75rem",
            wrap="wrap",
        ),
        justify="between",
        align="end",
        gap="1.25rem",
        wrap="wrap",
        width="100%",
        padding_bottom="0.5rem",
    )


def _cartucho(item: dict) -> rx.Component:
    """Um item como cartucho: a tinta sobe ate o saldo; a linha tracejada e o minimo."""
    baixo = item["baixo"]
    return rx.flex(
        rx.box(
            rx.box(
                position="absolute", left="0", right="0", bottom="0",
                height=f"{item['pct']}%",
                background=rx.cond(
                    baixo,
                    f"linear-gradient(180deg, {FALTA_CLARA}, {FALTA})",
                    f"linear-gradient(180deg, {TINTA_CLARA}, {TINTA})",
                ),
                transition="height 0.6s ease",
            ),
            rx.box(
                position="absolute", left="0", right="0",
                bottom=f"{item['min_pct']}%",
                border_top=f"2px dashed {TEXTO}",
                opacity="0.55",
            ),
            position="relative",
            width=["2.75rem", "3.25rem"],
            height=["6.5rem", "8.5rem"],
            border_radius="0.875rem 0.875rem 0.5rem 0.5rem",
            border=f"2px solid {LINHA}",
            background="#e9edf3",
            overflow="hidden",
            aria_hidden="true",
        ),
        rx.text(
            item["qtd_txt"], font_size="1.125rem", font_weight="800",
            color=rx.cond(baixo, FALTA, TEXTO), margin_top="0.625rem", white_space="nowrap",
        ),
        rx.text(
            item["nome"], font_size=PEQUENO, color=TEXTO, text_align="center", line_height="1.25",
            style={"display": "-webkit-box", "-webkit-line-clamp": "2", "-webkit-box-orient": "vertical", "overflow": "hidden"},
        ),
        rx.text(
            rx.cond(baixo, f"Repor, mín. {item['min_txt']}", f"Mín. {item['min_txt']}"),
            font_size=PEQUENO, color=rx.cond(baixo, FALTA, SUAVE), font_weight=rx.cond(baixo, "700", "400"),
            text_align="center",
        ),
        direction="column",
        align="center",
        gap="0.125rem",
        padding=["0.75rem 0.25rem", "1rem 0.5rem"],
        title=item["nome"],
    )


def _niveis() -> rx.Component:
    page = DashboardState
    return rx.box(
        rx.flex(
            rx.heading("Níveis do estoque", as_="h2", font_size="1.25rem", color=TEXTO),
            rx.flex(
                rx.box(width="1.5rem", border_top=f"2px dashed {TEXTO}", opacity="0.55"),
                rx.text("estoque mínimo", font_size=PEQUENO, color=SUAVE),
                rx.link("Ver estoque", href="/estoque", font_size=PEQUENO, font_weight="600", color=TINTA, margin_left="0.75rem"),
                align="center",
                gap="0.5rem",
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="0.5rem",
            margin_bottom="0.5rem",
        ),
        rx.cond(
            page.niveis.length() > 0,
            rx.box(
                rx.foreach(page.niveis, _cartucho),
                display="grid",
                grid_template_columns=["repeat(3, minmax(0, 1fr))", "repeat(auto-fill, minmax(7.5rem, 1fr))"],
                column_gap="0.5rem",
                background=PAPEL,
                border=f"1px solid {LINHA}",
                border_radius="0.75rem",
                padding="0.5rem",
            ),
            rx.text(
                "Nenhum item cadastrado ainda. Cadastre o primeiro em Cadastros.",
                font_size=NORMAL, color=SUAVE,
            ),
        ),
        width="100%",
    )


def _movimento(icone: str, cor: str, titulo, detalhe, qtd, data) -> rx.Component:
    return rx.flex(
        rx.flex(
            rx.icon(tag=icone, width="1.125rem", height="1.125rem", color=cor),
            width="2.25rem", height="2.25rem", flex_shrink="0",
            align="center", justify="center",
            border_radius="999px", background=f"{cor}14",
        ),
        rx.box(
            rx.text(titulo, font_size=NORMAL, color=TEXTO, font_weight="600"),
            rx.text(detalhe, font_size=PEQUENO, color=SUAVE),
            flex="1",
            min_width="0",
        ),
        rx.box(
            rx.text(qtd, font_size=NORMAL, font_weight="800", color=cor, white_space="nowrap", text_align="right"),
            rx.text(data, font_size=PEQUENO, color=SUAVE, text_align="right"),
        ),
        gap="0.75rem",
        align="center",
        padding="0.75rem 0",
        border_bottom=f"1px solid {LINHA}",
    )


def _envio(r: dict) -> rx.Component:
    return _movimento("truck", TINTA, r["filial"], f"{r['item']}, {r['departamento']}", f"−{r['qtd_txt']}", r["data"])


def _recebimento(r: dict) -> rx.Component:
    detalhe = rx.cond(r["fornecedor"], r["fornecedor"], "Recebimento")
    return _movimento("package-plus", OK, r["nome"], detalhe, f"+{r['qtd_txt']}", r["data"])


def _coluna(titulo: str, itens, linha, vazio: str, rota: str) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.heading(titulo, as_="h2", font_size="1.25rem", color=TEXTO),
            rx.link("Ver todos", href=rota, font_size=PEQUENO, font_weight="600", color=TINTA),
            justify="between",
            align="center",
        ),
        rx.cond(
            itens.length() > 0,
            rx.box(rx.foreach(itens, linha)),
            rx.text(vazio, font_size=NORMAL, color=SUAVE, padding_top="0.75rem"),
        ),
        width="100%",
        min_width="0",
    )


def dashboard() -> rx.Component:
    page = DashboardState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            _destaque(),
            _niveis(),
            rx.grid(
                _coluna("Saiu", page.ult_despachos, _envio, "Nenhum envio registrado ainda.", "/despacho"),
                _coluna("Entrou", page.ult_entradas, _recebimento, "Nenhum recebimento registrado ainda.", "/entrada"),
                columns=rx.breakpoints(initial="1", md="2"),
                column_gap="2.5rem",
                row_gap="1.5rem",
                width="100%",
                padding_top="0.5rem",
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/"), on_mount=page.carregar, width="100%")
