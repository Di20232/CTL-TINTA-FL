#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Componente de layout responsivo unificado: sidebar no desktop, bottom nav no mobile."""

import reflex as rx

from app_reflex.componentes.estilos import BORDA
from app_reflex.componentes.rotas import PAGINAS


def menu_lateral() -> rx.Component:
    """Retorna o menu lateral para uso exclusivo em desktop (sm ou superior)."""
    return rx.el.aside(
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.icon(tag="droplets", width="1.25rem", height="1.25rem", color="white"),
                    width="2.25rem",
                    height="2.25rem",
                    border_radius="0.75rem",
                    background="linear-gradient(135deg, #3b82f6, #2563eb)",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                ),
                rx.vstack(
                    rx.text("Controle de Tinta", font_size="0.875rem", font_weight="700", color="#1e293b", spacing="0"),
                    rx.text("Filiais", font_size="0.688rem", color="#94a3b8", font_weight="500"),
                    spacing="0",
                ),
                spacing="3",
                align="center",
                width="100%",
            ),
            rx.vstack(
                *[
                    rx.link(
                        rx.hstack(
                            rx.icon(tag=icone, width="18px", height="18px"),
                            rx.text(
                                nome,
                                font_size="0.875rem",
                                font_weight="500",
                            ),
                            spacing="3",
                            align="center",
                            width="100%",
                        ),
                        href=rota,
                        width="100%",
                        padding="0.625rem 0.75rem",
                        border_radius="0.5rem",
                        color="#475569",
                        transition="all 0.15s ease",
                        _hover={
                            "background": "rgba(59, 130, 246, 0.08)",
                            "color": "#2563eb",
                        },
                        class_name="sidebar-link",
                    )
                    for rota, nome, icone in PAGINAS
                ],
                width="100%",
                padding="1rem 0",
                spacing="1",
                flex="1",
            ),
            rx.box(
                rx.text(
                    "CTL-TINTA-FL v2.0",
                    font_size="0.688rem",
                    color="#94a3b8",
                ),
                width="100%",
                padding_top="1rem",
                border_top=f"1px solid {BORDA}",
            ),
            spacing="0",
            width="100%",
            height="100vh",
            display="flex",
            padding="1.5rem 1rem",
        ),
        position="fixed",
        left="0",
        top="0",
        height="100vh",
        width="16rem",
        background="white",
        border_right=f"1px solid {BORDA}",
        z_index="40",
        display=rx.breakpoints({"base": "none", "sm": "flex"}),
    )


def nav_inferior_movel() -> rx.Component:
    """Barra de navegação inferior fixa para visualização mobile (base)."""
    return rx.el.nav(
        rx.hstack(
            *[
                rx.link(
                    rx.vstack(
                        rx.icon(tag=icone, width="20px", height="20px"),
                        rx.text(
                            nome,
                            font_size="0.625rem",
                            font_weight="500",
                            text_align="center",
                            line_height="1",
                        ),
                        spacing="1",
                        align="center",
                        justify="center",
                        width="100%",
                    ),
                    href=rota,
                    flex="1",
                    padding="0.5rem 0.25rem",
                    color="#64748b",
                    _hover={"color": "#2563eb"},
                    _active={"color": "#2563eb"},
                    display="flex",
                    flex_direction="column",
                    align_items="center",
                    justify_content="center",
                    min_height="44px",
                )
                for rota, nome, icone in PAGINAS
            ],
            width="100%",
            justify="between",
            align="center",
            padding_x="0.25rem",
        ),
        position="fixed",
        bottom="0",
        left="0",
        width="100%",
        height="4.25rem",
        background="white",
        border_top=f"1px solid {BORDA}",
        box_shadow="0 -4px 6px -1px rgba(0, 0, 0, 0.05), 0 -2px 4px -1px rgba(0, 0, 0, 0.03)",
        z_index="50",
        display=rx.breakpoints({"base": "flex", "sm": "none"}),
        align_items="center",
    )


def layout_pagina(conteudo: rx.Component) -> rx.Component:
    """Envolve o conteúdo da página com o menu lateral (desktop) e a barra inferior (mobile)."""
    return rx.box(
        menu_lateral(),
        nav_inferior_movel(),
        rx.box(
            conteudo,
            margin_left=rx.breakpoints({"base": "0", "sm": "16rem"}),
            margin_bottom=rx.breakpoints({"base": "4.5rem", "sm": "0"}),
            min_height="100vh",
            background="#f8fafc",
            width="100%",
        ),
        width="100%",
        min_height="100vh",
        background="#f8fafc",
    )
