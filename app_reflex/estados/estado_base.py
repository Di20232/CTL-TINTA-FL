#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado base: avisos, desfazer e confirmacao de estorno."""

import reflex as rx


class EstadoBase(rx.State):
    """Base comum a todas as paginas."""

    msg: str = ""
    tipo_msg: str = ""  # success | error | warning | info

    # lancamento recem-gravado que o aviso pode desfazer
    desfazer_tabela: str = ""
    desfazer_id: int = 0

    # lancamento aguardando confirmacao de estorno
    estorno_id: int = 0
    estorno_texto: str = ""

    def notificar(self, texto: str, tipo: str = "success"):
        """Define a mensagem do toast."""
        self.msg = texto
        self.tipo_msg = tipo
        self.desfazer_id = 0

    def limpar_msg(self):
        self.msg = ""
        self.tipo_msg = ""
        self.desfazer_id = 0

    @rx.event
    def pedir_estorno(self, registro_id: int, texto: str):
        self.estorno_id = registro_id
        self.estorno_texto = texto

    @rx.event
    def cancelar_estorno(self, aberto=None):
        self.estorno_id = 0
