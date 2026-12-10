#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Layout: menu lateral no computador, barra inferior no celular."""

import reflex as rx

from app_reflex.componentes.estilos import (
    FUNDO, LINHA, MENU, MENU_TEXTO, NORMAL, PAPEL, PEQUENO, SUAVE, TINTA,
)
from app_reflex.componentes.rotas import PAGINAS

NO_CELULAR = 4


def _atual(ativa: bool) -> dict:
    return {"aria-current": "page"} if ativa else {}


def menu_lateral(rota_atual: str) -> rx.Component:
    return rx.el.aside(
        rx.text("Controle de Tinta", font_size="1.125rem", font_weight="700", color=PAPEL, padding="0 0.75rem 1rem"),
        rx.el.nav(
            *[
                rx.link(
                    rx.icon(tag=icone, width="1.25rem", height="1.25rem"),
                    nome,
                    href=rota,
                    display="flex",
                    align_items="center",
                    gap="0.75rem",
                    min_height="44px",
                    padding="0 0.75rem",
                    border_radius="0.5rem",
                    font_size=NORMAL,
                    font_weight="700" if rota == rota_atual else "400",
                    color=MENU if rota == rota_atual else MENU_TEXTO,
                    background=PAPEL if rota == rota_atual else "transparent",
                    text_decoration="none",
                    custom_attrs=_atual(rota == rota_atual),
                )
                for rota, nome, icone in PAGINAS
            ],
            aria_label="Principal",
            display="flex",
            flex_direction="column",
            gap="0.25rem",
        ),
        position="fixed",
        left="0",
        top="0",
        height="100vh",
        width="15rem",
        padding="1.25rem 0.75rem",
        background=MENU,
        overflow_y="auto",
        z_index="40",
        display=rx.breakpoints(initial="none", sm="block"),
    )


def _item_barra(nome: str, icone: str, ativa: bool) -> rx.Component:
    return rx.flex(
        rx.icon(tag=icone, width="1.25rem", height="1.25rem"),
        rx.text(nome, font_size=PEQUENO, line_height="1.2"),
        direction="column",
        align="center",
        justify="center",
        gap="0.125rem",
        min_height="52px",
        width="100%",
        color=TINTA if ativa else SUAVE,
        font_weight="700" if ativa else "400",
        border_top=f"3px solid {TINTA if ativa else 'transparent'}",
    )


def nav_inferior_movel(rota_atual: str) -> rx.Component:
    resto = PAGINAS[NO_CELULAR:]
    return rx.el.nav(
        *[
            rx.link(
                _item_barra(nome, icone, rota == rota_atual),
                href=rota,
                flex="1",
                text_decoration="none",
                custom_attrs=_atual(rota == rota_atual),
            )
            for rota, nome, icone in PAGINAS[:NO_CELULAR]
        ],
        rx.menu.root(
            rx.menu.trigger(
                rx.el.button(
                    _item_barra("Mais", "ellipsis", rota_atual in [r for r, _, _ in resto]),
                    type="button",
                    flex="1",
                    background="transparent",
                    border="none",
                    padding="0",
                    cursor="pointer",
                ),
            ),
            rx.menu.content(
                *[
                    rx.menu.item(nome, on_click=rx.redirect(rota), min_height="44px", font_size=NORMAL)
                    for rota, nome, _ in resto
                ],
                side="top",
            ),
        ),
        aria_label="Principal",
        position="fixed",
        bottom="0",
        left="0",
        width="100%",
        background=PAPEL,
        border_top=f"1px solid {LINHA}",
        z_index="50",
        display=rx.breakpoints(initial="flex", sm="none"),
    )


def layout_pagina(conteudo: rx.Component, rota: str) -> rx.Component:
    """Envolve a pagina com o menu (computador) e a barra inferior (celular)."""
    return rx.box(
        menu_lateral(rota),
        nav_inferior_movel(rota),
        rx.el.main(
            conteudo,
            margin_left=rx.breakpoints(initial="0", sm="15rem"),
            padding_bottom=rx.breakpoints(initial="5rem", sm="0"),
            min_height="100vh",
        ),
        width="100%",
        min_height="100vh",
        background=FUNDO,
    )
