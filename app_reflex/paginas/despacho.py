#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Enviar — envio para filial, com confirmacao de estoque negativo."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, celula, celula_opcional, conteudo_pagina, entrada_texto,
    layout_pagina, page_header, select_de_lista, tabela, toast,
)
from app_reflex.componentes.estilos import AVISO, NORMAL, PAPEL, TEXTO
from app_reflex.estados import DespachoState


def _linha(item: dict) -> rx.Component:
    return rx.table.row(
        celula(item["data"]),
        celula(item["filial"], font_weight="600"),
        celula(item["departamento"]),
        celula(item["item"]),
        celula(item["qtd_txt"], font_weight="600"),
        celula_opcional(item["chamado"]),
        celula_opcional(item["recebido_por"]),
    )


def _formulario() -> rx.Component:
    page = DespachoState
    return rx.form.root(
        # campos travados enquanto aguarda confirmacao: o que se ve e o que sera gravado
        rx.el.fieldset(
            rx.grid(
                campo("Data (dd/mm/aaaa)", entrada_texto(
                    name="data", placeholder="Ex: 01/09/2026", required=True,
                    value=page.data, on_change=page.mudar_data,
                )),
                campo("Filial", select_de_lista(
                    page.filiais, name="filial_id", placeholder="Escolha a filial", required=True,
                )),
                campo("Departamento", select_de_lista(
                    page.deptos, name="departamento_id", placeholder="Escolha o departamento", required=True,
                )),
                campo("Item", select_de_lista(
                    page.itens, name="item_id", placeholder="Escolha o item", required=True,
                    on_change=page.ao_mudar_item,
                )),
                campo(f"Quantidade ({page.unidade})", entrada_texto(
                    name="quantidade", type="number", min=0, step="1", placeholder="0", required=True,
                )),
                campo("Número do chamado", entrada_texto(name="chamado", placeholder="Opcional")),
                campo("Recebido por", entrada_texto(name="recebedor", placeholder="Opcional")),
                campo("Observação", rx.text_area(
                    name="observacao", placeholder="Opcional", width="100%", rows="1",
                    background=PAPEL, color=TEXTO,
                )),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
                width="100%",
            ),
            disabled=page.confirmacao_pendente,
            border="none",
            padding="0",
            margin="0",
            min_width="0",
            width="100%",
        ),
        rx.cond(
            page.saldo_txt != "",
            rx.text(f"Saldo atual do item: {page.saldo_txt}", font_size=NORMAL, color=TEXTO, padding_top="1rem"),
        ),
        rx.cond(
            page.confirmacao_pendente,
            rx.text(
                "O estoque vai ficar negativo. Confirme para enviar assim mesmo.",
                font_size=NORMAL, font_weight="600", color=AVISO, padding_top="1rem",
            ),
        ),
        rx.flex(
            rx.cond(
                page.confirmacao_pendente,
                rx.fragment(
                    botao("Enviar mesmo assim", variante="alerta", type="button", on_click=page.confirmar),
                    botao("Cancelar", variante="secundario", type="button", on_click=page.cancelar),
                ),
                botao("Registrar envio", "truck", type="submit"),
            ),
            gap="0.75rem",
            wrap="wrap",
            padding_top="1rem",
        ),
        on_submit=page.salvar,
        key=page.form_versao,
        width="100%",
    )


def despacho() -> rx.Component:
    page = DespachoState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Enviar para filial", "Registre o que sai do estoque"),
            bloco(_formulario()),
            bloco(
                tabela(
                    ["Data", "Filial", "Departamento", "Item", "Quantidade", "Chamado", "Recebido por"],
                    rx.foreach(page.despachos, _linha),
                    "Nenhum envio registrado ainda. Use o formulário acima.",
                    page.despachos.length() > 0,
                ),
                titulo="Últimos envios",
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/despacho"), on_mount=page.carregar, width="100%")
