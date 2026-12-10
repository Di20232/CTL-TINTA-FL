#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina Inicio (o que repor e ultimos movimentos)."""

import logging

import reflex as rx

import db
from app_reflex.estados._helpers import _rows_to_dicts
from app_reflex.estados.estado_base import EstadoBase, exige_login
from app_reflex.estados.estoque import preparar_estoque
from app_reflex.util_unidade import (
    formatar_despacho, numero_br, tipo_por_nome, unidade_do_tipo,
)

logger = logging.getLogger(__name__)


class DashboardState(EstadoBase):
    """Estado da tela inicial."""

    repor: list[dict] = []
    total_itens: int = 0
    ult_despachos: list[dict] = []
    ult_entradas: list[dict] = []

    @rx.event
    @exige_login
    def carregar(self):
        try:
            estoque = preparar_estoque()
            self.total_itens = len(estoque)
            self.repor = [r for r in estoque if r["baixo"]]
            dados = db.dashboard_stats()
            mapa = tipo_por_nome(_rows_to_dicts(db.listar_itens()))
            self.ult_despachos = _rows_to_dicts(dados["ult_despachos"])
            for d in self.ult_despachos:
                d["qtd_txt"] = formatar_despacho(d["quantidade"], mapa.get(str(d["item"]).lower(), "Toner"))
                d["data"] = db.to_display(d["data"])
            self.ult_entradas = _rows_to_dicts(dados["ult_entradas"])
            for e in self.ult_entradas:
                unid = unidade_do_tipo(mapa.get(str(e["nome"]).lower(), "Toner"))
                e["qtd_txt"] = f"{numero_br(e['quantidade'])} {unid}"
                e["data"] = db.to_display(e["data"])
        except Exception:
            logger.exception("Erro ao carregar dados do inicio")
            self.notificar("Erro ao carregar a tela inicial.", "error")
