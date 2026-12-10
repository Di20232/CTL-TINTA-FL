"""Login, sessoes e a protecao dos eventos (sem iniciar o app)."""

import importlib.util
import os
import types
import unittest
from contextlib import closing
from unittest.mock import patch

import contas
import db
from tests.test_regressoes import BancoTemporario


class TestContas(BancoTemporario):
    def admin(self):
        return contas.criar_usuario("Ana", "Ana.Admin", "senha-forte-1", admin=True)

    def test_senha_guardada_so_como_hash(self):
        self.admin()
        guardado = self.consultar("SELECT senha_hash FROM usuarios")[0][0]
        self.assertNotIn("senha-forte-1", guardado)
        self.assertTrue(contas.conferir_senha("senha-forte-1", guardado))
        self.assertFalse(contas.conferir_senha("senha-forte-2", guardado))

    def test_login_sem_diferenciar_maiusculas_e_sem_repetir(self):
        self.admin()
        usuario, _ = contas.autenticar("  ana.admin ", "senha-forte-1")
        self.assertEqual(usuario["nome"], "Ana")
        with self.assertRaisesRegex(ValueError, "Já existe"):
            contas.criar_usuario("Outra", "ANA.ADMIN", "senha-forte-1")
        with self.assertRaisesRegex(ValueError, "8 caracteres"):
            contas.criar_usuario("Bia", "bia", "curta")
        with self.assertRaisesRegex(ValueError, "espaços"):
            contas.criar_usuario("Bia", "bia silva", "senha-forte-1")

    def test_senha_errada_bloqueia_depois_de_cinco(self):
        self.admin()
        for _ in range(contas.ERROS_ANTES_DE_BLOQUEAR):
            usuario, erro = contas.autenticar("ana.admin", "errada!!")
            self.assertIsNone(usuario)
        usuario, erro = contas.autenticar("ana.admin", "senha-forte-1")
        self.assertIsNone(usuario)
        self.assertIn("Espere", erro)

    def test_login_inexistente_nao_revela_que_nao_existe(self):
        self.admin()
        _, erro_inexistente = contas.autenticar("ninguem", "qualquer-coisa")
        _, erro_senha = contas.autenticar("ana.admin", "qualquer-coisa")
        self.assertEqual(erro_inexistente, erro_senha)

    def test_sessao_vale_ate_desativar_redefinir_ou_expirar(self):
        uid = contas.criar_usuario("Caio", "caio", "senha-forte-1")
        self.admin()
        token = contas.criar_sessao(uid)
        self.assertEqual(contas.usuario_da_sessao(token)["login"], "caio")
        self.assertIsNone(contas.usuario_da_sessao("token-inventado"))

        contas.redefinir_senha(uid, "senha-nova-22")
        self.assertIsNone(contas.usuario_da_sessao(token))

        token = contas.criar_sessao(uid)
        contas.definir_usuario_ativo(uid, False)
        self.assertIsNone(contas.usuario_da_sessao(token))
        self.assertIsNone(contas.autenticar("caio", "senha-nova-22")[0])
        contas.definir_usuario_ativo(uid, True)

        token = contas.criar_sessao(uid)
        with closing(db.get_conn()) as conn, conn:
            conn.execute("UPDATE sessoes SET expira_em = ?", ("2000-01-01T00:00:00Z",))
        self.assertIsNone(contas.usuario_da_sessao(token))

    def test_trocar_propria_senha_confere_a_atual(self):
        uid = contas.criar_usuario("Caio", "caio", "senha-forte-1")
        outra_sessao = contas.criar_sessao(uid)
        with self.assertRaisesRegex(ValueError, "não confere"):
            contas.trocar_propria_senha(uid, "errada!!", "senha-nova-22")
        nova = contas.trocar_propria_senha(uid, "senha-forte-1", "senha-nova-22")
        self.assertIsNotNone(contas.usuario_da_sessao(nova))
        self.assertIsNone(contas.usuario_da_sessao(outra_sessao))

    def test_ultimo_administrador_nao_pode_ser_desativado(self):
        uid = self.admin()
        with self.assertRaisesRegex(ValueError, "último administrador"):
            contas.definir_usuario_ativo(uid, False)

    def test_admin_inicial_vem_das_variaveis_ou_o_app_nao_sobe(self):
        with patch.dict(os.environ, {"ADMIN_LOGIN": "", "ADMIN_SENHA": ""}):
            with self.assertRaises(RuntimeError):
                contas.garantir_admin_inicial()
        with patch.dict(os.environ, {"ADMIN_LOGIN": "dono", "ADMIN_SENHA": "senha-forte-1"}):
            contas.garantir_admin_inicial()
            contas.garantir_admin_inicial()  # segunda subida nao duplica
        self.assertEqual(contas.contar_usuarios(), 1)
        self.assertTrue(contas.autenticar("dono", "senha-forte-1")[0]["admin"])


class TestRedefinirAdmin(BancoTemporario):
    def test_redefinir_recupera_o_acesso_de_um_login_existente(self):
        uid = contas.criar_usuario("Diego", "diego", "senha-antiga-1")
        contas.definir_usuario_ativo(uid, True)
        sessao = contas.criar_sessao(uid)
        ambiente = {"ADMIN_LOGIN": " Diego ", "ADMIN_SENHA": "senha-nova-22", "ADMIN_REDEFINIR": "sim"}
        with patch.dict(os.environ, ambiente):
            contas.garantir_admin_inicial()
        usuario, _ = contas.autenticar("diego", "senha-nova-22")
        self.assertTrue(usuario and usuario["admin"])
        self.assertIsNone(contas.autenticar("diego", "senha-antiga-1")[0])
        self.assertIsNone(contas.usuario_da_sessao(sessao))
        self.assertEqual(contas.contar_usuarios(), 1)

    def test_redefinir_cria_o_login_se_nao_existe(self):
        contas.criar_usuario("Outro", "outro", "senha-forte-1", admin=True)
        with patch.dict(os.environ, {"ADMIN_LOGIN": "diego", "ADMIN_SENHA": "senha-nova-22", "ADMIN_REDEFINIR": "sim"}):
            contas.garantir_admin_inicial()
        self.assertTrue(contas.autenticar("diego", "senha-nova-22")[0]["admin"])

    def test_sem_redefinir_nada_muda_quando_ja_ha_usuarios(self):
        contas.criar_usuario("Diego", "diego", "senha-antiga-1", admin=True)
        with patch.dict(os.environ, {"ADMIN_LOGIN": "diego", "ADMIN_SENHA": "senha-nova-22", "ADMIN_REDEFINIR": ""}):
            contas.garantir_admin_inicial()
        self.assertIsNotNone(contas.autenticar("diego", "senha-antiga-1")[0])


@unittest.skipUnless(importlib.util.find_spec("reflex"), "Reflex nao instalado")
class TestProtecaoDosEventos(BancoTemporario):
    # eventos que nao leem nem gravam dados: fecham janelas, limpam formulario ou sao o proprio login
    LIVRES = {
        "setvar", "notificar", "limpar_msg", "exigir_login", "exigir_admin", "sair",
        "cancelar_estorno", "cancelar", "limpar", "fechar_edicao", "cancelar_exclusao",
        "fechar_redefinir", "carregar_entrada", "entrar", "criar_primeiro_admin",
    }

    def test_todo_evento_com_dados_exige_login(self):
        import app_reflex.estados as estados
        faltando = []
        for nome in estados.__all__:
            classe = getattr(estados, nome)
            for evento, handler in classe.event_handlers.items():
                if evento not in self.LIVRES and not getattr(handler.fn, "_exige_login", False):
                    faltando.append(f"{nome}.{evento}")
        self.assertEqual(faltando, [])

    def estado(self, token, **campos):
        from app_reflex.estados.estado_base import EstadoBase
        estado = types.SimpleNamespace(
            token=token, _usuario_id=0, _usuario_admin=False, _conferido_em=0,
            usuario_nome="", usuario_admin=False, msg="", tipo_msg="", **campos,
        )
        estado._entrar_como = types.MethodType(EstadoBase._entrar_como, estado)
        estado.notificar = lambda texto, tipo="success": setattr(estado, "msg", texto)
        return estado

    def test_sem_sessao_o_evento_nao_roda(self):
        from app_reflex.estados.estado_base import exige_login
        chamadas = []

        @exige_login
        def gravar(self):
            chamadas.append(1)

        self.assertIsNotNone(gravar(self.estado("")))  # redireciona para /entrar
        self.assertEqual(chamadas, [])
        uid = contas.criar_usuario("Caio", "caio", "senha-forte-1")
        gravar(self.estado(contas.criar_sessao(uid)))
        self.assertEqual(chamadas, [1])

    def test_no_render_nao_oferece_criar_administrador(self):
        from app_reflex.estados.usuarios import EntrarState
        pode = EntrarState._pode_criar_primeiro_admin
        with patch.dict(os.environ, {"RENDER": ""}):
            self.assertTrue(pode())  # computador local, sem usuarios
        with patch.dict(os.environ, {"RENDER": "true"}):
            self.assertFalse(pode())

    def test_servidor_nao_sobe_no_render_sem_banco(self):
        with patch.dict(os.environ, {"RENDER": "true"}), patch.object(db, "DATABASE_URL", ""):
            with self.assertRaisesRegex(RuntimeError, "caracteres=0"):
                db.conferir_banco_no_servidor()
        with patch.dict(os.environ, {"RENDER": ""}), patch.object(db, "DATABASE_URL", ""):
            db.conferir_banco_no_servidor()  # computador local: sem trava

    def test_evento_de_administrador_recusa_usuario_comum(self):
        from app_reflex.estados.estado_base import exige_login
        chamadas = []

        @exige_login(so_admin=True)
        def criar_conta(self):
            chamadas.append(1)

        uid = contas.criar_usuario("Caio", "caio", "senha-forte-1")
        estado = self.estado(contas.criar_sessao(uid))
        self.assertIsNotNone(criar_conta(estado))  # volta para o Inicio
        self.assertEqual(chamadas, [])
