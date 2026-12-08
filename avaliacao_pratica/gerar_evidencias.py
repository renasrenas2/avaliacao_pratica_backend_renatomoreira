__autor__ = "Renato Moreira Santos Faria"

"""
Executa os 16 cenários de teste exigidos na avaliação e salva as requisições e respostas
em evidencias/evidencias_testes.md.

Usa um banco temporário (não altera o seu biblioteca.db).
Execute com:  python gerar_evidencias.py
"""

import json
import os
import tempfile

import database

database.CAMINHO_BANCO = os.path.join(tempfile.mkdtemp(), "teste.db")

from app import app  # noqa: E402  (importado depois de trocar o banco)

cliente = app.test_client()
linhas = []
resumo = []
falhas = 0


def mostrar_token(valor):
    return valor[:25] + "..." if isinstance(valor, str) and len(valor) > 40 else valor


def chamar(numero, titulo, metodo, rota, esperado, corpo=None, token=None):
    """Faz a requisição, registra a evidência e confere o status esperado."""
    global falhas
    cabecalhos = {"Authorization": f"Bearer {token}"} if token else {}
    resposta = cliente.open(rota, method=metodo, json=corpo, headers=cabecalhos)
    dados = resposta.get_json(silent=True)

    ok = resposta.status_code == esperado
    falhas += 0 if ok else 1
    resumo.append((numero, titulo, f"{metodo} {rota}", esperado, resposta.status_code, "✅" if ok else "❌"))

    linhas.append(f"### {numero}. {titulo}\n")
    linhas.append(f"**Requisição:** `{metodo} {rota}`  ")
    if token:
        linhas.append("**Cabeçalho:** `Authorization: Bearer <token>`  ")
    if corpo is not None:
        linhas.append("**Body (JSON):**\n```json\n" + json.dumps(corpo, indent=2, ensure_ascii=False) + "\n```")
    linhas.append(f"**Resultado esperado:** HTTP {esperado}  ")
    linhas.append(f"**Resultado obtido:** HTTP {resposta.status_code} {'✅' if ok else '❌'}\n")
    if dados is not None:
        if isinstance(dados, dict) and "token" in dados:
            dados = {**dados, "token": mostrar_token(dados["token"])}
        linhas.append("```json\n" + json.dumps(dados, indent=2, ensure_ascii=False) + "\n```\n")
    else:
        linhas.append("_Resposta sem corpo._\n")
    return dados


def login(email, senha):
    resposta = cliente.post("/login", json={"email": email, "senha": senha})
    return resposta.get_json()["token"]


# ---------------- Preparação: cria um administrador (não faz parte dos 16 cenários) ----------------
cliente.post("/cadastro", json={"nome": "Administrador", "email": "admin@biblioteca.com",
                                "senha": "admin123", "perfil": "administrador"})
token_admin = login("admin@biblioteca.com", "admin123")

# ---------------- Autores ----------------
chamar(1, "Cadastrar um autor", "POST", "/autores", 201,
       {"nome": "Machado de Assis", "nacionalidade": "Brasileira"}, token_admin)
chamar(2, "Consultar todos os autores", "GET", "/autores", 200)
chamar(3, "Consultar um autor pelo identificador", "GET", "/autores/1", 200)
chamar(4, "Atualizar um autor", "PUT", "/autores/1", 200,
       {"nome": "Joaquim Maria Machado de Assis", "nacionalidade": "Brasileira"}, token_admin)

# autor extra só para demonstrar a exclusão (o autor 1 ainda terá livros)
cliente.post("/autores", json={"nome": "Autor Temporário"}, headers={"Authorization": f"Bearer {token_admin}"})
chamar(5, "Excluir um autor", "DELETE", "/autores/2", 204, token=token_admin)

# ---------------- Livros ----------------
chamar(6, "Cadastrar um livro relacionado a um autor", "POST", "/livros", 201,
       {"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}, token_admin)
chamar(7, "Consultar livros com informações dos autores (JOIN)", "GET", "/livros", 200)
chamar(8, "Atualizar um livro", "PUT", "/livros/1", 200,
       {"titulo": "Dom Casmurro (edição revisada)", "ano": 1900, "autor_id": 1}, token_admin)
cliente.post("/livros", json={"titulo": "Livro Temporário", "autor_id": 1},
             headers={"Authorization": f"Bearer {token_admin}"})
chamar(9, "Excluir um livro", "DELETE", "/livros/2", 204, token=token_admin)

# ---------------- Autenticação ----------------
chamar(10, "Cadastrar um usuário (perfil comum)", "POST", "/cadastro", 201,
       {"nome": "João Silva", "email": "joao@email.com", "senha": "123456"})
dados_login = chamar(11, "Realizar login e obter o JWT", "POST", "/login", 200,
                     {"email": "joao@email.com", "senha": "123456"})
token_usuario = login("joao@email.com", "123456")
chamar(12, "Acessar /perfil com token válido", "GET", "/perfil", 200, token=token_usuario)
chamar(13, "Tentar acessar /perfil sem token", "GET", "/perfil", 401)

# ---------------- Autorização por perfil ----------------
chamar(14, "Tentar cadastrar um livro como usuário comum", "POST", "/livros", 403,
       {"titulo": "Memórias Póstumas", "ano": 1881, "autor_id": 1}, token_usuario)
chamar(15, "Cadastrar um livro como administrador", "POST", "/livros", 201,
       {"titulo": "Memórias Póstumas de Brás Cubas", "ano": 1881, "autor_id": 1}, token_admin)
chamar(16, "Tentar consultar um registro inexistente", "GET", "/livros/999", 404)

# ---------------- Casos de erro extras ----------------
linhas.append("---\n\n## Casos de erro adicionais\n")
chamar("E1", "Cadastro com e-mail repetido", "POST", "/cadastro", 409,
       {"nome": "João Silva", "email": "joao@email.com", "senha": "123456"})
chamar("E2", "Login com senha incorreta", "POST", "/login", 401,
       {"email": "joao@email.com", "senha": "errada"})
chamar("E3", "Livro com título vazio", "POST", "/livros", 400,
       {"titulo": "  ", "autor_id": 1}, token_admin)
chamar("E4", "Livro com autor_id inexistente", "POST", "/livros", 404,
       {"titulo": "Livro X", "autor_id": 999}, token_admin)
chamar("E5", "Excluir autor que ainda possui livros", "DELETE", "/autores/1", 409, token=token_admin)
chamar("E6", "Token inválido", "GET", "/perfil", 401, token="token.invalido.aqui")
chamar("E7", "Cadastrar autor sem token", "POST", "/autores", 401, {"nome": "Sem Token"})

# ---------------- Salva o relatório ----------------
cabecalho = [
    "# Evidências dos testes — API Biblioteca\n",
    f"**Autor:** {__autor__}\n",
    "Relatório gerado automaticamente por `gerar_evidencias.py` (banco temporário).\n",
    "## Resumo\n",
    "| Nº | Cenário | Requisição | Esperado | Obtido | OK |",
    "|----|---------|------------|----------|--------|----|",
]
for n, titulo, req, esp, obt, ok in resumo:
    cabecalho.append(f"| {n} | {titulo} | `{req}` | {esp} | {obt} | {ok} |")
cabecalho.append("\n## Detalhes de cada teste\n")

os.makedirs("evidencias", exist_ok=True)
with open(os.path.join("evidencias", "evidencias_testes.md"), "w", encoding="utf-8", newline="\n") as arquivo:
    arquivo.write("\n".join(cabecalho + linhas))

print(f"{len(resumo)} testes executados, {falhas} falha(s).")
print("Relatório salvo em evidencias/evidencias_testes.md")
