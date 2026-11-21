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

        FUNDO_CARTAO = "#1C2B40"
        BORDA = "#2C405B"
        TEXTO = "#F1F5F9"
        SECUNDARIO = "#A9B8CC"
        CAMPO = "#263B59"
        AZUL = "#3478C5"
        AZUL_HOVER = "#438DDC"

        # Cabeçalho
        titulo = ctk.CTkLabel(
            self,
            text="Registrar Pagamento",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        )
        titulo.pack(anchor="w", pady=(10, 5))

        descricao = ctk.CTkLabel(
            self,
            text="Consulte as mensalidades pendentes e registre os pagamentos recebidos",
            font=("Arial", 14),
            text_color=SECUNDARIO
        )
        descricao.pack(anchor="w", pady=(0, 20))

        # Cartão: localizar cliente
        cartao_busca = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARTAO,
            border_color=BORDA,
            border_width=1,
            corner_radius=12
        )
        cartao_busca.pack(fill="x", pady=10)

        ctk.CTkLabel(
            cartao_busca,
            text="Localizar cliente",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        area_cpf = ctk.CTkFrame(
            cartao_busca,
            fg_color="transparent"
        )
        area_cpf.pack(fill="x", padx=20, pady=(0, 20))

        self.cpf = ctk.CTkEntry(
            area_cpf,
            placeholder_text="Digite o CPF do cliente",
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO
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
            width=180,
            height=40,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            command=self.buscar_mensalidades
        ).pack(side="left")

        # Cartão: mensalidade
        cartao_mensalidade = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARTAO,
            border_color=BORDA,
            border_width=1,
            corner_radius=12
        )
        cartao_mensalidade.pack(fill="x", pady=10)

        ctk.CTkLabel(
            cartao_mensalidade,
            text="Mensalidade selecionada",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        self.nome_cliente = ctk.CTkLabel(
            cartao_mensalidade,
            text="Cliente: não selecionado",
            font=("Arial", 14, "bold"),
            text_color=SECUNDARIO
        )
        self.nome_cliente.pack(anchor="w", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            cartao_mensalidade,
            text="Mensalidade disponível:",
            font=("Arial", 13, "bold"),
            text_color=SECUNDARIO
        ).pack(anchor="w", padx=20, pady=(0, 5))

        self.selecao_mensalidade = ctk.CTkComboBox(
            cartao_mensalidade,
            values=["Busque um cliente primeiro"],
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            button_color=AZUL,
            button_hover_color=AZUL_HOVER,
            text_color=TEXTO,
            dropdown_fg_color=FUNDO_CARTAO,
            dropdown_hover_color=AZUL,
            dropdown_text_color=TEXTO,
            command=self.exibir_detalhes
        )
        self.selecao_mensalidade.pack(fill="x", padx=20)
        self.selecao_mensalidade.set("Busque um cliente primeiro")

        self.detalhes = ctk.CTkLabel(
            cartao_mensalidade,
            text="Os detalhes da mensalidade aparecerão aqui.",
            font=("Arial", 14),
            text_color=SECUNDARIO,
            justify="left",
            anchor="w"
        )
        self.detalhes.pack(
            fill="x",
            padx=20,
            pady=(15, 20)
        )

        # Cartão: dados do recebimento
        cartao_pagamento = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARTAO,
            border_color=BORDA,
            border_width=1,
            corner_radius=12
        )
        cartao_pagamento.pack(fill="x", pady=10)

        ctk.CTkLabel(
            cartao_pagamento,
            text="Dados do recebimento",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 15))

        ctk.CTkLabel(
            cartao_pagamento,
            text="Data do pagamento (AAAA-MM-DD)",
            font=("Arial", 13, "bold"),
            text_color=SECUNDARIO
        ).pack(anchor="w", padx=20, pady=(0, 5))

        self.data_pagamento = ctk.CTkEntry(
            cartao_pagamento,
            placeholder_text="Ex.: 2026-11-21",
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO
        )
        self.data_pagamento.pack(fill="x", padx=20)

        self.data_pagamento.insert(
            0,
            date.today().strftime("%Y-%m-%d")
        )

        ctk.CTkLabel(
            cartao_pagamento,
            text="Forma de pagamento",
            font=("Arial", 13, "bold"),
            text_color=SECUNDARIO
        ).pack(anchor="w", padx=20, pady=(15, 5))

        self.forma_pagamento = ctk.CTkComboBox(
            cartao_pagamento,
            values=["PIX", "Dinheiro", "Transferência"],
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            button_color=AZUL,
            button_hover_color=AZUL_HOVER,
            text_color=TEXTO,
            dropdown_fg_color=FUNDO_CARTAO,
            dropdown_hover_color=AZUL,
            dropdown_text_color=TEXTO
        )
        self.forma_pagamento.pack(fill="x", padx=20)
        self.forma_pagamento.set("PIX")

        ctk.CTkButton(
            cartao_pagamento,
            text="Registrar pagamento",
            height=45,
            font=("Arial", 15, "bold"),
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            command=self.registrar
        ).pack(fill="x", padx=20, pady=20)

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

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Registrar pagamento")
    app.geometry("1000x750")
    app.configure(fg_color="#111827")

    area_rolagem = ctk.CTkScrollableFrame(
        app,
        fg_color="#111827",
        scrollbar_button_color="#2C405B",
        scrollbar_button_hover_color="#3478C5"
    )
    area_rolagem.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    tela = RegistrarPagamento(area_rolagem)
    tela.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    app.mainloop()

