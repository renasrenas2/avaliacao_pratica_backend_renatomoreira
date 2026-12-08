__autor__ = "Renato Moreira Santos Faria"

import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from database import criar_tabelas
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

app = Flask(__name__)

# Chave do JWT: em produção deve vir de variável de ambiente (nunca fixa no código)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-secreta-somente-para-desenvolvimento-local"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # token válido por 1 hora

jwt = JWTManager(app)

# Garante que o banco e as tabelas existam ao iniciar a API
criar_tabelas()


# ----- Erros de autenticação do JWT padronizados em JSON (HTTP 401) -----
@jwt.unauthorized_loader
def token_ausente(motivo):
    return jsonify({"erro": "Token ausente. Faça login e envie o token."}), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"erro": "Token inválido."}), 401


@jwt.expired_token_loader
def token_expirado(cabecalho, dados):
    return jsonify({"erro": "Token expirado. Faça login novamente."}), 401


# ----- Blueprints -----
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


# ----- Tratamento de erros gerais -----
@app.errorhandler(404)
def rota_nao_encontrada(erro):
    return jsonify({"erro": "Recurso não encontrado."}), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return jsonify({"erro": "Método não permitido para esta rota."}), 405


@app.errorhandler(500)
def erro_interno(erro):
    # Não expõe detalhes internos (stack trace, SQL, caminhos)
    return jsonify({"erro": "Erro interno no servidor."}), 500


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"api": "Biblioteca", "versao": "1.0"}), 200


if __name__ == "__main__":
    app.run(debug=True)
