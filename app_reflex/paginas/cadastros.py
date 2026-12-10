#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Cadastros — filiais, departamentos e itens."""

import reflex as rx

from app_reflex.componentes import (
    badge_tipo, bloco, botao, botao_excluir, campo, celula, conteudo_pagina,
    entrada_texto, layout_pagina, page_header, tabela, toast,
)
from app_reflex.componentes.estilos import LINHA, NORMAL, PAPEL, SUAVE, TEXTO
from app_reflex.estados import CadastrosState


def _bloco_nomes(titulo: str, rotulo: str, tabela_db: str, itens: list, ao_adicionar) -> rx.Component:
    """Lista simples (filiais e departamentos): um campo de nome e a lixeira."""
    page = CadastrosState
    return bloco(
        rx.form.root(
            rx.flex(
                campo(rotulo, entrada_texto(name="nome", required=True)),
                botao("Adicionar", "plus", type="submit", flex_shrink="0"),
                gap="0.75rem",
                align="end",
            ),
            on_submit=ao_adicionar,
            reset_on_submit=True,
            width="100%",
        ),
        rx.box(
            rx.foreach(
                itens,
                lambda i: rx.flex(
                    rx.text(i["nome"], font_size=NORMAL, color=TEXTO),
                    botao_excluir(i["nome"], page.excluir(tabela_db, i["id"])),
                    justify="between",
                    align="center",
                    gap="0.75rem",
                    border_bottom=f"1px solid {LINHA}",
                    padding="0.25rem 0",
                ),
            ),
            margin_top="0.75rem",
        ),
        titulo=titulo,
    )


def _linha_item(i: dict) -> rx.Component:
    page = CadastrosState
    return rx.table.row(
        celula(i["nome"], font_weight="600"),
        rx.table.cell(badge_tipo(i["tipo"]), padding="0.75rem"),
        celula(i["min_txt"]),
        rx.table.cell(botao_excluir(i["nome"], page.excluir("itens", i["id"])), padding="0.5rem"),
    )


def _bloco_itens() -> rx.Component:
    page = CadastrosState
    return bloco(
        rx.form.root(
            rx.grid(
                campo("Nome", entrada_texto(name="nome", placeholder="Ex: Toner HP 12A", required=True)),
                campo("Tipo", rx.select(
                    ["Toner", "Tinta", "Cartucho"], name="tipo", width="100%", default_value="Toner",
                )),
                campo("Estoque mínimo", entrada_texto(
                    name="estoque_minimo", type="number", min=0, step=1,
                ), dica="Vazio usa o padrão: tinta 1 L, toner 5 un"),
                rx.flex(botao("Adicionar item", "plus", type="submit", width="100%"), align="center"),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
                width="100%",
            ),
            on_submit=page.adicionar_item,
            reset_on_submit=True,
            width="100%",
        ),
        rx.box(
            tabela(
                ["Item", "Tipo", "Mínimo", "Excluir"],
                rx.foreach(page.itens, _linha_item),
                "Nenhum item cadastrado ainda. Use os campos acima.",
                page.itens.length() > 0,
            ),
            margin_top="1rem",
            width="100%",
        ),
        titulo="Itens de suprimento",
    )


def _dialog_exclusao() -> rx.Component:
    """Toda exclusao passa por aqui."""
    page = CadastrosState
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title("Excluir registro?", color=TEXTO),
            rx.alert_dialog.description(
                rx.cond(
                    page.confirm_total > 0,
                    f"O registro '{page.confirm_nome}' possui {page.confirm_total} "
                    f"{page.confirm_rotulo} vinculado(s). Excluir remove também "
                    f"esses lançamentos. Deseja continuar?",
                    f"Excluir '{page.confirm_nome}'? Não dá para desfazer.",
                ),
                font_size=NORMAL,
                color=SUAVE,
                margin_top="0.5rem",
            ),
            rx.flex(
                rx.alert_dialog.cancel(
                    botao("Cancelar", variante="secundario", on_click=page.cancelar_exclusao)
                ),
                rx.alert_dialog.action(
                    botao(
                        rx.cond(page.confirm_total > 0, "Excluir tudo", "Excluir"),
                        variante="perigo",
                        on_click=page.confirmar_exclusao_cascata,
                    )
                ),
                gap="0.75rem",
                justify="end",
                margin_top="1.25rem",
            ),
            max_width="26rem",
            background=PAPEL,
        ),
        open=page.confirm_open,
        on_open_change=page.cancelar_exclusao,
    )


def cadastros() -> rx.Component:
    page = CadastrosState
    conteudo = rx.box(
        toast(),
        _dialog_exclusao(),
        conteudo_pagina(
            page_header("Cadastros", "Filiais, departamentos e itens"),
            rx.grid(
                _bloco_nomes("Filiais", "Nome da filial", "filiais", page.filiais, page.adicionar_filial),
                _bloco_nomes("Departamentos", "Nome do departamento", "departamentos", page.deptos, page.adicionar_depto),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                width="100%",
            ),
            _bloco_itens(),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/cadastros"), on_mount=page.carregar, width="100%")
