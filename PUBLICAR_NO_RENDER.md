# Publicar no Render

O sistema no ar usa **PostgreSQL no Neon** e **um serviço grátis no Render**. No computador, o `iniciar.bat` continua com o SQLite local; os dados dos dois lugares são separados.

## 1. Banco no Neon

1. Crie uma conta em neon.tech e um projeto (região mais próxima: São Paulo, se houver).
2. Copie a **string de conexão direta** (sem "pooler"). Ela começa com `postgresql://` e termina com `?sslmode=require`.
3. Guarde-a só no Render. Não coloque em arquivo, commit ou mensagem.

## 2. Serviço no Render

1. Em render.com, **New > Blueprint** e escolha o repositório `Di20232/CTL-TINTA-FL`, branch `master`.
2. O Render lê o `render.yaml` e cria o serviço `ctl-tinta`. Ele pede estas variáveis:

| Variável | Valor |
|---|---|
| `DATABASE_URL` | a string do Neon |
| `ADMIN_LOGIN` | o login do primeiro administrador, ex.: `diego` |
| `ADMIN_NOME` | o nome que aparece no menu, ex.: `Diego` |
| `ADMIN_SENHA` | uma senha com 8 ou mais caracteres |

3. Espere o deploy terminar ("Live"). O endereço aparece no topo do serviço, ex.: `https://ctl-tinta.onrender.com` (o Render acrescenta letras se o nome já existir).

`TZ` (horário de Brasília) e `PYTHON_VERSION` já vêm do `render.yaml`. O endereço público é lido sozinho.

## 3. Primeiro acesso

1. Abra o site e entre com `ADMIN_LOGIN` e `ADMIN_SENHA`.
2. Em **Minha senha**, troque a senha. Depois disso, apague `ADMIN_SENHA` no Render: ela só é usada quando não há nenhum usuário.
3. Em **Usuários**, crie a conta de cada pessoa.

## Recuperar o acesso de administrador

Se ninguém consegue entrar como administrador:

1. Em **Environment > Edit**, deixe `ADMIN_LOGIN` com o login desejado e digite uma senha nova em `ADMIN_SENHA`.
2. Acrescente a variável `ADMIN_REDEFINIR` com o valor `sim` e clique em **Save, rebuild, and deploy**.
3. Na partida, o login é criado (ou tem a senha trocada), vira administrador ativo e as sessões abertas caem.
4. Depois de entrar, **apague `ADMIN_REDEFINIR`**: com ela ligada, a senha volta à da variável a cada reinício.

## 4. Levar os dados do computador (opcional, uma vez)

Antes de alguém usar o sistema no ar, no computador onde está o `controle_suprimentos.db`, num terminal na pasta do projeto:

```
set "DESTINO_DATABASE_URL=postgresql://..."   (a string do Neon, entre aspas por causa do &)
py -m pip install -r requirements.txt
py levar_para_postgres.py
```

O script copia filiais, departamentos, itens, recebimentos e envios, confere as contagens e se recusa a rodar se o destino já tiver lançamentos. Usuários não são copiados.

## O que esperar do plano grátis

- O servidor **dorme após 15 minutos sem uso**. O primeiro acesso depois disso demora cerca de 1 minuto.
- Se o servidor reiniciar, ninguém precisa entrar de novo: a sessão fica no banco (30 dias).
- O Neon grátis tem 0,5 GB, muito mais do que este sistema usa.
- Se o build ou o servidor cair por falta de memória ("Out of memory" no log do Render), mude o serviço para o plano Starter. Medido aqui: o servidor usa cerca de 180 MB. O build das telas usa cerca de 750 MB, mas roda numa máquina de build de 8 GB.
- Com domínio próprio, o build precisa ser refeito depois de configurar o domínio.

## Backup

No Neon, o plano grátis guarda o histórico de alguns dias. Para uma cópia sua, use `pg_dump` com a string de conexão.
