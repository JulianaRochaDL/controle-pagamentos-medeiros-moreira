import os
import sys
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


# Localiza o arquivo .env
if getattr(sys, "frozen", False):
    PASTA_BASE = Path(sys.executable).resolve().parent
else:
    PASTA_BASE = Path(__file__).resolve().parent

caminho_env = PASTA_BASE / ".env"

load_dotenv(caminho_env)


def conectar():
    """Cria e retorna uma conexão com o banco de dados."""

    configuracoes = {
        "DB_HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "DB_PORT": os.getenv("DB_PORT", "3306"),
        "DB_USER": os.getenv("DB_USER"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD"),
        "DB_NAME": os.getenv("DB_NAME")
    }

    # Verificar se as configurações obrigatórias foram preenchidas
    obrigatorias = ("DB_USER", "DB_PASSWORD", "DB_NAME")

    faltando = [
        chave for chave in obrigatorias
        if not configuracoes[chave]
    ]

    if faltando:
        raise ValueError(
            "Configurações ausentes no arquivo .env: "
            + ", ".join(faltando)
        )

    # Criar conexão com o MySQL
    conexao = mysql.connector.connect(
        host=configuracoes["DB_HOST"],
        port=int(configuracoes["DB_PORT"]),
        user=configuracoes["DB_USER"],
        password=configuracoes["DB_PASSWORD"],
        database=configuracoes["DB_NAME"]
    )

    return conexao
