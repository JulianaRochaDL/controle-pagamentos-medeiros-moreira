
import sys
from pathlib import Path

# Localiza a pasta principal do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from datetime import datetime, date
from conexao import conectar


class RegistrarPagamento(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.mensalidades = []

        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Registrar Pagamento",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 20))

        # CPF do cliente
        ctk.CTkLabel(
            self,
            text="CPF do cliente:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(5, 5))

        area_cpf = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        area_cpf.pack(fill="x", pady=(0, 15))

        self.cpf = ctk.CTkEntry(
            area_cpf,
            placeholder_text="Digite o CPF do cliente",
            height=38
        )
        self.cpf.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ctk.CTkButton(
            area_cpf,
            text="Buscar mensalidades",
            width=160,
            height=38,
            command=self.buscar_mensalidades
        ).pack(side="left")

        # Dados do cliente
        self.nome_cliente = ctk.CTkLabel(
            self,
            text="Cliente: não selecionado",
            font=("Arial", 15, "bold")
        )
        self.nome_cliente.pack(anchor="w", pady=10)

        # Seleção da mensalidade
        ctk.CTkLabel(
            self,
            text="Mensalidade disponível:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(10, 5))

        self.selecao_mensalidade = ctk.CTkComboBox(
            self,
            values=["Busque um cliente primeiro"],
            height=38,
            command=self.exibir_detalhes
        )
        self.selecao_mensalidade.pack(fill="x")
        self.selecao_mensalidade.set("Busque um cliente primeiro")

        # Detalhes da mensalidade
        self.detalhes = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 14),
            justify="left"
        )
        self.detalhes.pack(anchor="w", pady=15)

        # Data do pagamento
        ctk.CTkLabel(
            self,
            text="Data do pagamento (AAAA-MM-DD):",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(10, 5))

        self.data_pagamento = ctk.CTkEntry(
            self,
            placeholder_text="Ex.: 2026-11-18",
            height=38
        )
        self.data_pagamento.pack(fill="x")

        self.data_pagamento.insert(
            0,
            date.today().strftime("%Y-%m-%d")
        )

        # Forma de pagamento
        ctk.CTkLabel(
            self,
            text="Forma de pagamento:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(15, 5))

        self.forma_pagamento = ctk.CTkComboBox(
            self,
            values=["PIX", "Dinheiro", "Transferência"],
            height=38
        )
        self.forma_pagamento.pack(fill="x")
        self.forma_pagamento.set("PIX")

        # Botão de confirmação
        ctk.CTkButton(
            self,
            text="Registrar pagamento",
            height=45,
            font=("Arial", 15, "bold"),
            command=self.registrar
        ).pack(fill="x", pady=25)

    def buscar_mensalidades(self):

        cpf = self.cpf.get().strip()

        # Remove pontos, traços e espaços
        cpf = (
            cpf.replace(".", "")
               .replace("-", "")
               .replace(" ", "")
        )

        if not cpf.isdigit() or len(cpf) != 11:
            messagebox.showwarning(
                "CPF inválido",
                "Digite um CPF válido com 11 números."
            )
            return

        conexao = None
        cursor = None

        try:

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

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
            self.mensalidades = cursor.fetchall()

            if not self.mensalidades:

                self.nome_cliente.configure(
                    text="Cliente: nenhuma mensalidade encontrada"
                )

                self.selecao_mensalidade.configure(
                    values=["Nenhuma mensalidade disponível"]
                )
                self.selecao_mensalidade.set(
                    "Nenhuma mensalidade disponível"
                )

                self.detalhes.configure(text="")

                messagebox.showinfo(
                    "Consulta",
                    "Nenhuma mensalidade pendente encontrada para esse CPF."
                )

                return

            nome = self.mensalidades[0]["nome"]

            self.nome_cliente.configure(
                text=f"Cliente: {nome}"
            )

            opcoes = []

            for mensalidade in self.mensalidades:

                referencia = mensalidade["referencia"].strftime("%m/%Y")

                opcao = (
                    f"{referencia} | "
                    f"R$ {mensalidade['valor']:.2f} | "
                    f"Vencimento: {mensalidade['vencimento']}"
                )

                opcoes.append(opcao)

            self.selecao_mensalidade.configure(
                values=opcoes
            )

            self.selecao_mensalidade.set(opcoes[0])

            self.exibir_detalhes(opcoes[0])

        except mysql.connector.Error as erro:

            messagebox.showerror(
                "Erro no banco de dados",
                str(erro)
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    def exibir_detalhes(self, opcao):

        if not self.mensalidades:
            return

        opcoes = self.selecao_mensalidade.cget("values")

        if opcao not in opcoes:
            return

        indice = opcoes.index(opcao)

        mensalidade = self.mensalidades[indice]

        self.detalhes.configure(
            text=(
                f"Referência: "
                f"{mensalidade['referencia'].strftime('%m/%Y')}\n"
                f"Vencimento: {mensalidade['vencimento']}\n"
                f"Valor a receber: R$ {mensalidade['valor']:.2f}"
            )
        )

    def registrar(self):

        if not self.mensalidades:
            messagebox.showwarning(
                "Atenção",
                "Primeiro busque um cliente e selecione uma mensalidade."
            )
            return

        opcoes = self.selecao_mensalidade.cget("values")
        opcao_selecionada = self.selecao_mensalidade.get()

        if opcao_selecionada not in opcoes:
            messagebox.showwarning(
                "Atenção",
                "Selecione uma mensalidade válida."
            )
            return

        indice = opcoes.index(opcao_selecionada)
        mensalidade = self.mensalidades[indice]

        # Validação da data
        try:

            data = datetime.strptime(
                self.data_pagamento.get().strip(),
                "%Y-%m-%d"
            ).date()

        except ValueError:

            messagebox.showwarning(
                "Data inválida",
                "Utilize o formato AAAA-MM-DD."
            )
            return

        if data > date.today():

            messagebox.showwarning(
                "Data inválida",
                "A data do pagamento não pode ser futura."
            )
            return

        # Validação da forma de pagamento
        forma = self.forma_pagamento.get()

        formas_validas = [
            "PIX",
            "Dinheiro",
            "Transferência"
        ]

        if forma not in formas_validas:

            messagebox.showwarning(
                "Forma inválida",
                "Selecione uma forma de pagamento válida."
            )
            return

        # Confirmação
        confirmar = messagebox.askyesno(
            "Confirmar pagamento",
            (
                f"Cliente: {mensalidade['nome']}\n"
                f"Referência: {mensalidade['referencia'].strftime('%m/%Y')}\n"
                f"Valor: R$ {mensalidade['valor']:.2f}\n"
                f"Data: {data.strftime('%d/%m/%Y')}\n"
                f"Forma: {forma}\n\n"
                "Confirma o registro do pagamento?"
            )
        )

        if not confirmar:
            return

        conexao = None
        cursor = None

        try:

            conexao = conectar()
            cursor = conexao.cursor()

            consulta = """
                INSERT INTO pagamentos (
                    id_mensalidade,
                    data_pagamento,
                    valor_pago,
                    forma_pagamento
                )
                VALUES (%s, %s, %s, %s);
            """

            dados = (
                mensalidade["id_mensalidade"],
                data,
                mensalidade["valor"],
                forma
            )

            cursor.execute(consulta, dados)

            conexao.commit()

            messagebox.showinfo(
                "Sucesso",
                (
                    "Pagamento registrado com sucesso!\n\n"
                    f"Cliente: {mensalidade['nome']}\n"
                    f"Valor recebido: R$ {mensalidade['valor']:.2f}"
                )
            )

            # Atualiza a lista após o pagamento
            self.buscar_mensalidades()

        except mysql.connector.Error as erro:

            if conexao is not None:
                conexao.rollback()

            messagebox.showerror(
                "Erro ao registrar pagamento",
                str(erro)
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()


# Execução independente para teste
if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Registrar pagamento")
    app.geometry("750x700")

    tela = RegistrarPagamento(app)
    tela.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=20
    )

    app.mainloop()
