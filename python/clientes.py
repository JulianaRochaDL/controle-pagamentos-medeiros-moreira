from conexao import conectar
from entrada import solicitar_input
from datetime import datetime
from decimal import Decimal, InvalidOperation

# ==========================================
# FUNÇÕES AUXILIARES DE VALIDAÇÃO
# ==========================================

def normalizar_cpf(cpf):
    """Remove pontos, traços e espaços do CPF."""

    cpf = cpf.strip()

    caracteres_permitidos = "0123456789.- "

    if not cpf or any(
        caractere not in caracteres_permitidos
        for caractere in cpf
    ):
        raise ValueError(
            "CPF inválido. Informe somente números, pontos e hífen."
        )

    return "".join(
        caractere for caractere in cpf
        if caractere.isdigit()
    )

def validar_cpf(cpf):
    """Valida os 11 dígitos e os dígitos verificadores do CPF."""

    cpf = normalizar_cpf(cpf)

    if len(cpf) != 11:
        raise ValueError(
            "O CPF deve conter exatamente 11 números."
        )

    # Rejeitar CPFs com todos os números iguais
    if cpf == cpf[0] * 11:
        raise ValueError("CPF inválido.")

    # Calcular o primeiro dígito verificador
    soma = sum(
        int(cpf[i]) * (10 - i)
        for i in range(9)
    )

    resto = (soma * 10) % 11
    primeiro_digito = 0 if resto == 10 else resto

    if primeiro_digito != int(cpf[9]):
        raise ValueError("CPF inválido.")

    # Calcular o segundo dígito verificador
    soma = sum(
        int(cpf[i]) * (11 - i)
        for i in range(10)
    )

    resto = (soma * 10) % 11
    segundo_digito = 0 if resto == 10 else resto

    if segundo_digito != int(cpf[10]):
        raise ValueError("CPF inválido.")

    return cpf

def cpf_existente(cursor, cpf, id_excluir=None):
    """Verifica se o CPF já está cadastrado."""

    consulta = """
    SELECT id_cliente, nome
    FROM clientes
    WHERE REPLACE(REPLACE(REPLACE(cpf, '.', ''), '-', ''), ' ', '') = %s
    """

    parametros = [cpf]

    if id_excluir is not None:
        consulta += " AND id_cliente <> %s"
        parametros.append(id_excluir)

    consulta += ";"

    cursor.execute(consulta, tuple(parametros))

    return cursor.fetchone()

def validar_nome(nome):
    """Impede o cadastro de nome vazio."""

    nome = nome.strip()

    if not nome:
        raise ValueError("O nome não pode ficar vazio.")

    return nome


def validar_telefone(telefone):
    """Valida o número de telefone informado."""

    telefone = telefone.strip()

    # Permitir somente números e caracteres de formatação
    caracteres_permitidos = "0123456789 ()-"

    if not telefone or any(
        caractere not in caracteres_permitidos
        for caractere in telefone
    ):
        raise ValueError(
            "Telefone inválido. Informe somente números, "
            "parênteses, espaços e hífen."
        )

    # Remover caracteres de formatação
    numeros = "".join(
        caractere for caractere in telefone
        if caractere.isdigit()
    )

    if len(numeros) not in (10, 11):
        raise ValueError(
            "O telefone deve conter 10 ou 11 números, "
            "incluindo o DDD."
        )

    return numeros

def validar_data(data):
    """Valida a data no formato AAAA-MM-DD."""

    data = data.strip()

    try:
        data_convertida = datetime.strptime(
            data, "%Y-%m-%d"
        )

    except ValueError:
        raise ValueError(
            "Data inválida. Utilize o formato AAAA-MM-DD."
        )

    # Impedir datas futuras
    if data_convertida.date() > datetime.today().date():
        raise ValueError(
            "A data de entrada não pode ser futura."
        )

    return data_convertida.strftime("%Y-%m-%d")

def validar_valor(valor):
    """Valida o valor mensal informado."""

    try:
        valor = Decimal(valor.strip().replace(",", "."))

    except InvalidOperation:
        raise ValueError(
            "Valor inválido. Informe um valor numérico."
        )

    if not valor.is_finite():
        raise ValueError("Informe um valor válido.")

    if valor != valor.quantize(Decimal("0.01")):
        raise ValueError(
        "O valor deve conter no máximo duas casas decimais."
        )

    if valor <= 0:
        raise ValueError(
            "O valor mensal deve ser maior que zero."
        )

    return valor

def validar_dia(dia):
    """Valida o dia de vencimento da mensalidade."""

    try:
        dia = int(dia.strip())

    except ValueError:
        raise ValueError(
            "Dia inválido. Informe um número inteiro entre 1 e 31."
        )

    if dia < 1 or dia > 31:
        raise ValueError(
            "O dia de vencimento deve estar entre 1 e 31."
        )

    return dia

def validar_status(status):
    """Valida o status do cliente."""

    status = status.strip().capitalize()

    if status not in ("Ativo", "Inativo"):
        raise ValueError(
            "Status inválido. Informe 'Ativo' ou 'Inativo'."
        )

    return status

# ==========================================
# CONSULTAR CLIENTE
# ==========================================

def consultar_cliente():
    """Consulta um cliente pelo CPF."""

    cpf = validar_cpf(
        solicitar_input("\nDigite o CPF do cliente (0 para voltar): ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT *
        FROM clientes
        WHERE REPLACE(REPLACE(REPLACE(cpf, '.', ''), '-', ''), ' ', '') = %s;
        """

        cursor.execute(consulta, (cpf,))
        cliente = cursor.fetchone()

        if cliente:
            print("\nCliente encontrado!")
            print("ID:", cliente["id_cliente"])
            print("Nome:", cliente["nome"])
            print("CPF:", cliente["cpf"])
            print("Telefone:", cliente["telefone"])
            print("Valor mensal:", cliente["valor_mensal"])
            print("Dia do vencimento:", cliente["dia_vencimento"])
            print("Status:", cliente["status_cliente"])

        else:
            print("\nCliente não encontrado.")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()


# ==========================================
# CADASTRAR CLIENTE
# ==========================================

def cadastrar_cliente():
    """Cadastra um novo cliente."""

    print("\n--- CADASTRO DE CLIENTE ---")
    print("Digite 0 em qualquer campo para cancelar.")

    nome = validar_nome(
        solicitar_input("\nNome: ")
    )

    cpf = validar_cpf(
        solicitar_input("CPF: ")
    )

    telefone = validar_telefone(
        solicitar_input("Telefone: ")
    )

    data_entrada = validar_data(
        solicitar_input("Data de entrada (AAAA-MM-DD): ")
    )

    valor_mensal = validar_valor(
        solicitar_input("Valor mensal: R$ ")
    )

    dia_vencimento = validar_dia(
        solicitar_input("Dia do vencimento: ")
    )

    status_cliente = validar_status(
        solicitar_input("Status (Ativo/Inativo): ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        cliente_existente = cpf_existente(cursor, cpf)

        if cliente_existente:
            print("\nEste cliente já está cadastrado!")
            print("Nome:", cliente_existente["nome"])
            return

        consulta = """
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

        dados_cliente = (
            nome,
            cpf,
            telefone,
            data_entrada,
            valor_mensal,
            dia_vencimento,
            status_cliente
        )

        cursor.execute(consulta, dados_cliente)
        conexao.commit()

        print("\nCliente cadastrado com sucesso!")
        print("ID do novo cliente:", cursor.lastrowid)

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
# ALTERAR CLIENTE
# ==========================================

def alterar_cliente():
    """Altera os dados de um cliente."""

    cpf = validar_cpf(
        solicitar_input("\nDigite o CPF do cliente (0 para voltar): ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        consulta = """
        SELECT *
        FROM clientes
        WHERE REPLACE(REPLACE(REPLACE(cpf, '.', ''), '-', ''), ' ', '') = %s;
        """

        cursor.execute(consulta, (cpf,))
        cliente = cursor.fetchone()

        if not cliente:
            print("\nCliente não encontrado.")
            return

        print("\nCliente encontrado!")
        print("Nome:", cliente["nome"])
        print("CPF:", cliente["cpf"])
        print("Telefone:", cliente["telefone"])
        print("Valor mensal:", cliente["valor_mensal"])
        print("Dia do vencimento:", cliente["dia_vencimento"])
        print("Status:", cliente["status_cliente"])

        print("\nQual informação deseja alterar?")
        print("1 - Nome")
        print("2 - CPF")
        print("3 - Telefone")
        print("4 - Valor mensal")
        print("5 - Dia do vencimento")
        print("6 - Status")
        print("0 - Voltar ao menu")

        opcao = solicitar_input("\nEscolha uma opção: ")

        campos = {
            "1": "nome",
            "2": "cpf",
            "3": "telefone",
            "4": "valor_mensal",
            "5": "dia_vencimento",
            "6": "status_cliente"
        }

        if opcao not in campos:
            print("\nOpção inválida.")
            return

        campo = campos[opcao]

        novo_valor = solicitar_input("\nDigite o novo valor: ")

        if campo == "nome":
            novo_valor = validar_nome(novo_valor)

        elif campo == "cpf":
            novo_valor = validar_cpf(novo_valor)

            duplicado = cpf_existente(
                cursor,
                novo_valor,
                cliente["id_cliente"]
            )

            if duplicado:
                print("\nEste CPF já pertence a outro cliente.")
                return

        elif campo == "telefone":
            novo_valor = validar_telefone(novo_valor)

        elif campo == "valor_mensal":
            novo_valor = validar_valor(novo_valor)

        elif campo == "dia_vencimento":
            novo_valor = validar_dia(novo_valor)

        elif campo == "status_cliente":
            novo_valor = validar_status(novo_valor)

        consulta = f"""
        UPDATE clientes
        SET {campo} = %s
        WHERE id_cliente = %s;
        """

        cursor.execute(
            consulta,
            (novo_valor, cliente["id_cliente"])
        )

        conexao.commit()

        print("\nCliente atualizado com sucesso!")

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
# INATIVAR E REATIVAR CLIENTE
# ==========================================

def alterar_status_cliente():
    """Permite inativar ou reativar um cliente."""

    print("\n===== INATIVAR / REATIVAR CLIENTE =====")
    print("Digite 0 para voltar ao menu.")

    cpf = validar_cpf(
    solicitar_input("\nDigite o CPF do cliente: ")
    )

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        # 1. Buscar cliente pelo CPF
        consulta = """
        SELECT
            id_cliente,
            nome,
            cpf,
            telefone,
            status_cliente
        FROM clientes
        WHERE REPLACE(
            REPLACE(
                REPLACE(cpf, '.', ''),
                '-', ''
            ),
            ' ',
            ''
        ) = %s;
        """

        cursor.execute(consulta, (cpf,))
        cliente = cursor.fetchone()

        if not cliente:
            print("\nCliente não encontrado.")
            return

        # 2. Exibir dados do cliente
        print("\n===== DADOS DO CLIENTE =====")
        print("Nome:", cliente["nome"])
        print("CPF:", cliente["cpf"])
        print("Telefone:", cliente["telefone"])
        print("Status atual:", cliente["status_cliente"])

        # 3. Verificar o status atual
        if cliente["status_cliente"] == "Ativo":
            novo_status = "Inativo"
            acao = "inativar"
        else:
            novo_status = "Ativo"
            acao = "reativar"

        print(f"\nDeseja {acao} este cliente?")

        confirmacao = solicitar_input(
            "\nDigite S para confirmar ou N para cancelar: "
        ).strip().upper()

        if confirmacao != "S":
            print("\nOperação cancelada.")
            return

        # 4. Atualizar status
        consulta = """
        UPDATE clientes
        SET status_cliente = %s
        WHERE id_cliente = %s;
        """

        cursor.execute(
            consulta,
            (novo_status, cliente["id_cliente"])
        )

        conexao.commit()

        print(f"\nCliente {novo_status.lower()} com sucesso!")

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
# CONSULTAR CLIENTES POR STATUS
# ==========================================

def consultar_clientes_por_status():
    """Consulta clientes ativos, inativos ou todos."""

    print("\n===== CONSULTAR CLIENTES POR STATUS =====")
    print("1 - Clientes ativos")
    print("2 - Clientes inativos")
    print("3 - Todos os clientes")
    print("0 - Voltar ao menu")

    opcao = solicitar_input("\nEscolha uma opção: ")

    if opcao == "0":
        print("\nConsulta cancelada.")
        return

    if opcao not in ("1", "2", "3"):
        print("\nOpção inválida.")
        return

    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)
        # Definir o filtro da consulta
        if opcao == "1":
            consulta = """
            SELECT
                id_cliente,
                nome,
                cpf,
                telefone,
                data_entrada,
                status_cliente
            FROM clientes
            WHERE status_cliente = %s
            ORDER BY nome;
            """
            cursor.execute(consulta, ("Ativo",))

        elif opcao == "2":
            consulta = """
            SELECT
                id_cliente,
                nome,
                cpf,
                telefone,
                data_entrada,
                status_cliente
            FROM clientes
            WHERE status_cliente = %s
            ORDER BY nome;
            """
            cursor.execute(consulta, ("Inativo",))

        else:
            consulta = """
            SELECT
                id_cliente,
                nome,
                cpf,
                telefone,
                data_entrada,
                status_cliente
            FROM clientes
            ORDER BY nome;
            """
            cursor.execute(consulta)

        clientes = cursor.fetchall()

        if not clientes:
            print("\nNenhum cliente encontrado.")
            return

        # Exibir os clientes
        print("\n===== RESULTADO DA CONSULTA =====")

        for cliente in clientes:
            print("\n------------------------------------")
            print("ID:", cliente["id_cliente"])
            print("Nome:", cliente["nome"])
            print("CPF:", cliente["cpf"])
            print("Telefone:", cliente["telefone"])
            print("Data de entrada:", cliente["data_entrada"])
            print("Status:", cliente["status_cliente"])

        # Calcular quantidades por status
        total_ativos = sum(
            1 for cliente in clientes
            if cliente["status_cliente"] == "Ativo"
        )

        total_inativos = sum(
            1 for cliente in clientes
            if cliente["status_cliente"] == "Inativo"
        )

        print("\n====================================")
        print("       RESUMO DE CLIENTES")
        print("====================================")
        print("Total de clientes:", len(clientes))
        print("Clientes ativos:", total_ativos)
        print("Clientes inativos:", total_inativos)
        print("====================================")

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()
