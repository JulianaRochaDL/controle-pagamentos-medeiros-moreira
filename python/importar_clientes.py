from pathlib import Path
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

from openpyxl import load_workbook

from conexao import conectar

from clientes import (
    validar_nome,
    validar_cpf,
    validar_telefone,
    validar_data,
    validar_valor,
    validar_dia,
    validar_status,
    cpf_existente
)


def importar_clientes_excel():
    """Importa e atualiza clientes usando uma planilha Excel."""

    # Localizar a planilha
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
        # Abrir a planilha
        workbook = load_workbook(caminho_arquivo)

        if "Clientes" not in workbook.sheetnames:
            raise ValueError(
                "A planilha precisa conter uma aba chamada 'Clientes'."
            )

        planilha = workbook["Clientes"]

        # Conferir os cabeçalhos
        cabecalhos = [
            "id_cliente",
            "nome",
            "cpf",
            "telefone",
            "data_entrada",
            "valor_mensal",
            "dia_vencimento",
            "status_cliente"
        ]

        primeira_linha = next(
            planilha.iter_rows(
                min_row=1,
                max_row=1,
                values_only=True
            ),
            None
        )

        if primeira_linha is None:
            raise ValueError("A planilha está vazia.")

        primeira_linha = [
            str(valor).strip() if valor is not None else ""
            for valor in primeira_linha
        ]

        if primeira_linha != cabecalhos:
            raise ValueError(
                "Os cabeçalhos da planilha não correspondem ao modelo."
            )

        # Conectar ao banco
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        # Listas de operações
        clientes_para_inserir = []
        clientes_para_atualizar = []
        ids_planilha = set()
        cpfs_planilha = set()
        erros = []
        clientes_sem_alteracoes = 0

        # Percorrer as linhas da planilha
        for numero_linha, linha in enumerate(
            planilha.iter_rows(min_row=2, values_only=True),
            start=2
        ):

            if all(valor is None for valor in linha):
                continue

            try:
                if len(linha) < 8:
                    raise ValueError("Existem campos ausentes.")

                (
                    id_cliente,
                    nome,
                    cpf,
                    telefone,
                    data_entrada,
                    valor_mensal,
                    dia_vencimento,
                    status_cliente
                ) = linha[:8]

                # Os sete campos cadastrais são obrigatórios
                if any(
                    valor is None or str(valor).strip() == ""
                    for valor in linha[1:8]
                ):
                    raise ValueError(
                        "Todos os campos cadastrais devem ser preenchidos."
                    )

                # Identificar cliente existente ou novo
                if id_cliente is not None and str(id_cliente).strip() != "":

                    if isinstance(id_cliente, float):
                        if not id_cliente.is_integer():
                            raise ValueError("ID do cliente inválido.")

                    id_cliente = int(id_cliente)

                    if id_cliente <= 0:
                        raise ValueError("ID do cliente inválido.")

                    if id_cliente in ids_planilha:
                        raise ValueError(
                            "ID repetido na própria planilha."
                        )

                    ids_planilha.add(id_cliente)

                    cursor.execute(
                        """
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
                        WHERE id_cliente = %s
                        """,
                        (id_cliente,)
                    )

                    cliente_banco = cursor.fetchone()

                    if cliente_banco is None:
                        raise ValueError(
                            f"O ID {id_cliente} não existe no banco de dados."
                        )

                    cpf_original = "".join(
                        caractere
                        for caractere in str(cliente_banco["cpf"])
                        if caractere.isdigit()
                    )

                else:
                    id_cliente = None
                    cpf_original = None

                # Normalizar CPF
                if isinstance(cpf, (int, float)):
                    if isinstance(cpf, float) and not cpf.is_integer():
                        raise ValueError("CPF inválido.")

                    cpf = str(int(cpf)).zfill(11)
                else:
                    cpf = str(cpf).strip()

                cpf_normalizado = "".join(
                    caractere
                    for caractere in cpf
                    if caractere.isdigit()
                )

                # Preservar CPF antigo se não foi alterado
                if id_cliente is not None and cpf_normalizado == cpf_original:
                    cpf = cpf_normalizado
                else:
                    cpf = validar_cpf(cpf)

                # Verificar CPF repetido na planilha
                if cpf in cpfs_planilha:
                    raise ValueError(
                        "CPF repetido na própria planilha."
                    )

                # Validar nome
                nome = validar_nome(str(nome))

                # Validar telefone
                if isinstance(telefone, (int, float)):
                    telefone = str(int(telefone))
                else:
                    telefone = str(telefone)

                telefone = validar_telefone(telefone)

                # Validar data de entrada
                if isinstance(data_entrada, (datetime, date)):
                    data_entrada = data_entrada.strftime("%Y-%m-%d")
                else:
                    data_entrada = str(data_entrada).strip()

                data_entrada = validar_data(data_entrada)

                # Validar valor mensal
                valor_mensal = validar_valor(str(valor_mensal))

                # Validar dia de vencimento
                if isinstance(dia_vencimento, (int, float)):
                    if float(dia_vencimento).is_integer():
                        dia_vencimento = str(int(dia_vencimento))
                    else:
                        raise ValueError(
                            "Dia de vencimento inválido."
                        )
                else:
                    dia_vencimento = str(dia_vencimento)

                dia_vencimento = validar_dia(dia_vencimento)

                # Validar situação do cliente
                status_cliente = validar_status(
                    str(status_cliente)
                )

                # Verificar se o CPF pertence a outro cliente
                cliente_com_cpf = cpf_existente(
                    cursor,
                    cpf,
                    id_excluir=id_cliente
                )

                if cliente_com_cpf:
                    raise ValueError(
                        f"CPF já cadastrado para "
                        f"{cliente_com_cpf['nome']}."
                    )

                cpfs_planilha.add(cpf)

                # Organizar os dados cadastrais
                dados_cliente = (
                    nome,
                    cpf,
                    telefone,
                    data_entrada,
                    valor_mensal,
                    dia_vencimento,
                    status_cliente
                )

                # Separar clientes novos e existentes
                if id_cliente is None:
                    clientes_para_inserir.append((numero_linha, *dados_cliente))

                else:
                    # Comparar os dados da planilha com os dados do MySQL
                    dados_banco = (
                        cliente_banco["nome"],
                        "".join(
                            caractere
                            for caractere in str(cliente_banco["cpf"])
                            if caractere.isdigit()
                        ),
                        cliente_banco["telefone"],
                        (
                            cliente_banco["data_entrada"].strftime("%Y-%m-%d")
                            if isinstance(cliente_banco["data_entrada"], (datetime, date))
                            else str(cliente_banco["data_entrada"])
                        ),
                        cliente_banco["valor_mensal"],
                        cliente_banco["dia_vencimento"],
                        cliente_banco["status_cliente"]
                    )

                    dados_planilha = (
                        nome,
                        cpf,
                        telefone,
                        data_entrada,
                        valor_mensal,
                        dia_vencimento,
                        status_cliente
                    )

                    if dados_planilha != dados_banco:
                        clientes_para_atualizar.append(
                            (id_cliente, *dados_cliente)
                        )
                    else:
                        clientes_sem_alteracoes += 1

            except (ValueError, TypeError, InvalidOperation) as erro:
                erros.append(
                    f"Linha {numero_linha}: {erro}"
                )

        # Se houver erros, não executar nenhuma operação
        if erros:
            print("\nForam encontrados problemas na planilha:")

            for erro in erros:
                print("-", erro)

            print("\nNenhum cliente foi importado ou atualizado.")
            return

        # Inserir clientes novos
        ids_gerados = []

        if clientes_para_inserir:

            consulta_inserir = """
                INSERT INTO clientes (
                    nome,
                    cpf,
                    telefone,
                    data_entrada,
                    valor_mensal,
                    dia_vencimento,
                    status_cliente
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """

            for numero_linha, nome, cpf, telefone, data_entrada, valor_mensal, dia_vencimento, status_cliente in clientes_para_inserir:

                cursor.execute(
                    consulta_inserir,
                    (
                        nome,
                        cpf,
                        telefone,
                        data_entrada,
                        valor_mensal,
                        dia_vencimento,
                        status_cliente
                    )
                )

                id_gerado = cursor.lastrowid

                ids_gerados.append((numero_linha, id_gerado))

        # Atualizar clientes existentes
        if clientes_para_atualizar:

            consulta_atualizar = """
                UPDATE clientes
                SET
                    nome = %s,
                    cpf = %s,
                    telefone = %s,
                    data_entrada = %s,
                    valor_mensal = %s,
                    dia_vencimento = %s,
                    status_cliente = %s
                WHERE id_cliente = %s;
            """

            dados_atualizacao = [
                (
                    nome,
                    cpf,
                    telefone,
                    data_entrada,
                    valor_mensal,
                    dia_vencimento,
                    status_cliente,
                    id_cliente
                )
                for (
                    id_cliente,
                    nome,
                    cpf,
                    telefone,
                    data_entrada,
                    valor_mensal,
                    dia_vencimento,
                    status_cliente
                ) in clientes_para_atualizar
            ]

            cursor.executemany(
                consulta_atualizar,
                dados_atualizacao
            )

        # Confirmar as operações
        conexao.commit()

        if ids_gerados:

            for numero_linha, id_gerado in ids_gerados:
                planilha.cell(row=numero_linha, column=1).value = id_gerado

            workbook.save(caminho_arquivo)

        print("\nSincronização realizada com sucesso!")
        print("Clientes novos:", len(clientes_para_inserir))
        print("Clientes atualizados:", len(clientes_para_atualizar))
        print("Clientes sem alterações:", clientes_sem_alteracoes)

    except Exception:
        if conexao is not None:
            conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

        if workbook is not None:
            workbook.close()
