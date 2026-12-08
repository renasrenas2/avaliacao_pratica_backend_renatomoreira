__autor__ = "Renato Moreira Santos Faria"

import sqlite3
from functools import wraps

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, jwt_required, get_jwt_identity, verify_jwt_in_request
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import conectar_banco

auth_bp = Blueprint("auth", __name__)

PERFIS_PERMITIDOS = ("usuario", "administrador")


# ------------------------------------------------------------------
# Decorator de AUTORIZAÇÃO: só deixa passar quem tem perfil "administrador"
# ------------------------------------------------------------------
def admin_required(funcao):
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()  # sem token/inválido/expirado -> HTTP 401 (tratado no app.py)
        usuario_id = get_jwt_identity()

        conexao = conectar_banco()
        try:
            usuario = conexao.execute(
                "SELECT perfil FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
        except sqlite3.Error:
            return jsonify({"erro": "Erro ao acessar o banco de dados."}), 500
        finally:
            conexao.close()

        if usuario is None:
            return jsonify({"erro": "Usuário não encontrado."}), 404

        if usuario["perfil"] != "administrador":
            return jsonify({"erro": "Acesso negado. Apenas administradores."}), 403

        return funcao(*args, **kwargs)
    return wrapper


# ------------------------------------------------------------------ POST /cadastro (público)
@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": "nome, email e senha são obrigatórios."}), 400

    if not all(isinstance(campo, str) for campo in (nome, email, senha)):
        return jsonify({"erro": "nome, email e senha devem ser textos."}), 400

    email = email.strip().lower()
    if "@" not in email:
        return jsonify({"erro": "E-mail inválido."}), 400

    if perfil not in PERFIS_PERMITIDOS:
        return jsonify({"erro": "perfil deve ser 'usuario' ou 'administrador'."}), 400

    senha_hash = generate_password_hash(senha)  # a senha original nunca é gravada

    conexao = conectar_banco()
    try:
        conexao.execute("""
            INSERT INTO usuarios (nome, email, senha, perfil)
            VALUES (?, ?, ?, ?)
        """, (nome.strip(), email, senha_hash, perfil))
        conexao.commit()
        return jsonify({"mensagem": "Usuário cadastrado com sucesso!"}), 201

    except sqlite3.IntegrityError:
        conexao.rollback()
        return jsonify({"erro": "E-mail já cadastrado."}), 409

    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Erro ao acessar o banco de dados."}), 500

    finally:
        conexao.close()


# ------------------------------------------------------------------ POST /login (público)
@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha or not isinstance(email, str) or not isinstance(senha, str):
        return jsonify({"erro": "Informe e-mail e senha."}), 400

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email.strip().lower(),)
        ).fetchone()
    except sqlite3.Error:
        return jsonify({"erro": "Erro ao acessar o banco de dados."}), 500
    finally:
        conexao.close()

    # Mesma mensagem para e-mail inexistente e senha errada
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    token = create_access_token(identity=str(usuario["id"]))

    return jsonify({
        "mensagem": "Login realizado com sucesso!",
        "token": token
    }), 200


# ------------------------------------------------------------------ GET /perfil (autenticado)
@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
    except sqlite3.Error:
        return jsonify({"erro": "Erro ao acessar o banco de dados."}), 500
    finally:
        conexao.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify(dict(usuario)), 200  # sem senha
