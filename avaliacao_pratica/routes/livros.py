__autor__ = "Renato Moreira Santos Faria"

import sqlite3

from flask import Blueprint, request, jsonify

from database import conectar_banco
from routes.auth import admin_required

livros_bp = Blueprint("livros", __name__)

ERRO_BANCO = {"erro": "Erro ao acessar o banco de dados."}


def formatar_livro(linha):
    """Monta o JSON do livro com os dados do autor relacionado (vindos do JOIN)."""
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor"],
            "nacionalidade": linha["nacionalidade"]
        }
    }


def validar_livro(dados):
    """Valida o JSON de um livro. Retorna (titulo, ano, autor_id, mensagem_de_erro)."""
    if not dados:
        return None, None, None, "Envie os dados em formato JSON."

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not isinstance(titulo, str) or not titulo.strip():
        return None, None, None, "titulo é obrigatório e não pode ser vazio."

    if not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return None, None, None, "autor_id é obrigatório e deve ser um número inteiro."

    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return None, None, None, "ano deve ser um número inteiro."

    return titulo.strip(), ano, autor_id, None


# ------------------------------------------------------------------ GET /livros (público)
@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar_banco()
    try:
        livros = conexao.execute("""
            SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
                   autores.nome AS autor, autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autor_id = autores.id
            ORDER BY livros.id
        """).fetchall()
    except sqlite3.Error:
        return jsonify(ERRO_BANCO), 500
    finally:
        conexao.close()

    return jsonify([formatar_livro(livro) for livro in livros]), 200


# ------------------------------------------------------------------ GET /livros/<id> (público)
@livros_bp.route("/livros/<int:id>", methods=["GET"])
def buscar_livro(id):
    conexao = conectar_banco()
    try:
        livro = conexao.execute("""
            SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
                   autores.nome AS autor, autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autor_id = autores.id
            WHERE livros.id = ?
        """, (id,)).fetchone()
    except sqlite3.Error:
        return jsonify(ERRO_BANCO), 500
    finally:
        conexao.close()

    if livro is None:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify(formatar_livro(livro)), 200


# ------------------------------------------------------------------ POST /livros (somente administrador)
@livros_bp.route("/livros", methods=["POST"])
@admin_required
def cadastrar_livro():
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT id FROM autores WHERE id = ?", (autor_id,)
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        cursor = conexao.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (titulo, ano, autor_id)
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Livro cadastrado com sucesso!",
            "livro": {"id": cursor.lastrowid, "titulo": titulo, "ano": ano, "autor_id": autor_id}
        }), 201

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()


# ------------------------------------------------------------------ PUT /livros/<id> (somente administrador)
@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@admin_required
def atualizar_livro(id):
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT id FROM autores WHERE id = ?", (autor_id,)
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        resultado = conexao.execute("""
            UPDATE livros SET titulo = ?, ano = ?, autor_id = ?
            WHERE id = ?
        """, (titulo, ano, autor_id, id))
        conexao.commit()

        if resultado.rowcount == 0:
            return jsonify({"erro": "Livro não encontrado."}), 404

        return jsonify({"mensagem": "Livro atualizado com sucesso!"}), 200

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()


# ------------------------------------------------------------------ DELETE /livros/<id> (somente administrador)
@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@admin_required
def excluir_livro(id):
    conexao = conectar_banco()
    try:
        resultado = conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()

        if resultado.rowcount == 0:
            return jsonify({"erro": "Livro não encontrado."}), 404

        return "", 204  # sucesso, sem corpo

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()
