"""Testes unitarios dos handlers reais, sem iniciar o app Reflex.

Requer Reflex instalado. Usa as funcoes originais dos EventHandlers com um
objeto simples representando os campos de estado. Nao simula o transporte de
 eventos, a hidratacao do navegador ou a renderizacao: esses exigem testes E2E.
O banco e temporario, conforme BancoTemporario. Nenhum fuzzer e importado.
"""

import importlib.util
import types
import unittest
from contextlib import closing
from unittest.mock import patch

import db
from tests.test_regressoes import BancoTemporario


def funcao_original(classe, nome):
    metodo = getattr(classe, nome)
    # Reflex transforma metodos publicos em EventHandler e guarda a funcao em fn;
    # exige_login envolve a funcao: o login e testado a parte.
    fn = getattr(metodo, "fn", metodo)
    return getattr(fn, "__wrapped__", fn)


def estado_simples(classe, metodos=(), **campos):
    estado = types.SimpleNamespace(msg="", tipo_msg="", usuario_nome="Pessoa teste", **campos)

    def notificar(texto, tipo="success"):
        estado.msg = texto
        estado.tipo_msg = tipo

    estado.notificar = notificar
    for nome in metodos:
        setattr(estado, nome, types.MethodType(funcao_original(classe, nome), estado))
    return estado


@unittest.skipUnless(importlib.util.find_spec("reflex"), "Reflex nao instalado: handlers nao testados")
class TestEstados(BancoTemporario):
    def setUp(self):
        super().setUp()
        # So importa modulos de estados depois de redirecionar o banco.
        # Nao importa app_reflex.app_reflex (que inicializa banco ao importar).
        from app_reflex.estados.cadastros import CadastrosState
        from app_reflex.estados.despacho import DespachoState
        from app_reflex.estados.entrada import EntradaState
        from app_reflex.estados.relatorios import RelatoriosState

        self.cadastros_cls = CadastrosState
        self.despacho_cls = DespachoState
        self.entrada_cls = EntradaState
        self.relatorios_cls = RelatoriosState
        self.itens = [dict(r) for r in db.listar_itens()]

    def estado_entrada(self):
        return estado_simples(
            self.entrada_cls, itens=self.itens, entradas=[], data="", item_id="1",
            quantidade="1", fornecedor="Teste", valor_unitario="", observacao="",
            form_versao=0,
        )

    def estado_despacho(self):
        return estado_simples(
            self.despacho_cls, ("_item_por_id", "_pos_salvar", "_medir"),
            itens=self.itens, filiais=[{"id": 1, "nome": "Filial teste"}],
            deptos=[{"id": 1, "nome": "TI teste"}], despachos=[],
            saldo_item=0, saldo_txt="", unidade="un", confirmacao_pendente=False,
            dados_pendentes={}, data="16/09/2026", filial_id="1",
            departamento_id="1", item_id="1", quantidade="2", chamado="",
            recebedor="", observacao="", form_versao=0,
        )

    def estado_relatorio(self):
        return estado_simples(
            self.relatorios_cls, ("_aplicar", "_filtro", "_consultar"), itens=self.itens, rows=[],
            total_qtd=0, total_ml="0", total_unidades=0, agregados=[],
            filtro_de="", filtro_ate="", filtro_filial="",
            filtro_departamento="", filtro_item="", csv_pronto="",
        )

    def formulario_despacho(self):
        return {"data": "16/09/2026", "filial_id": "1", "departamento_id": "1",
                "item_id": "1", "quantidade": "2", "chamado": "TESTE-1",
                "recebedor": "Teste", "observacao": ""}

    def test_entrada_de_item_excluido_nao_anuncia_sucesso(self):
        estado = self.estado_entrada()
        # Simula cadastro excluido por outra sessao depois de carregar o formulario.
        with closing(db.get_conn()) as conn, conn:
            conn.execute("DELETE FROM itens WHERE id = 1")
        funcao_original(self.entrada_cls, "salvar")(
            estado, {"item_id": "1", "quantidade": "1"}
        )
        self.assertEqual(self.total("entradas"), 0)
        self.assertEqual(estado.tipo_msg, "error")

    def test_entrada_rejeita_valor_unitario_negativo(self):
        estado = self.estado_entrada()
        funcao_original(self.entrada_cls, "salvar")(
            estado, {"item_id": "1", "quantidade": "1", "valor_unitario": "-5"}
        )
        self.assertEqual(self.total("entradas"), 0)
        self.assertEqual(estado.tipo_msg, "error")

    def test_entrada_rejeita_payload_com_tipo_incorreto_sem_excecao(self):
        estado = self.estado_entrada()
        funcao_original(self.entrada_cls, "salvar")(
            estado, {"item_id": ["1"], "quantidade": "1"}
        )
        self.assertEqual(self.total("entradas"), 0)
        self.assertEqual(estado.tipo_msg, "error")

    def test_despacho_insuficiente_pede_confirmacao_sem_gravar(self):
        estado = self.estado_despacho()
        funcao_original(self.despacho_cls, "salvar")(estado, self.formulario_despacho())
        self.assertTrue(estado.confirmacao_pendente)
        self.assertEqual(self.total("despachos"), 0)
        self.assertEqual(estado.tipo_msg, "warning")

    def test_reenvio_de_formulario_nao_substitui_confirmacao_explicita(self):
        estado = self.estado_despacho()
        salvar = funcao_original(self.despacho_cls, "salvar")
        salvar(estado, self.formulario_despacho())
        self.assertTrue(estado.confirmacao_pendente)
        # Novo envio, inclusive com outra quantidade, nao e clique em confirmar.
        alterado = self.formulario_despacho()
        alterado["quantidade"] = "4"
        salvar(estado, alterado)
        self.assertEqual(self.total("despachos"), 0)
        self.assertTrue(estado.confirmacao_pendente)

    def test_confirmacao_dupla_nao_duplica_despacho(self):
        estado = self.estado_despacho()
        funcao_original(self.despacho_cls, "salvar")(estado, self.formulario_despacho())
        confirmar = funcao_original(self.despacho_cls, "confirmar")
        confirmar(estado)
        confirmar(estado)
        self.assertEqual(self.total("despachos"), 1)
        self.assertFalse(estado.confirmacao_pendente)
        self.assertEqual(estado.dados_pendentes, {})

    def test_cancelar_nao_grava_despacho(self):
        estado = self.estado_despacho()
        funcao_original(self.despacho_cls, "salvar")(estado, self.formulario_despacho())
        funcao_original(self.despacho_cls, "cancelar")(estado)
        self.assertEqual(self.total("despachos"), 0)
        self.assertFalse(estado.confirmacao_pendente)
        self.assertEqual(estado.dados_pendentes, {})

    def test_formulario_so_e_recriado_quando_grava(self):
        estado = self.estado_despacho()
        funcao_original(self.despacho_cls, "salvar")(estado, self.formulario_despacho())
        funcao_original(self.despacho_cls, "cancelar")(estado)
        self.assertEqual(estado.form_versao, 0)
        funcao_original(self.despacho_cls, "salvar")(estado, self.formulario_despacho())
        funcao_original(self.despacho_cls, "confirmar")(estado)
        self.assertEqual(estado.form_versao, 1)

    def estado_cadastros(self):
        estado = estado_simples(
            self.cadastros_cls, ("_fechar_confirmacao", "_nome_do_registro", "_mudar_ativo"),
            filiais=[], deptos=[], itens=self.itens, confirm_open=False,
            confirm_tabela="", confirm_id=0, confirm_nome="", confirm_total=0,
            _pending_payload={}, editar_tabela="", editar_id=0, editar_erro="",
        )
        estado._recarregar = lambda: None
        return estado

    def test_excluir_sem_vinculos_pede_confirmacao(self):
        estado = self.estado_cadastros()
        funcao_original(self.cadastros_cls, "excluir")(estado, "itens", 1)
        self.assertTrue(estado.confirm_open)
        self.assertEqual(self.total("itens"), len(self.itens))
        funcao_original(self.cadastros_cls, "confirmar_exclusao")(estado)
        self.assertEqual(self.total("itens"), len(self.itens) - 1)

    def test_item_com_historico_e_desativado_sem_apagar_lancamentos(self):
        self.entrada(5)
        self.despacho(2)
        estado = self.estado_cadastros()
        funcao_original(self.cadastros_cls, "excluir")(estado, "itens", 1)
        self.assertEqual(estado.confirm_total, 2)
        funcao_original(self.cadastros_cls, "confirmar_exclusao")(estado)
        self.assertEqual(self.total("itens"), len(self.itens))
        self.assertEqual((self.total("entradas"), self.total("despachos")), (1, 1))
        self.assertNotIn(1, [i["id"] for i in db.listar_itens(so_ativos=True)])
        self.assertEqual(len(db.relatorio_despachos({})), 1)
        funcao_original(self.cadastros_cls, "reativar")(estado, "itens", 1)
        self.assertIn(1, [i["id"] for i in db.listar_itens(so_ativos=True)])

    def test_editar_item_troca_nome_e_minimo(self):
        estado = self.estado_cadastros()
        estado.editar_tabela, estado.editar_id = "itens", 1
        salvar = funcao_original(self.cadastros_cls, "salvar_edicao")
        salvar(estado, {"nome": "Tinta teste", "estoque_minimo": "3"})
        self.assertIn("Já existe", estado.editar_erro)  # nome de outro item
        salvar(estado, {"nome": "Toner novo", "estoque_minimo": "-1"})
        self.assertIn("negativo", estado.editar_erro)
        salvar(estado, {"nome": "Toner novo", "estoque_minimo": "3"})
        item = next(i for i in db.listar_itens() if i["id"] == 1)
        self.assertEqual((item["nome"], item["estoque_minimo"]), ("Toner novo", 3))
        self.assertEqual(estado.editar_id, 0)

    def test_envio_aceita_nomes_e_data_do_seletor(self):
        estado = self.estado_despacho()
        filial, item = estado.filiais[0]["nome"], "Toner teste"
        self.entrada(5)
        funcao_original(self.despacho_cls, "salvar")(estado, {
            "data": "2026-09-16", "filial": filial.upper(), "departamento_id": "1",
            "item": item, "quantidade": "2",
        })
        self.assertEqual(self.total("despachos"), 1)
        self.assertEqual(estado.desfazer_tabela, "despachos")
        funcao_original(self.despacho_cls, "estornar")(
            self.estado_com_estorno(estado), estado.desfazer_id
        )
        self.assertEqual(db.saldo_atual(1), 5)
        self.assertEqual(self.total("despachos"), 1)  # continua no historico

    def estado_com_estorno(self, estado):
        estado.estorno_id = 0
        return estado

    def test_envio_com_filial_fora_da_lista_nao_grava(self):
        estado = self.estado_despacho()
        funcao_original(self.despacho_cls, "salvar")(estado, {
            "data": "16/09/2026", "filial": "1", "departamento_id": "1",
            "item": estado.itens[0]["nome"], "quantidade": "1",
        })
        self.assertEqual(estado.tipo_msg, "error")
        self.assertEqual(self.total("despachos"), 0)

    def test_mes_passado_vai_do_dia_1_ao_ultimo_dia(self):
        import datetime
        estado = self.estado_relatorio()
        funcao_original(self.relatorios_cls, "periodo")(estado, "passado")
        de = datetime.datetime.strptime(estado.filtro_de, "%d/%m/%Y").date()
        ate = datetime.datetime.strptime(estado.filtro_ate, "%d/%m/%Y").date()
        self.assertEqual(de.day, 1)
        self.assertEqual((ate + datetime.timedelta(days=1)), datetime.date.today().replace(day=1))
        self.assertEqual(de.month, ate.month)

    def test_relatorio_nao_soma_mililitros_com_unidades(self):
        self.entrada(5)
        self.entrada(1, item_id=2)
        self.despacho(3)
        self.despacho(0.5, item_id=2)
        estado = self.estado_relatorio()
        estado._aplicar({})
        self.assertEqual(estado.total_ml, "500")
        self.assertEqual(estado.total_unidades, 3)
        texto = " | ".join(a["total_txt"] for a in estado.agregados)
        self.assertIn("500 ml", texto)
        self.assertIn("3 un", texto)

    def test_agregados_ordenam_por_unidade_sem_somar_ml_com_un(self):
        # Filial B: 2 un + 900 ml. Filial A: 1 un + 100 ml. Somar daria B > A pelo
        # ml; por (un, ml) B tambem lidera, mas o criterio nunca mistura unidades.
        with closing(db.get_conn()) as conn, conn:
            conn.execute("INSERT INTO filiais (id, nome) VALUES (2, 'Filial B')")
        self.entrada(10)
        self.entrada(5, item_id=2)
        self.despacho(1, filial_id=1)          # A: 1 un
        self.despacho(0.1, item_id=2, filial_id=1)  # A: 100 ml
        self.despacho(2, filial_id=2)          # B: 2 un
        self.despacho(0.9, item_id=2, filial_id=2)  # B: 900 ml
        estado = self.estado_relatorio()
        estado._aplicar({})
        self.assertEqual([a["filial"] for a in estado.agregados], ["Filial B", "Filial teste"])
        self.assertEqual(estado.agregados[0]["total_txt"], "2 un + 900 ml")
        self.assertNotIn("total", estado.agregados[0])

    def test_filtrar_com_erro_limpa_resultado_anterior(self):
        self.entrada(10)
        self.despacho(3)
        estado = self.estado_relatorio()
        estado._aplicar({})
        self.assertTrue(estado.rows and estado.agregados)
        with patch("db.relatorio_despachos", side_effect=OSError("falha simulada")):
            funcao_original(self.relatorios_cls, "filtrar")(estado, {})
        self.assertEqual(estado.tipo_msg, "error")
        self.assertEqual(estado.rows, [])
        self.assertEqual(estado.agregados, [])
        self.assertEqual((estado.total_qtd, estado.total_ml, estado.total_unidades), (0, "0", 0))

    def test_exportacao_nao_ignora_data_invalida(self):
        estado = self.estado_relatorio()
        estado.filtro_de = "31/02/2026"
        with patch("app_reflex.util_csv.gerar_csv_relatorio", return_value="CSV teste") as gerar:
            funcao_original(self.relatorios_cls, "exportar_csv")(estado)
            gerar.assert_not_called()
        self.assertEqual(estado.tipo_msg, "error")

    def test_filtrar_informa_erro_de_banco_sem_excecao(self):
        estado = self.estado_relatorio()
        with patch("db.relatorio_despachos", side_effect=OSError("falha simulada")):
            funcao_original(self.relatorios_cls, "filtrar")(estado, {})
        self.assertEqual(estado.tipo_msg, "error")

    def test_cadastro_rejeita_minimo_negativo(self):
        estado = estado_simples(self.cadastros_cls)
        estado._recarregar = lambda: None
        funcao_original(self.cadastros_cls, "adicionar_item")(
            estado, {"nome": "Item negativo", "tipo": "Toner", "estoque_minimo": "-1"}
        )
        self.assertEqual(self.total("itens"), 2)
        self.assertEqual(estado.tipo_msg, "error")


if __name__ == "__main__":
    unittest.main()
