#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina Inicio (niveis do estoque e ultimos movimentos)."""

import datetime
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

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def hoje_por_extenso(agora=None):
    agora = agora or datetime.datetime.now()
    return f"{DIAS[agora.weekday()]}, {agora.day} de {MESES[agora.month - 1]}"


def saudacao(agora=None):
    hora = (agora or datetime.datetime.now()).hour
    return "Bom dia" if 5 <= hora < 12 else "Boa tarde" if 12 <= hora < 18 else "Boa noite"


class DashboardState(EstadoBase):
    """Estado da tela inicial."""

    niveis: list[dict] = []
    total_repor: int = 0
    total_itens: int = 0
    hoje_txt: str = ""
    saudacao_txt: str = ""
    ult_despachos: list[dict] = []
    ult_entradas: list[dict] = []

    @rx.event
    @exige_login
    def carregar(self):
        try:
            self.hoje_txt = hoje_por_extenso()
            self.saudacao_txt = saudacao()
            self.niveis = preparar_estoque()
            self.total_itens = len(self.niveis)
            self.total_repor = sum(1 for r in self.niveis if r["baixo"])
            dados = db.dashboard_stats()
            mapa = tipo_por_nome(_rows_to_dicts(db.listar_itens()))
            self.ult_despachos = _rows_to_dicts(dados["ult_despachos"])
            for d in self.ult_despachos:
                d["qtd_txt"] = formatar_despacho(d["quantidade"], mapa.get(str(d["item"]).lower(), "Toner"))
                d["data"] = db.to_display(d["data"])[:5]
            self.ult_entradas = _rows_to_dicts(dados["ult_entradas"])
            for e in self.ult_entradas:
                unid = unidade_do_tipo(mapa.get(str(e["nome"]).lower(), "Toner"))
                e["qtd_txt"] = f"{numero_br(e['quantidade'])} {unid}"
                e["data"] = db.to_display(e["data"])[:5]
        except Exception:
            logger.exception("Erro ao carregar dados do inicio")
            self.notificar("Erro ao carregar a tela inicial.", "error")
