__autor__ = "Renato Moreira Santos Faria"

import sqlite3

from flask import Blueprint, request, jsonify

from database import conectar_banco
from routes.auth import admin_required

autores_bp = Blueprint("autores", __name__)

ERRO_BANCO = {"erro": "Erro ao acessar o banco de dados."}


def validar_autor(dados):
    """Retorna (nome, nacionalidade, mensagem_de_erro)."""
    if not dados:
        return None, None, "Envie os dados em formato JSON."

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not isinstance(nome, str) or not nome.strip():
        return None, None, "nome é obrigatório e não pode ser vazio."

    if nacionalidade is not None and not isinstance(nacionalidade, str):
        return None, None, "nacionalidade deve ser um texto."

    return nome.strip(), nacionalidade, None


# ------------------------------------------------------------------ GET /autores (público)
@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()
    try:
        autores = conexao.execute("SELECT * FROM autores ORDER BY id").fetchall()
    except sqlite3.Error:
        return jsonify(ERRO_BANCO), 500
    finally:
        conexao.close()

    return jsonify([dict(autor) for autor in autores]), 200


# ------------------------------------------------------------------ GET /autores/<id> (público)
@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = conectar_banco()
    try:
        autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    except sqlite3.Error:
        return jsonify(ERRO_BANCO), 500
    finally:
        conexao.close()

    if autor is None:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(autor)), 200


# ------------------------------------------------------------------ POST /autores (somente administrador)
@autores_bp.route("/autores", methods=["POST"])
@admin_required
def cadastrar_autor():
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade)
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Autor cadastrado com sucesso!",
            "autor": {"id": cursor.lastrowid, "nome": nome, "nacionalidade": nacionalidade}
        }), 201

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()


# ------------------------------------------------------------------ PUT /autores/<id> (somente administrador)
@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_required
def atualizar_autor(id):
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        resultado = conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id)
        )
        conexao.commit()

        if resultado.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado."}), 404

        return jsonify({"mensagem": "Autor atualizado com sucesso!"}), 200

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()


# ------------------------------------------------------------------ DELETE /autores/<id> (somente administrador)
@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_required
def excluir_autor(id):
    conexao = conectar_banco()
    try:
        resultado = conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()

        if resultado.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado."}), 404

        return "", 204

    except sqlite3.IntegrityError:
        # Autor ainda possui livros cadastrados (chave estrangeira)
        conexao.rollback()
        return jsonify({"erro": "Não é possível excluir: o autor possui livros cadastrados."}), 409

    except sqlite3.Error:
        conexao.rollback()
        return jsonify(ERRO_BANCO), 500

    finally:
        conexao.close()
