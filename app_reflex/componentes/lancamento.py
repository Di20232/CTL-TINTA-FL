#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pecas das telas Enviar e Receber: medidor, busca, detalhes e estorno."""

import reflex as rx

from app_reflex.componentes.base import botao
from app_reflex.componentes.estilos import (
    FALTA, LINHA, NORMAL, OK, PAPEL, PEQUENO, SUAVE, TEXTO, TINTA,
)
from app_reflex.estados.estado_base import EstadoBase


def medidor(saldo_txt, minimo_txt, pct, minimo_pct, baixo) -> rx.Component:
    """Barra com o saldo do item e a marca do estoque minimo."""
    cor = rx.cond(baixo, FALTA, OK)
    return rx.box(
        rx.flex(
            rx.text(f"Em estoque: {saldo_txt}", font_size=NORMAL, font_weight="700", color=cor),
            rx.text(
                rx.cond(baixo, f"Repor. Mínimo {minimo_txt}", f"Mínimo {minimo_txt}"),
                font_size=PEQUENO, color=SUAVE,
            ),
            justify="between",
            gap="0.75rem",
            wrap="wrap",
        ),
        rx.box(
            rx.box(position="absolute", top="0", bottom="0", left="0", width=f"{pct}%", background=cor),
            rx.box(position="absolute", top="0", bottom="0", left=f"{minimo_pct}%", width="2px", background=TEXTO),
            position="relative",
            height="0.875rem",
            margin_top="0.375rem",
            border_radius="3px",
            overflow="hidden",
            background="#e6e9ee",
            aria_hidden="true",
        ),
        width="100%",
    )


def busca_lista(itens: list, name: str, placeholder: str, **props) -> rx.Component:
    """Campo de texto com sugestoes: digitar filtra a lista (datalist do navegador)."""
    lista = f"lista-{name}"
    return rx.fragment(
        rx.input(
            name=name, list=lista, placeholder=placeholder, required=True,
            auto_complete=False, width="100%", background=PAPEL, color=TEXTO, **props,
        ),
        rx.el.datalist(rx.foreach(itens, lambda i: rx.el.option(value=i["nome"])), id=lista),
    )


def mais_detalhes(*campos) -> rx.Component:
    return rx.el.details(
        rx.el.summary(
            "Mais detalhes (opcional)",
            color=TINTA, font_weight="600", font_size=NORMAL, cursor="pointer",
            padding="0.625rem 0",
        ),
        rx.vstack(*campos, spacing="4", width="100%", padding_top="0.5rem"),
        width="100%",
    )


def celula_estorno(linha: dict) -> rx.Component:
    """Botao Estornar, ou a data em que o lancamento foi estornado."""
    return rx.table.cell(
        rx.cond(
            linha["estornado"],
            rx.text(linha["estornado"], font_size=PEQUENO, color=SUAVE),
            botao(
                "Estornar", variante="secundario", type="button",
                on_click=EstadoBase.pedir_estorno(
                    linha["id"], f"{linha['qtd_txt']} de {linha['data']}"
                ),
            ),
        ),
        padding="0.5rem",
    )


def dialogo_estorno(titulo: str, ao_confirmar) -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(titulo, color=TEXTO),
            rx.alert_dialog.description(
                f"Estornar o lançamento de {EstadoBase.estorno_texto}? "
                "Ele continua na lista, mas deixa de contar no saldo.",
                font_size=NORMAL, color=SUAVE,
            ),
            rx.flex(
                rx.alert_dialog.cancel(
                    botao("Voltar", variante="secundario", on_click=EstadoBase.cancelar_estorno)
                ),
                botao("Estornar", variante="perigo", on_click=ao_confirmar(EstadoBase.estorno_id)),
                gap="0.75rem",
                justify="end",
                margin_top="1.25rem",
                padding_top="1rem",
                border_top=f"1px solid {LINHA}",
            ),
            max_width="26rem",
            background=PAPEL,
        ),
        open=EstadoBase.estorno_id > 0,
        on_open_change=EstadoBase.cancelar_estorno,
    )


def linha_nivel(item: dict) -> rx.Component:
    """Item do estoque com selo de tipo e medidor (Inicio e Estoque)."""
    from app_reflex.componentes.badges import badge_tipo
    return rx.box(
        rx.flex(
            rx.text(item["nome"], font_size=NORMAL, font_weight="700", color=TEXTO),
            badge_tipo(item["tipo"]),
            gap="0.5rem",
            align="center",
            wrap="wrap",
            margin_bottom="0.375rem",
        ),
        medidor(item["qtd_txt"], item["min_txt"], item["pct"], item["min_pct"], item["baixo"]),
        rx.text(item["mov_txt"], font_size=PEQUENO, color=SUAVE, margin_top="0.25rem"),
        padding="0.875rem 0",
        border_bottom=f"1px solid {LINHA}",
        width="100%",
    )
