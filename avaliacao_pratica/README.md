# 📚 API REST — Biblioteca

**Autor:** Renato Moreira Santos Faria
**Disciplina:** Desenvolvimento Back End — Avaliação Prática

API REST para gerenciamento de uma biblioteca, desenvolvida com **Python, Flask e SQLite**. Possui CRUD de autores e livros, **autenticação com JWT**, **controle de acesso por perfil** (usuário comum x administrador), tratamento de erros e códigos HTTP padronizados.

---

## 🗂️ Estrutura

```
avaliacao_pratica/
├── app.py                  # cria o app, configura o JWT, registra Blueprints e error handlers
├── database.py             # conexão com o SQLite e criação das tabelas
├── requirements.txt        # dependências
├── README.md
├── gerar_evidencias.py     # executa os 16 cenários de teste e gera o relatório
├── evidencias/
│   └── evidencias_testes.md
└── routes/
    ├── __init__.py
    ├── autores.py          # Blueprint: CRUD de autores
    ├── livros.py           # Blueprint: CRUD de livros (com JOIN em autores)
    └── auth.py             # Blueprint: cadastro, login, perfil e decorator admin_required
```

O arquivo `biblioteca.db` é criado automaticamente na primeira execução.

---

## 🚀 Instalação e execução

Pré-requisito: Python 3.10+.

```bash
# 1. Entrar na pasta do projeto
cd avaliacao_pratica

# 2. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate            # Windows (CMD / PowerShell)
source venv/Scripts/activate     # Windows (Git Bash)
source venv/bin/activate         # Linux / macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Iniciar a API
python app.py
```

A API fica em **http://127.0.0.1:5000**.

Opcional (recomendado fora do ambiente de estudo): definir a chave do JWT por variável de ambiente
`JWT_SECRET_KEY`.

---

## 🔐 O que é JWT e como é usado aqui

**JWT (JSON Web Token)** é um "crachá digital" assinado pelo servidor. Fluxo:

1. O usuário faz **login** (`POST /login`) com e-mail e senha.
2. Se estiverem corretos, a API devolve um **token JWT**.
3. Nas próximas requisições, o cliente envia o token no cabeçalho `Authorization: Bearer <token>`.
4. A API valida a assinatura e a validade do token (1 hora) e sabe quem é o usuário, sem pedir a senha de novo.

Dois conceitos diferentes:

- **Autenticação**: provar quem você é (login + token). Falha → **401 Unauthorized**.
- **Autorização**: o que você pode fazer (perfil). Autenticado sem permissão → **403 Forbidden**.

As senhas **nunca** são salvas em texto puro: usa-se `generate_password_hash()` no cadastro e `check_password_hash()` no login.

---

## 🔌 Rotas

| Método | Rota | Acesso | Descrição | Códigos |
|--------|------|--------|-----------|---------|
| POST | `/cadastro` | Público | Cadastra usuário (`perfil`: `usuario` ou `administrador`) | 201, 400, 409 |
| POST | `/login` | Público | Valida credenciais e devolve o JWT | 200, 400, 401 |
| GET | `/perfil` | Autenticado | Dados do usuário logado | 200, 401 |
| GET | `/autores` | Público | Lista autores | 200 |
| GET | `/autores/<id>` | Público | Consulta um autor | 200, 404 |
| POST | `/autores` | Administrador | Cadastra autor | 201, 400, 401, 403 |
| PUT | `/autores/<id>` | Administrador | Atualiza autor | 200, 400, 404, 401, 403 |
| DELETE | `/autores/<id>` | Administrador | Exclui autor (409 se tiver livros) | 204, 404, 409, 401, 403 |
| GET | `/livros` | Público | Lista livros **com dados do autor** (JOIN) | 200 |
| GET | `/livros/<id>` | Público | Consulta um livro com o autor | 200, 404 |
| POST | `/livros` | Administrador | Cadastra livro (autor deve existir) | 201, 400, 404, 401, 403 |
| PUT | `/livros/<id>` | Administrador | Atualiza livro | 200, 400, 404, 401, 403 |
| DELETE | `/livros/<id>` | Administrador | Exclui livro | 204, 404, 401, 403 |

### Exemplos de corpo (JSON)

```jsonc
// POST /cadastro
{ "nome": "Maria", "email": "maria@email.com", "senha": "123456", "perfil": "administrador" }

// POST /login
{ "email": "maria@email.com", "senha": "123456" }

// POST /autores
{ "nome": "Machado de Assis", "nacionalidade": "Brasileira" }

// POST /livros
{ "titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1 }
```

Rotas protegidas exigem o cabeçalho: `Authorization: Bearer SEU_TOKEN`.

> Para testar como administrador, cadastre um usuário com `"perfil": "administrador"`. Em um sistema real, a criação de administradores seria restrita; aqui o campo é livre para facilitar os testes da disciplina.

---

## 🧠 Como o código funciona

- **`database.py`** — `conectar_banco()` centraliza a conexão (com `Row` e chaves estrangeiras ativas) e `criar_tabelas()` cria `autores`, `livros` e `usuarios`.
- **`app.py`** — configura `JWTManager`, registra os 3 Blueprints e define os *error handlers* (404, 405, 500) e as respostas JSON de erro do JWT (token ausente, inválido ou expirado → 401).
- **`routes/auth.py`** — cadastro, login, perfil e o decorator **`admin_required`**, que valida o token e consulta o perfil no banco (403 se não for administrador).
- **`routes/autores.py` e `routes/livros.py`** — CRUD com validação de campos, verificação de existência antes de atualizar/excluir, consultas SQL parametrizadas (`?`), `try/except/finally` com `rollback` e fechamento da conexão. Livros usam `JOIN` com autores.

### Códigos HTTP

| Código | Uso |
|--------|-----|
| 200 | Consulta/atualização concluída |
| 201 | Registro criado |
| 204 | Exclusão concluída (sem corpo) |
| 400 | Campo obrigatório ausente ou inválido |
| 401 | Token ausente/inválido/expirado ou login incorreto |
| 403 | Autenticado, mas sem perfil de administrador |
| 404 | Recurso inexistente (autor, livro ou rota) |
| 405 | Método não permitido na rota |
| 409 | Conflito (e-mail repetido; autor com livros) |
| 500 | Erro interno (resposta genérica, sem detalhes) |

---

## ✅ Evidências dos testes

Os 16 cenários exigidos (sucesso e erro), mais 7 casos de erro adicionais, estão documentados em
[`evidencias/evidencias_testes.md`](evidencias/evidencias_testes.md), com requisição, resposta e status de cada teste.

Para executá-los novamente (usa banco temporário):

```bash
python gerar_evidencias.py
```

| Nº | Cenário | Resultado |
|----|---------|-----------|
| 1–5 | CRUD de autores (cadastrar, listar, consultar, atualizar, excluir) | 201 / 200 / 200 / 200 / 204 |
| 6–9 | CRUD de livros (cadastrar, listar com autor, atualizar, excluir) | 201 / 200 / 200 / 204 |
| 10 | Cadastrar usuário | 201 |
| 11 | Login e obtenção do JWT | 200 |
| 12 | `/perfil` com token | 200 |
| 13 | `/perfil` sem token | 401 |
| 14 | Cadastrar livro como usuário comum | 403 |
| 15 | Cadastrar livro como administrador | 201 |
| 16 | Consultar registro inexistente | 404 |

> Os mesmos testes também podem ser feitos manualmente no Postman ou Thunder Client.

---

## 🛠️ Tecnologias

Python 3 · Flask · Flask-JWT-Extended · SQLite · Werkzeug
