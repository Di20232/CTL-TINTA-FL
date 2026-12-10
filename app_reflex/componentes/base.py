#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pecas unicas de cartao, campo, botao, tabela e pagina."""

import reflex as rx

from app_reflex.componentes.estilos import (
    CARTAO, FALTA, LINHA, NORMAL, PAPEL, PEQUENO, SUAVE, TEXTO, TINTA, TINTA_HOVER,
)


def conteudo_pagina(*filhos) -> rx.Component:
    return rx.container(
        rx.vstack(*filhos, width="100%", spacing="5"),
        padding=rx.breakpoints(initial="1rem", sm="2rem"),
        max_width="80rem",
    )


def bloco(*filhos, titulo: str = "", **props) -> rx.Component:
    """Cartao branco, com titulo opcional."""
    if titulo:
        filhos = (
            rx.heading(titulo, as_="h2", font_size="1.125rem", color=TEXTO, margin_bottom="0.75rem"),
            *filhos,
        )
    return rx.box(*filhos, **{**CARTAO, **props})


def campo(rotulo, controle: rx.Component, dica: str = "") -> rx.Component:
    """Rotulo ligado ao controle: clicar no texto foca o campo."""
    return rx.el.label(
        rx.text(rotulo, font_size=PEQUENO, font_weight="600", color=TEXTO),
        controle,
        rx.text(dica, font_size=PEQUENO, color=SUAVE) if dica else rx.fragment(),
        display="flex",
        flex_direction="column",
        gap="0.375rem",
        width="100%",
        min_width="0",
    )


def entrada_texto(**props) -> rx.Component:
    return rx.input(width="100%", background=PAPEL, color=TEXTO, **props)


_VARIANTES = {
    "primario": (TINTA, PAPEL, TINTA, TINTA_HOVER),
    "secundario": (PAPEL, TINTA, TINTA, "#e8eefb"),
    "alerta": ("#8a5200", PAPEL, "#8a5200", "#6f4200"),
    "perigo": (FALTA, PAPEL, FALTA, "#8f1e18"),
}


def botao(texto, icone: str = "", variante: str = "primario", **props) -> rx.Component:
    fundo, cor, borda, hover = _VARIANTES[variante]
    return rx.button(
        rx.icon(tag=icone, width="1.125rem", height="1.125rem") if icone else rx.fragment(),
        texto,
        background=fundo,
        color=cor,
        border=f"1px solid {borda}",
        border_radius="0.5rem",
        padding_x="1.25rem",
        font_size=NORMAL,
        font_weight="600",
        _hover={"background": hover},
        **props,
    )


def botao_excluir(nome, ao_clicar) -> rx.Component:
    return rx.button(
        rx.icon(tag="trash-2", width="1.125rem", height="1.125rem"),
        on_click=ao_clicar,
        type="button",
        variant="ghost",
        color=FALTA,
        margin="0",
        aria_label=f"Excluir {nome}",
    )


def celula(conteudo, **props) -> rx.Component:
    return rx.table.cell(
        rx.text(conteudo, font_size=PEQUENO, **{"color": TEXTO, **props}),
        padding="0.75rem",
    )


def celula_opcional(valor) -> rx.Component:
    return rx.table.cell(
        rx.text(rx.cond(valor, valor, "-"), font_size=PEQUENO, color=SUAVE),
        padding="0.75rem",
    )


def tabela(colunas: list[str], corpo, vazio: str, tem_linhas) -> rx.Component:
    return rx.cond(
        tem_linhas,
        rx.box(
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        *[
                            rx.table.column_header_cell(
                                c, padding="0.75rem", font_size=PEQUENO, color=SUAVE,
                                border_bottom=f"1px solid {LINHA}",
                            )
                            for c in colunas
                        ]
                    )
                ),
                rx.table.body(corpo),
                width="100%",
                size="2",
            ),
            overflow_x="auto",
            width="100%",
        ),
        rx.text(vazio, font_size=NORMAL, color=SUAVE, padding="0.75rem 0"),
    )
