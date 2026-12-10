#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Select reativo — gera opcoes a partir de Var de lista de dicts."""

import reflex as rx

from app_reflex.componentes.estilos import LINHA, PAPEL, TEXTO


def select_de_lista(
    itens: list,
    name: str,
    campo_valor: str = "id",
    campo_label: str = "nome",
    placeholder: str = "Selecione",
    **props,
) -> rx.Component:
    """Cada item deve conter 'id' (valor) e 'nome' (rotulo)."""
    return rx.select.root(
        rx.select.trigger(
            placeholder=placeholder,
            width="100%",
            css={"background": PAPEL, "color": TEXTO, "border": f"1px solid {LINHA}"},
        ),
        rx.select.content(
            rx.select.group(
                rx.foreach(
                    itens,
                    # o Radix compara texto: valor numerico deixava o campo em branco
                    lambda i: rx.select.item(
                        i[campo_label], value=i[campo_valor].to_string()
                    ),
                ),
            ),
        ),
        name=name,
        width="100%",
        **props,
    )
