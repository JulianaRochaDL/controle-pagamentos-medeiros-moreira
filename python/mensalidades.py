from conexao import conectar
from entrada import solicitar_input
from datetime import date
import calendar
from clientes import validar_cpf

# ==========================================
# GERAR MENSALIDADES
# ==========================================

def gerar_mensalidades():
    """Gera as mensalidades do mês para todos os clientes ativos."""

    print("\n===== GERAR MENSALIDADES =====")
    print("Esta operação gerará as mensalidades do mês atual.")
    print("Digite 0 para voltar ao menu.")

    confirmacao = solicitar_input(
        "\nDeseja continuar? (1 - Sim / 0 - Voltar): "
    )

    if confirmacao != "1":
        print("\nOperação cancelada.")
        return

    hoje = date.today()

    # A referência será o primeiro dia do mês atual
    referencia = date(hoje.year, hoje.month, 1)

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        # 1. Buscar todos os clientes ativos
        consulta = """
        SELECT id_cliente, dia_vencimento, valor_mensal
        FROM clientes
        WHERE status_cliente = 'Ativo';
        """

        cursor.execute(consulta)
        clientes = cursor.fetchall()

        if not clientes:
            print("\nNão existem clientes ativos.")
            return

        quantidade = 0

        # 2. Percorrer os clientes
        for cliente in clientes:

            id_cliente = cliente[0]
            dia_vencimento = cliente[1]
            valor = cliente[2]

            # 3. Calcular o último dia do mês
            ultimo_dia = calendar.monthrange(
                hoje.year,
                hoje.month
            )[1]

            # Ajustar o vencimento caso o mês tenha menos dias
            dia = min(dia_vencimento, ultimo_dia)

            vencimento = date(
                hoje.year,
                hoje.month,
                dia
            )

            # 4. Verificar se a mensalidade já existe
            consulta = """
            SELECT id_mensalidade
            FROM mensalidades
            WHERE id_cliente = %s
            AND referencia = %s;
            """

            cursor.execute(
                consulta,
                (id_cliente, referencia)
            )

            mensalidade_existente = cursor.fetchone()

            if mensalidade_existente:
                continue

            # 5. Inserir a mensalidade
            consulta = """
            INSERT INTO mensalidades (
                id_cliente,
                referencia,
                vencimento,
                valor
            )
            VALUES (%s, %s, %s, %s);
            """

            cursor.execute(
                consulta,
                (id_cliente, referencia, vencimento, valor)
            )

            quantidade += 1

        # 6. Confirmar as operações
        conexao.commit()

        print("\nGeração de mensalidades concluída!")
        print("Mês de referência:", referencia.strftime("%m/%Y"))
        print("Mensalidades geradas:", quantidade)

    except Exception:
        if conexao is not None:
            conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

# ==========================================
# CONSULTAR MENSALIDADES
# ==========================================

def consultar_mensalidades():
    """Consulta mensalidades e identifica sua situação."""

    print("\n===== CONSULTAR MENSALIDADES =====")
    print("Digite 0 para voltar ao menu.")

    confirmacao = solicitar_input(
        "\nDeseja consultar as mensalidades? (1 - Sim / 0 - Voltar): "
    )

    if confirmacao != "1":
        print("\nConsulta cancelada.")
        return

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT
            c.nome,
            m.referencia,
            m.vencimento,
            m.valor,
            p.data_pagamento,
            p.valor_pago,
            p.forma_pagamento,

            CASE
                WHEN p.id_pagamento IS NOT NULL
                    THEN 'Pago'

                WHEN m.vencimento < CURRENT_DATE
                    THEN 'Vencido'

                ELSE 'Pendente'
            END AS situacao

        FROM mensalidades AS m

        INNER JOIN clientes AS c
            ON m.id_cliente = c.id_cliente

        LEFT JOIN pagamentos AS p
            ON m.id_mensalidade = p.id_mensalidade

        ORDER BY m.vencimento, c.nome;
        """

        cursor.execute(consulta)
        mensalidades = cursor.fetchall()

        print("\n===== SITUAÇÃO DAS MENSALIDADES =====")

        if not mensalidades:
            print("\nNenhuma mensalidade encontrada.")
            return

        for mensalidade in mensalidades:

            print("\nCliente:", mensalidade["nome"])
            print("Referência:", mensalidade["referencia"])
            print("Vencimento:", mensalidade["vencimento"])
            print("Valor: R$", mensalidade["valor"])
            print("Situação:", mensalidade["situacao"])

            if mensalidade["situacao"] == "Pago":
                print("Data do pagamento:", mensalidade["data_pagamento"])
                print("Valor pago: R$", mensalidade["valor_pago"])
                print("Forma de pagamento:", mensalidade["forma_pagamento"])

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()


# ==========================================
# CONSULTAR CLIENTES INADIMPLENTES
# ==========================================

def consultar_inadimplentes():
    """Consulta clientes que possuem mensalidades vencidas e não pagas."""

    print("\n===== CLIENTES INADIMPLENTES =====")
    print("São consideradas inadimplentes as mensalidades")
    print("com vencimento anterior à data atual e sem pagamento.")
    print("Digite 0 para voltar ao menu.")

    confirmacao = solicitar_input(
        "\nDeseja consultar os inadimplentes? (1 - Sim / 0 - Voltar): "
    )

    if confirmacao != "1":
        print("\nConsulta cancelada.")
        return

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT
            c.id_cliente,
            c.nome,
            c.cpf,
            c.telefone,
            m.referencia,
            m.vencimento,
            m.valor

        FROM mensalidades AS m

        INNER JOIN clientes AS c
            ON m.id_cliente = c.id_cliente

        LEFT JOIN pagamentos AS p
            ON m.id_mensalidade = p.id_mensalidade

        WHERE p.id_pagamento IS NULL
        AND m.vencimento < CURRENT_DATE

        ORDER BY c.nome, m.vencimento;
        """

        cursor.execute(consulta)
        mensalidades = cursor.fetchall()

        if not mensalidades:
            print("\nNenhum cliente inadimplente no momento.")
            return

        # Agrupar mensalidades por cliente
        clientes = {}

        for mensalidade in mensalidades:

            id_cliente = mensalidade["id_cliente"]

            if id_cliente not in clientes:
                clientes[id_cliente] = {
                    "nome": mensalidade["nome"],
                    "cpf": mensalidade["cpf"],
                    "telefone": mensalidade["telefone"],
                    "mensalidades": [],
                    "total_devedor": 0
                }

            clientes[id_cliente]["mensalidades"].append(mensalidade)

            clientes[id_cliente]["total_devedor"] += mensalidade["valor"]

        # Exibir os resultados
        print("\n===== RELATÓRIO DE INADIMPLÊNCIA =====")

        for cliente in clientes.values():

            print("\n------------------------------------")
            print("Cliente:", cliente["nome"])
            print("CPF:", cliente["cpf"])
            print("Telefone:", cliente["telefone"])

            print("\nMensalidades vencidas:")

            for mensalidade in cliente["mensalidades"]:
                print(
                    f"- Referência: {mensalidade['referencia']} | "
                    f"Vencimento: {mensalidade['vencimento']} | "
                    f"Valor: R$ {mensalidade['valor']}"
                )

            print(
                "\nTotal em aberto: R$",
                cliente["total_devedor"]
            )

        # Calcular o resumo geral
        total_mensalidades = sum(
            len(cliente["mensalidades"])
            for cliente in clientes.values()
        )

        valor_total_devedor = sum(
            cliente["total_devedor"]
            for cliente in clientes.values()
        )

        # Exibir resumo geral
        print("\n====================================")
        print("       RESUMO DA INADIMPLÊNCIA")
        print("====================================")

        print("Clientes inadimplentes:", len(clientes))
        print("Mensalidades vencidas:", total_mensalidades)
        print(f"Valor total em aberto: R$ {valor_total_devedor:.2f}")

        print("====================================")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()


# ==========================================
# RELATÓRIO FINANCEIRO MENSAL
# ==========================================

def relatorio_financeiro_mensal():
    """Apresenta o resumo financeiro de um mês específico."""

    print("\n===== RELATÓRIO FINANCEIRO MENSAL =====")
    print("Digite 0 para voltar ao menu.")

    mes = solicitar_input("\nDigite o mês (MM): ")
    ano = solicitar_input("Digite o ano (AAAA): ")

    if not mes.isdigit() or not ano.isdigit():
        print("\nMês ou ano inválido.")
        return

    mes = int(mes)
    ano = int(ano)

    if not 1 <= mes <= 12 or not 1900 <= ano <= 9999:
        print("\nMês ou ano inválido.")
        return

    referencia = f"{ano}-{mes:02d}-01"

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT
            COALESCE(SUM(m.valor), 0) AS total_previsto,

            COALESCE(
                SUM(
                    CASE
                        WHEN p.id_pagamento IS NOT NULL
                        THEN p.valor_pago
                        ELSE 0
                    END
                ), 0
            ) AS total_recebido,

            COALESCE(
                SUM(
                    CASE
                        WHEN p.id_pagamento IS NULL
                        AND m.vencimento >= CURRENT_DATE
                        THEN m.valor
                        ELSE 0
                    END
                ), 0
            ) AS total_pendente,

            COALESCE(
                SUM(
                    CASE
                        WHEN p.id_pagamento IS NULL
                        AND m.vencimento < CURRENT_DATE
                        THEN m.valor
                        ELSE 0
                    END
                ), 0
            ) AS total_vencido

        FROM mensalidades AS m

        LEFT JOIN pagamentos AS p
            ON m.id_mensalidade = p.id_mensalidade

        WHERE m.referencia = %s;
        """

        cursor.execute(consulta, (referencia,))
        resultado = cursor.fetchone()

        total_previsto = resultado["total_previsto"]
        total_recebido = resultado["total_recebido"]
        total_pendente = resultado["total_pendente"]
        total_vencido = resultado["total_vencido"]

        if total_previsto == 0:
            print("\nNenhuma mensalidade encontrada para esse mês.")
            return

        taxa_recebimento = (
            total_recebido / total_previsto
        ) * 100

        print("\n====================================")
        print("       RESUMO FINANCEIRO")
        print("====================================")

        print(f"Referência: {mes:02d}/{ano}")
        print(f"Total previsto: R$ {total_previsto:.2f}")
        print(f"Total recebido: R$ {total_recebido:.2f}")
        print(f"Total pendente: R$ {total_pendente:.2f}")
        print(f"Total vencido: R$ {total_vencido:.2f}")
        print(f"Taxa de recebimento: {taxa_recebimento:.2f}%")

        print("====================================")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

# ==========================================
# HISTÓRICO FINANCEIRO DO CLIENTE
# ==========================================

def consultar_historico_financeiro():
    """Consulta o histórico financeiro individual de um cliente."""

    print("\n===== HISTÓRICO FINANCEIRO DO CLIENTE =====")
    print("Digite 0 para voltar ao menu.")

    cpf = validar_cpf(
    solicitar_input("\nDigite o CPF do cliente: ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT
            c.id_cliente,
            c.nome,
            c.cpf,
            m.referencia,
            m.vencimento,
            m.valor,
            p.data_pagamento,
            p.valor_pago,
            p.forma_pagamento,

            CASE
                WHEN p.id_pagamento IS NOT NULL
                    THEN 'Pago'

                WHEN m.vencimento < CURRENT_DATE
                    THEN 'Vencido'

                ELSE 'Pendente'
            END AS situacao

        FROM clientes AS c

        INNER JOIN mensalidades AS m
            ON c.id_cliente = m.id_cliente

        LEFT JOIN pagamentos AS p
            ON m.id_mensalidade = p.id_mensalidade

        WHERE REPLACE(
            REPLACE(
                REPLACE(c.cpf, '.', ''),
                '-', ''
            ),
            ' ',
            ''
        ) = %s

        ORDER BY m.referencia;
        """

        cursor.execute(consulta, (cpf,))
        historico = cursor.fetchall()

        if not historico:
            print("\nNenhum histórico financeiro encontrado.")
            return

        cliente = historico[0]

        total_mensalidades = sum(
            mensalidade["valor"]
            for mensalidade in historico
        )

        total_pago = sum(
            (
                mensalidade["valor_pago"]
                for mensalidade in historico
                if mensalidade["valor_pago"] is not None
            ),
            0
        )

        total_em_aberto = total_mensalidades - total_pago

        print("\n====================================")
        print("       HISTÓRICO FINANCEIRO")
        print("====================================")

        print("Cliente:", cliente["nome"])
        print("CPF:", cliente["cpf"])

        for mensalidade in historico:

            print("\n------------------------------------")
            print("Referência:", mensalidade["referencia"])
            print("Vencimento:", mensalidade["vencimento"])
            print("Valor: R$", mensalidade["valor"])
            print("Situação:", mensalidade["situacao"])

            if mensalidade["situacao"] == "Pago":
                print("Data do pagamento:", mensalidade["data_pagamento"])
                print("Valor pago: R$", mensalidade["valor_pago"])
                print("Forma de pagamento:", mensalidade["forma_pagamento"])

        print("\n====================================")
        print("       RESUMO FINANCEIRO")
        print("====================================")

        print("Total de mensalidades:", len(historico))
        print(f"Total previsto: R$ {total_mensalidades:.2f}")
        print(f"Total pago: R$ {total_pago:.2f}")
        print(f"Total em aberto: R$ {total_em_aberto:.2f}")

        print("====================================")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

# ==========================================
# EXCLUIR MENSALIDADE NÃO PAGA
# ==========================================

def excluir_mensalidade():
    """Exclui uma mensalidade sem pagamento registrado."""

    print("\n===== EXCLUIR MENSALIDADE =====")
    print("Somente mensalidades não pagas podem ser excluídas.")
    print("Digite 0 para voltar ao menu.")

    cpf = validar_cpf(
    solicitar_input("\nDigite o CPF do cliente: ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        # 1. Buscar mensalidades sem pagamento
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

        WHERE REPLACE(
            REPLACE(
                REPLACE(c.cpf, '.', ''),
                '-', ''
            ),
            ' ',
            ''
        ) = %s

        AND p.id_pagamento IS NULL

        ORDER BY m.referencia;
        """

        cursor.execute(consulta, (cpf,))
        mensalidades = cursor.fetchall()

        if not mensalidades:
            print("\nNenhuma mensalidade disponível para exclusão.")
            return

        # 2. Exibir mensalidades disponíveis
        print("\nMensalidades disponíveis para exclusão:")

        for i, mensalidade in enumerate(mensalidades, start=1):
            print(f"\n{i} - Referência: {mensalidade['referencia']}")
            print("Vencimento:", mensalidade["vencimento"])
            print("Valor: R$", mensalidade["valor"])

        # 3. Selecionar mensalidade
        opcao = solicitar_input(
            "\nEscolha a mensalidade que deseja excluir: "
        )

        if not opcao.isdigit():
            print("\nOpção inválida.")
            return

        opcao = int(opcao)

        if not 1 <= opcao <= len(mensalidades):
            print("\nOpção inválida.")
            return

        mensalidade = mensalidades[opcao - 1]

        # 4. Confirmar exclusão
        print("\n===== CONFIRMAR EXCLUSÃO =====")
        print("Cliente:", mensalidade["nome"])
        print("Referência:", mensalidade["referencia"])
        print("Vencimento:", mensalidade["vencimento"])
        print("Valor: R$", mensalidade["valor"])

        confirmacao = solicitar_input(
            "\nDeseja realmente excluir esta mensalidade? (S/N): "
        ).strip().upper()

        if confirmacao != "S":
            print("\nExclusão cancelada.")
            return

        # 5. Excluir somente se continuar sem pagamento
        consulta = """
        DELETE FROM mensalidades
        WHERE id_mensalidade = %s

        AND NOT EXISTS (
            SELECT 1
            FROM pagamentos
            WHERE pagamentos.id_mensalidade =
                  mensalidades.id_mensalidade
        );
        """

        cursor.execute(
            consulta,
            (mensalidade["id_mensalidade"],)
        )

        if cursor.rowcount == 0:
            conexao.rollback()
            print("\nA mensalidade não foi excluída.")
            print("Ela pode ter recebido um pagamento ou não existir mais.")
            return

        conexao.commit()

        print("\nMensalidade excluída com sucesso!")

    except Exception:
        if conexao is not None:
            conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()
