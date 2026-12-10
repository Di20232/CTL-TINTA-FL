#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Componente cabecalho padrao das paginas com título semântico h1 e responsividade."""

import reflex as rx


def page_header(titulo: str, subtitulo: str, icone: str) -> rx.Component:
    """Cabeçalho padrão das páginas com elemento semântico h1 e ajuste responsivo."""
    return rx.hstack(
        rx.vstack(
            rx.heading(
                titulo,
                as_="h1",
                font_size=rx.breakpoints({"initial": "1.25rem", "sm": "1.5rem"}),
                font_weight="700",
                color="#1e293b",
            ),
            rx.text(
                subtitulo,
                font_size=rx.breakpoints({"initial": "0.813rem", "sm": "0.875rem"}),
                color="#64748b",
                margin_top="0.125rem",
            ),
            spacing="0",
            align="start",
        ),
        rx.box(
            rx.icon(tag=icone, width=rx.breakpoints({"initial": "1.25rem", "sm": "1.5rem"}), height=rx.breakpoints({"initial": "1.25rem", "sm": "1.5rem"}), color="#94a3b8"),
            display=rx.breakpoints({"initial": "none", "sm": "flex"}),
        ),
        justify="between",
        align="center",
        width="100%",
        margin_bottom=rx.breakpoints({"initial": "1.25rem", "sm": "2rem"}),
    )
