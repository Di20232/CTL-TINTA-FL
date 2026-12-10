#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina de Relatorios (filtros + export CSV)."""

import datetime
import logging

import reflex as rx
import db
from app_reflex.estados._helpers import _rows_to_dicts
from app_reflex.estados.estado_base import EstadoBase, exige_login
from app_reflex.util_unidade import (
    numero_br, tipo_por_nome,
    unidade_despacho_do_tipo, formatar_despacho,
    quantidade_despacho_display,
)

logger = logging.getLogger(__name__)

class RelatoriosState(EstadoBase):
    """Estado da pagina de relatorios."""

    filiais: list[dict] = []
    deptos: list[dict] = []
    itens: list[dict] = []
    rows: list[dict] = []
    total_qtd: int = 0
    total_ml: str = "0"       # soma das tintas DESPACHADAS em ml (exibicao)
    total_unidades: int = 0
    agregados: list[dict] = []  # cada: {filial, departamento, total_txt}

    # Filtros (datas em BR p/ exibicao no input)
    filtro_de: str = ""
    filtro_ate: str = ""
    filtro_filial: str = "(Todas)"
    filtro_departamento: str = "(Todos)"
    filtro_item: str = "(Todos)"
    csv_pronto: str = ""

    @staticmethod
    def _mascara_data(valor: str) -> str:
        """Aplica mascara dd/mm/aaaa: insere barras automaticamente."""
        digitos = "".join(c for c in valor if c.isdigit())
        digitos = digitos[:8]
        if len(digitos) > 4:
            return f"{digitos[:2]}/{digitos[2:4]}/{digitos[4:]}"
        if len(digitos) > 2:
            return f"{digitos[:2]}/{digitos[2:]}"
        return digitos

    @rx.event
    @exige_login
    def set_filtro_de(self, valor: str):
        self.filtro_de = self._mascara_data(valor)

    @rx.event
    @exige_login
    def set_filtro_ate(self, valor: str):
        self.filtro_ate = self._mascara_data(valor)

    @rx.event
    @exige_login
    def set_filtro_filial(self, valor: str):
        self.filtro_filial = valor

    @rx.event
    @exige_login
    def set_filtro_departamento(self, valor: str):
        self.filtro_departamento = valor

    @rx.event
    @exige_login
    def set_filtro_item(self, valor: str):
        self.filtro_item = valor

    @rx.event
    @exige_login
    def periodo(self, qual: str):
        """Atalhos: este mes ou mes passado, mantendo os outros filtros."""
        hoje = datetime.date.today()
        inicio, fim = hoje.replace(day=1), hoje
        if qual == "passado":
            fim = inicio - datetime.timedelta(days=1)
            inicio = fim.replace(day=1)
        self.filtro_de = inicio.strftime("%d/%m/%Y")
        self.filtro_ate = fim.strftime("%d/%m/%Y")
        self._consultar()

    def _filtro(self):
        """Filtro do banco a partir da tela. Devolve (filtro, erro)."""
        filtro = {}
        for chave, valor, nome in (("de", self.filtro_de, "De"), ("ate", self.filtro_ate, "Até")):
            if valor:
                iso = db.to_iso(valor)
                if not iso:
                    return None, f"Data '{nome}' inválida."
                filtro[chave] = iso
        for chave, valor in (
            ("filial", self.filtro_filial), ("departamento", self.filtro_departamento), ("item", self.filtro_item),
        ):
            if valor and valor not in ("(Todas)", "(Todos)"):
                filtro[chave] = valor
        return filtro, None

    def _consultar(self):
        filtro, erro = self._filtro()
        if erro:
            self.notificar(erro, "error")
            return
        try:
            self._aplicar(filtro)
        except Exception:
            logger.exception("Erro ao filtrar relatorio")
            # Nao deixa na tela o resultado de uma consulta anterior como se
            # fosse o do filtro atual.
            self.rows = []
            self.agregados = []
            self.total_qtd = 0
            self.total_ml = "0"
            self.total_unidades = 0
            self.notificar("Erro ao consultar o relatório. Tente novamente.", "error")

    @rx.event
    @exige_login
    def carregar(self):
        try:
            self.filiais = _rows_to_dicts(db.listar("filiais"))
            self.deptos = _rows_to_dicts(db.listar("departamentos"))
            self.itens = _rows_to_dicts(db.listar_itens())
            self._aplicar({})
        except Exception:
            logger.exception("Erro ao carregar filtros em relatorios")
            self.notificar("Erro ao carregar filtros do relatório.", "error")

    @rx.event
    @exige_login
    def filtrar(self, form_data: dict):
        de_br = (form_data.get("de") or "").strip()
        ate_br = (form_data.get("ate") or "").strip()
        filial = (form_data.get("filial") or "").strip()
        depto = (form_data.get("departamento") or "").strip()
        item = (form_data.get("item") or "").strip()

        # Guarda valores p/ reexibir no form
        self.filtro_de = de_br
        self.filtro_ate = ate_br
        self.filtro_filial = filial or "(Todas)"
        self.filtro_departamento = depto or "(Todos)"
        self.filtro_item = item or "(Todos)"
        self._consultar()

    def _aplicar(self, filtro: dict):
        """Consulta e agrega os resultados do relatorio."""
        rows = db.relatorio_despachos(filtro)
        self.rows = _rows_to_dicts(rows)
        mapa = tipo_por_nome(self.itens)
        for r in self.rows:
            r["tipo"] = mapa.get(str(r["item"]).lower(), "Toner")
            r["data"] = db.to_display(r["data"])
            # Historico de despacho em ml para Tinta / un para demais
            r["qtd_txt"] = formatar_despacho(r["quantidade"], r["tipo"])
            r["unidade"] = unidade_despacho_do_tipo(r["tipo"])
            # Valor exibivel p/ somar (ml/un), na unidade de exibicao
            r["qtd_display"] = quantidade_despacho_display(r["quantidade"], r["tipo"])
        self.total_qtd = sum(r["quantidade"] for r in self.rows)
        ml = sum(
            r["qtd_display"]
            for r in self.rows if unidade_despacho_do_tipo(r["tipo"]) == "ml"
        )
        self.total_ml = numero_br(ml)
        self.total_unidades = int(
            sum(
                r["qtd_display"]
                for r in self.rows if unidade_despacho_do_tipo(r["tipo"]) == "un"
            )
        )

        # Agrega por (filial, departamento), somando na unidade de exibicao
        # Nunca soma ml com un: cada (filial, depto) guarda um total por unidade.
        by = {}
        for r in self.rows:
            chave = (r["filial"], r["departamento"])
            u = "ml" if unidade_despacho_do_tipo(r["tipo"]) == "ml" else "un"
            totais = by.setdefault(chave, {"ml": 0, "un": 0})
            totais[u] += r["qtd_display"]
        # Ordena por (un, ml) decrescente, sem somar unidades diferentes.
        agreg = []
        for (filial, depto), totais in by.items():
            partes = [
                f"{numero_br(totais[u])} {u}" for u in ("un", "ml") if totais[u]
            ]
            ordem = (-totais["un"], -totais["ml"], str(filial), str(depto))
            agreg.append((ordem, {
                "filial": filial,
                "departamento": depto,
                "total_txt": " + ".join(partes),
            }))
        self.agregados = [linha for _, linha in sorted(agreg, key=lambda x: x[0])]

    @rx.event
    @exige_login
    def exportar_csv(self):
        """Gera o CSV filtrado e retorna evento de download."""
        try:
            from app_reflex.util_csv import gerar_csv_relatorio
            filtro, erro = self._filtro()
            if erro:
                self.notificar(f"{erro} Corrija antes de exportar.", "error")
                return

            try:
                conteudo = gerar_csv_relatorio(filtro)
            except Exception:
                logger.exception("Erro ao gerar CSV de relatorio")
                self.notificar("Erro ao exportar o relatório para CSV.", "error")
                return
            self.csv_pronto = conteudo
            return rx.download(
                data=conteudo,
                filename="relatorio_despachos.csv",
                mime_type="text/csv",
            )
        except Exception:
            logger.exception("Falha inesperada ao exportar relatorio")
            self.notificar("Erro inesperado ao exportar CSV.", "error")