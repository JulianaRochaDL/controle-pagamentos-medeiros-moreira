from conexao import conectar
from entrada import solicitar_input
from datetime import datetime, date
from clientes import validar_cpf

def registrar_pagamento():
    """Registra o pagamento de uma mensalidade."""

    print("\n===== REGISTRAR PAGAMENTO =====")
    print("Digite 0 em qualquer etapa para voltar ao menu.")

    cpf = validar_cpf(
    solicitar_input("\nDigite o CPF do cliente: ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        # 1. Buscar mensalidades ainda não pagas
        consulta = """
        SELECT
            m.id_mensalidade,
            c.nome,
            m.referencia,
            m.vencimento,
            m.valor
        FROM mensalidades AS m

        INNER JOIN clientes AS c
            ON m.id_cliente = c.id_cliente

        LEFT JOIN pagamentos AS p
            ON m.id_mensalidade = p.id_mensalidade

        WHERE REPLACE(REPLACE(REPLACE(c.cpf, '.', ''), '-', ''), ' ', '') = %s
        AND p.id_pagamento IS NULL

        ORDER BY m.referencia;
        """

        cursor.execute(consulta, (cpf,))
        mensalidades = cursor.fetchall()

        if not mensalidades:
            print("\nNenhuma mensalidade pendente encontrada.")
            return

        # 2. Mostrar mensalidades disponíveis
        print("\nMensalidades disponíveis para pagamento:")

        for i, mensalidade in enumerate(mensalidades, start=1):
            print(f"\n{i} - Referência: {mensalidade['referencia']}")
            print("Vencimento:", mensalidade["vencimento"])
            print("Valor: R$", mensalidade["valor"])

        print("\nDigite 0 para cancelar.")

        # 3. Escolher a mensalidade
        opcao = solicitar_input("\nEscolha a mensalidade: ")

        if not opcao.isdigit():
            print("\nOpção inválida.")
            return

        opcao = int(opcao)

        if not 1 <= opcao <= len(mensalidades):
            print("\nOpção inválida.")
            return

        mensalidade = mensalidades[opcao - 1]

        # 4. Receber os dados do pagamento
        print("\nCliente:", mensalidade["nome"])
        print("Valor da mensalidade: R$", mensalidade["valor"])

        data_pagamento = solicitar_input(
            "\nData do pagamento (AAAA-MM-DD): "
        )

        # Validar o formato da data
        try:
            data_pagamento = datetime.strptime(
            data_pagamento, "%Y-%m-%d"
            ).date()

        except ValueError:
            print("\nData inválida. Utilize o formato AAAA-MM-DD.")
            return

        if data_pagamento > date.today():
            print("\nA data do pagamento não pode ser futura.")
            return

        forma_pagamento = solicitar_input(
            "\nForma de pagamento (PIX, Dinheiro ou Transferência): "
        ).strip().capitalize()

        formas_validas = ("Pix", "Dinheiro", "Transferência")

        if forma_pagamento not in formas_validas:
            print("\nForma de pagamento inválida.")
            return

        # 5. Registrar o pagamento
        consulta = """
        INSERT INTO pagamentos (
            id_mensalidade,
            data_pagamento,
            valor_pago,
            forma_pagamento
        )
        VALUES (%s, %s, %s, %s);
        """

        dados_pagamento = (
            mensalidade["id_mensalidade"],
            data_pagamento,
            mensalidade["valor"],
            forma_pagamento
        )

        cursor.execute(consulta, dados_pagamento)

        # 6. Confirmar a gravação
        conexao.commit()

        print("\nPagamento registrado com sucesso!")
        print("Cliente:", mensalidade["nome"])
        print("Valor recebido: R$", mensalidade["valor"])
        print("Forma de pagamento:", forma_pagamento)

    except Exception:
        conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()


# ==========================================
# CONSULTAR PAGAMENTOS POR PERÍODO
# ==========================================

def consultar_pagamentos_periodo():
    """Consulta pagamentos realizados em determinado período."""

    print("\n===== CONSULTAR PAGAMENTOS POR PERÍODO =====")
    print("Digite 0 em qualquer etapa para voltar ao menu.")

    data_inicial = solicitar_input(
        "\nData inicial (AAAA-MM-DD): "
    )

    data_final = solicitar_input(
        "Data final (AAAA-MM-DD): "
    )

    # Validar as datas
    try:
        data_inicial = datetime.strptime(
            data_inicial, "%Y-%m-%d"
        ).date()

        data_final = datetime.strptime(
            data_final, "%Y-%m-%d"
        ).date()

    except ValueError:
        print("\nData inválida. Utilize o formato AAAA-MM-DD.")
        return

    if data_inicial > data_final:
        print("\nA data inicial não pode ser posterior à data final.")
        return

    if data_final > date.today():
        print("\nA data final não pode ser futura.")
        return

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        # Buscar pagamentos realizados no período
        consulta = """
        SELECT
            c.nome,
            c.cpf,
            m.referencia,
            p.data_pagamento,
            p.valor_pago,
            p.forma_pagamento

        FROM pagamentos AS p

        INNER JOIN mensalidades AS m
            ON p.id_mensalidade = m.id_mensalidade

        INNER JOIN clientes AS c
            ON m.id_cliente = c.id_cliente

        WHERE p.data_pagamento BETWEEN %s AND %s

        ORDER BY p.data_pagamento, c.nome;
        """

        cursor.execute(
            consulta,
            (data_inicial, data_final)
        )

        pagamentos = cursor.fetchall()

        if not pagamentos:
            print("\nNenhum pagamento encontrado nesse período.")
            return

        # Exibir pagamentos
        print("\n===== PAGAMENTOS REALIZADOS =====")
        print(
            "Período:",
            data_inicial.strftime("%d/%m/%Y"),
            "até",
            data_final.strftime("%d/%m/%Y")
        )

        for pagamento in pagamentos:

            print("\n------------------------------------")
            print("Cliente:", pagamento["nome"])
            print("CPF:", pagamento["cpf"])
            print("Referência:", pagamento["referencia"])
            print("Data do pagamento:", pagamento["data_pagamento"])
            print("Valor recebido: R$", pagamento["valor_pago"])
            print("Forma de pagamento:", pagamento["forma_pagamento"])

        # Calcular resumo
        total_recebido = sum(
            pagamento["valor_pago"]
            for pagamento in pagamentos
        )

        quantidade_pagamentos = len(pagamentos)

        print("\n====================================")
        print("       RESUMO DOS RECEBIMENTOS")
        print("====================================")

        print("Quantidade de pagamentos:", quantidade_pagamentos)
        print(f"Total recebido: R$ {total_recebido:.2f}")

        print("====================================")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()
