#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Enviar — envio para filial."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, celula, celula_estorno, celula_opcional,
    conteudo_pagina, dialogo_estorno, entrada_texto, layout_pagina, mais_detalhes,
    medidor, page_header, select_de_lista, tabela, toast,
)
from app_reflex.componentes.estilos import AVISO, NORMAL, PAPEL, SUAVE, TEXTO
from app_reflex.estados import DespachoState

GARRAFINHAS = [(65, "544"), (120, "534")]


def _linha(item: dict) -> rx.Component:
    return rx.table.row(
        celula(item["data"]),
        celula(item["filial"], font_weight="600"),
        celula(item["departamento"]),
        celula(item["item"]),
        celula(
            item["qtd_txt"], font_weight="600",
            color=rx.cond(item["estornado"], SUAVE, TEXTO),
            text_decoration=rx.cond(item["estornado"], "line-through", "none"),
        ),
        celula_opcional(item["chamado"]),
        celula_opcional(item["recebido_por"]),
        celula_opcional(item["registrado_por"]),
        celula_estorno(item),
    )


def _garrafinhas() -> rx.Component:
    page = DespachoState
    return rx.cond(
        page.unidade == "ml",
        rx.flex(
            *[
                botao(
                    f"{ml} ml (código {codigo})", variante="secundario", type="button",
                    on_click=page.mudar_quantidade(str(ml)),
                )
                for ml, codigo in GARRAFINHAS
            ],
            gap="0.75rem",
            wrap="wrap",
        ),
    )


def _formulario() -> rx.Component:
    page = DespachoState
    return rx.form.root(
        # campos travados enquanto aguarda confirmacao: o que se ve e o que sera gravado
        rx.el.fieldset(
            rx.vstack(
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
                rx.cond(
                    page.saldo_txt != "",
                    medidor(page.saldo_txt, page.minimo_txt, page.nivel_pct, page.minimo_pct, page.saldo_baixo),
                ),
                campo(f"Quantidade ({page.unidade})", entrada_texto(
                    name="quantidade", type="number", min=0, step="1", placeholder="0", required=True,
                    value=page.quantidade, on_change=page.mudar_quantidade,
                )),
                _garrafinhas(),
                mais_detalhes(
                    campo("Data", entrada_texto(
                        name="data", type="date", value=page.data_campo, on_change=page.mudar_data,
                    )),
                    campo("Número do chamado", entrada_texto(name="chamado")),
                    campo("Recebido por", entrada_texto(name="recebedor")),
                    campo("Observação", rx.text_area(
                        name="observacao", width="100%", rows="2", background=PAPEL, color=TEXTO,
                    )),
                ),
                spacing="4",
                width="100%",
                align="stretch",
            ),
            disabled=page.confirmacao_pendente,
            border="none",
            padding="0",
            margin="0",
            min_width="0",
            width="100%",
        ),
        rx.box(
            rx.cond(
                page.previsao != "",
                rx.text(
                    page.previsao, font_size=NORMAL, font_weight="600",
                    color=rx.cond(page.previsao.contains("negativo"), AVISO, TEXTO),
                    padding_top="1rem",
                ),
            ),
            aria_live="polite",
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
        toast("despachos", page.estornar),
        dialogo_estorno("Estornar envio?", page.estornar),
        conteudo_pagina(
            page_header("Enviar para filial", "A data de hoje já vem preenchida"),
            bloco(_formulario(), max_width="38rem"),
            bloco(
                tabela(
                    ["Data", "Filial", "Departamento", "Item", "Quantidade", "Chamado", "Recebido por", "Registrado por", "Correção"],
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
