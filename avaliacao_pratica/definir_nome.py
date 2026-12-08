"""
Coloca o seu nome completo em todos os arquivos do projeto.

Uso:   python definir_nome.py "Seu Nome Completo"
"""
import os
import sys

MARCADOR = "SEU NOME" + " COMPLETO"  # escrito assim para este arquivo não ser alterado
EXTENSOES = (".py", ".md", ".txt", ".gitignore")

if len(sys.argv) < 2 or not sys.argv[1].strip():
    print('Uso: python definir_nome.py "Seu Nome Completo"')
    sys.exit(1)

nome = sys.argv[1].strip()
pasta = os.path.dirname(os.path.abspath(__file__))
alterados = 0

for raiz, pastas, arquivos in os.walk(pasta):
    pastas[:] = [p for p in pastas if p not in ("venv", ".venv", "__pycache__", ".git")]
    for arquivo in arquivos:
        caminho = os.path.join(raiz, arquivo)
        if caminho == os.path.abspath(__file__) or not (arquivo.endswith(EXTENSOES) or arquivo == ".gitignore"):
            continue
        with open(caminho, encoding="utf-8", newline="") as f:
            conteudo = f.read()
        if MARCADOR in conteudo:
            with open(caminho, "w", encoding="utf-8", newline="") as f:
                f.write(conteudo.replace(MARCADOR, nome))
            alterados += 1
            print("Atualizado:", os.path.relpath(caminho, pasta))

print(f"\nPronto! Nome definido em {alterados} arquivo(s).")
