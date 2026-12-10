#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Inicio — resumo, alertas e ultimos movimentos."""

import reflex as rx

from app_reflex.componentes import (
    bloco, cartao_stats, conteudo_pagina, layout_pagina, page_header, toast,
)
from app_reflex.componentes.estilos import (
    AVISO, NORMAL, OK, PEQUENO, SUAVE, TEXTO, TINTA,
)
from app_reflex.estados import DashboardState


def _alerta(alerta: dict) -> rx.Component:
    return rx.hstack(
        rx.icon(tag="triangle-alert", width="1.125rem", height="1.125rem", color=AVISO),
        rx.text(
            f"{alerta['nome']}: saldo {alerta['saldo']} (mínimo {alerta['estoque_minimo']})",
            font_size=NORMAL,
            color=AVISO,
        ),
        spacing="3",
        align="center",
        padding="0.375rem 0",
        width="100%",
    )


def _movimento(titulo: str, detalhe, qtd, cor: str) -> rx.Component:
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
    return _movimento(f"{r['filial']}, {r['departamento']}", r["item"], r["qtd_txt"], TINTA)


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
    cartoes = [
        ("Itens cadastrados", "total_itens", "package", TINTA),
        ("Filiais", "total_filiais", "building-2", TINTA),
        ("Departamentos", "total_deptos", "layers", TINTA),
        ("Tinta em estoque (L)", "saldo_litros", "droplets", OK),
        ("Toner e cartucho (un)", "saldo_unidades", "boxes", OK),
    ]
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Início", "Como está o estoque hoje"),
            rx.grid(
                *[cartao_stats(t, page.stats[chave], icone, cor) for t, chave, icone, cor in cartoes],
                columns=rx.breakpoints(initial="1", sm="2", md="3", lg="5"),
                spacing="4",
                width="100%",
            ),
            rx.cond(
                page.alertas.length() > 0,
                bloco(
                    rx.foreach(page.alertas, _alerta),
                    titulo="Precisa repor",
                    background="#fff8e6",
                    border="1px solid #e8c877",
                ),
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
