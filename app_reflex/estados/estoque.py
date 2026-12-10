#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina Estoque (busca e filtro "So em falta")."""

import logging

import reflex as rx

import db
from app_reflex.estados._helpers import nivel
from app_reflex.estados.estado_base import EstadoBase, exige_login
from app_reflex.util_unidade import numero_br, unidade_do_tipo

logger = logging.getLogger(__name__)


def preparar_estoque():
    """Saldo de cada item pronto para a tela; os que precisam repor vem primeiro."""
    estoque = db.estoque_atual()
    for r in estoque:
        unid = unidade_do_tipo(r["tipo"])
        r["baixo"] = bool(r["minimo"] > 0 and r["saldo"] <= r["minimo"])
        r["qtd_txt"] = f"{numero_br(r['saldo'])} {unid}"
        r["min_txt"] = f"{numero_br(r['minimo'])} {unid}"
        r["mov_txt"] = f"Entrou {numero_br(r['entradas'])} {unid}, saiu {numero_br(r['saidas'])} {unid}"
        r["pct"], r["min_pct"] = nivel(r["saldo"], r["minimo"])
    return sorted(estoque, key=lambda r: (not r["baixo"], r["nome"].casefold()))


class EstoqueState(EstadoBase):
    """Estado da pagina de estoque atual."""

    estoque: list[dict] = []
    total_unidades: int = 0
    total_litros: str = "0"
    busca: str = ""
    so_falta: bool = False

    @rx.var
    def visiveis(self) -> list[dict]:
        alvo = self.busca.strip().casefold()
        return [
            r for r in self.estoque
            if alvo in r["nome"].casefold() and (r["baixo"] or not self.so_falta)
        ]

    @rx.var
    def total_falta(self) -> int:
        return sum(1 for r in self.estoque if r["baixo"])

    @rx.event
    @exige_login
    def buscar(self, texto: str):
        self.busca = texto

    @rx.event
    @exige_login
    def mostrar_so_falta(self, sim: bool):
        self.so_falta = sim

    @rx.event
    @exige_login
    def carregar(self):
        try:
            self.estoque = preparar_estoque()
            litros = sum(r["saldo"] for r in self.estoque if unidade_do_tipo(r["tipo"]) == "L")
            self.total_litros = numero_br(litros)
            self.total_unidades = int(
                sum(r["saldo"] for r in self.estoque if unidade_do_tipo(r["tipo"]) != "L")
            )
        except Exception:
            logger.exception("Erro ao carregar estoque atual")
            self.notificar("Erro ao carregar o estoque.", "error")
