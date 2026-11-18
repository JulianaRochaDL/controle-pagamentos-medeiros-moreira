from pathlib import Path
from copy import copy
from openpyxl import load_workbook

from conexao import conectar


def exportar_clientes_excel():
    """Exporta os clientes cadastrados no MySQL para o Excel."""

    pasta_projeto = Path(__file__).resolve().parent.parent

    caminho_arquivo = (
        pasta_projeto / "dados" / "entrada" / "clientes.xlsx"
    )

    if not caminho_arquivo.exists():
        raise FileNotFoundError(
            f"Planilha não encontrada: {caminho_arquivo}"
        )

    conexao = None
    cursor = None
    workbook = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        consulta = """
            SELECT
                id_cliente,
                nome,
                cpf,
                telefone,
                data_entrada,
                valor_mensal,
                dia_vencimento,
                status_cliente
            FROM clientes
            ORDER BY nome;
            """

        cursor.execute(consulta)
        clientes = cursor.fetchall()

        workbook = load_workbook(caminho_arquivo)

        if "Clientes" not in workbook.sheetnames:
            raise ValueError(
                "A planilha precisa conter uma aba chamada 'Clientes'."
            )

        planilha = workbook["Clientes"]

        # Limpar os dados antigos, preservando a formatação
        for linha in planilha.iter_rows(
            min_row=2,
            max_row=planilha.max_row,
            max_col=8
        ):
            for celula in linha:
                celula.value = None

        # Preencher a planilha com os dados do MySQL
        for numero_linha, cliente in enumerate(clientes, start=2):

            dados = [
                cliente["id_cliente"],
                cliente["nome"],
                cliente["cpf"],
                cliente["telefone"],
                cliente["data_entrada"],
                cliente["valor_mensal"],
                cliente["dia_vencimento"],
                cliente["status_cliente"]
            ]

            for coluna, valor in enumerate(dados, start=1):
                celula = planilha.cell(
                    row=numero_linha,
                    column=coluna
                )

                celula.value = valor

                # Reaproveitar a formatação da primeira linha de dados
                if numero_linha > 2:
                    celula._style = copy(
                        planilha.cell(row=2, column=coluna)._style
                    )

            planilha.cell(numero_linha, 1).number_format = "0"
            planilha.cell(numero_linha, 3).number_format = "@"
            planilha.cell(numero_linha, 4).number_format = "@"
            planilha.cell(numero_linha, 5).number_format = "dd/mm/yyyy"
            planilha.cell(numero_linha, 6).number_format = 'R$ #,##0.00'

        workbook.save(caminho_arquivo)

        print("\nExportação realizada com sucesso!")
        print("Total de clientes exportados:", len(clientes))
        print("Arquivo atualizado:", caminho_arquivo)

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

        if workbook is not None:
            workbook.close()
