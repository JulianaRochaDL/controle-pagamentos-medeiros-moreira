
import sys
from pathlib import Path

PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from datetime import datetime, date
from conexao import conectar


class ConsultaPagamentos(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Consulta de Pagamentos",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 20))

        # Filtros de período
        filtros = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        filtros.pack(fill="x", pady=10)

        ctk.CTkLabel(
            filtros,
            text="Data inicial (AAAA-MM-DD):"
        ).grid(row=0, column=0, sticky="w", padx=5)

        ctk.CTkLabel(
            filtros,
            text="Data final (AAAA-MM-DD):"
        ).grid(row=0, column=1, sticky="w", padx=5)

        self.data_inicial = ctk.CTkEntry(
            filtros,
            placeholder_text="2026-11-01",
            width=180,
            height=38
        )
        self.data_inicial.grid(
            row=1,
            column=0,
            padx=5,
            pady=5
        )

        self.data_final = ctk.CTkEntry(
            filtros,
            placeholder_text="2026-11-30",
            width=180,
            height=38
        )
        self.data_final.grid(
            row=1,
            column=1,
            padx=5,
            pady=5
        )

        ctk.CTkButton(
            filtros,
            text="Consultar",
            width=120,
            height=38,
            command=self.consultar
        ).grid(
            row=1,
            column=2,
            padx=10,
            pady=5
        )

        ctk.CTkButton(
            filtros,
            text="Limpar",
            width=100,
            height=38,
            fg_color="gray",
            hover_color="#555555",
            command=self.limpar
        ).grid(
            row=1,
            column=3,
            padx=5,
            pady=5
        )

        # Resumo financeiro
        self.resumo = ctk.CTkLabel(
            self,
            text="Informe o período para consultar os pagamentos.",
            font=("Arial", 14, "bold")
        )
        self.resumo.pack(anchor="w", pady=15)

        # Área dos resultados
        self.resultados = ctk.CTkScrollableFrame(
            self,
            label_text="Pagamentos encontrados"
        )
        self.resultados.pack(
            fill="both",
            expand=True,
            pady=10
        )

    def consultar(self):

        # Limpa resultados anteriores
        for widget in self.resultados.winfo_children():
            widget.destroy()

        # Validação das datas
        try:

            data_inicial = datetime.strptime(
                self.data_inicial.get().strip(),
                "%Y-%m-%d"
            ).date()

            data_final = datetime.strptime(
                self.data_final.get().strip(),
                "%Y-%m-%d"
            ).date()

        except ValueError:

            messagebox.showwarning(
                "Datas inválidas",
                "Informe as datas no formato AAAA-MM-DD."
            )
            return

        if data_inicial > data_final:

            messagebox.showwarning(
                "Período inválido",
                "A data inicial não pode ser posterior à data final."
            )
            return

        if data_final > date.today():

            messagebox.showwarning(
                "Período inválido",
                "A data final não pode ser futura."
            )
            return

        conexao = None
        cursor = None

        try:

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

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

                self.resumo.configure(
                    text="Nenhum pagamento encontrado nesse período."
                )

                ctk.CTkLabel(
                    self.resultados,
                    text="Não existem pagamentos para o período informado."
                ).pack(pady=20)

                return

            # Cálculo do resumo
            quantidade = len(pagamentos)

            total_recebido = sum(
                pagamento["valor_pago"]
                for pagamento in pagamentos
            )

            self.resumo.configure(
                text=(
                    f"Quantidade de pagamentos: {quantidade}    |    "
                    f"Total recebido: R$ {total_recebido:.2f}"
                )
            )

            # Exibição dos pagamentos
            for pagamento in pagamentos:

                card = ctk.CTkFrame(
                    self.resultados,
                    corner_radius=10
                )
                card.pack(
                    fill="x",
                    padx=8,
                    pady=6
                )

                texto = (
                    f"Cliente: {pagamento['nome']}\n"
                    f"CPF: {pagamento['cpf']}\n"
                    f"Referência: "
                    f"{pagamento['referencia'].strftime('%m/%Y')}\n"
                    f"Data do pagamento: "
                    f"{pagamento['data_pagamento'].strftime('%d/%m/%Y')}\n"
                    f"Valor recebido: R$ {pagamento['valor_pago']:.2f}\n"
                    f"Forma de pagamento: "
                    f"{pagamento['forma_pagamento']}"
                )

                ctk.CTkLabel(
                    card,
                    text=texto,
                    justify="left",
                    anchor="w",
                    font=("Arial", 13)
                ).pack(
                    fill="x",
                    padx=15,
                    pady=12
                )

        except mysql.connector.Error as erro:

            messagebox.showerror(
                "Erro no banco de dados",
                str(erro)
            )

        except Exception as erro:

            messagebox.showerror(
                "Erro inesperado",
                str(erro)
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    def limpar(self):

        self.data_inicial.delete(0, "end")
        self.data_final.delete(0, "end")

        self.resumo.configure(
            text="Informe o período para consultar os pagamentos."
        )

        for widget in self.resultados.winfo_children():
            widget.destroy()


# Execução independente para teste
if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Consulta de pagamentos")
    app.geometry("1100x700")

    tela = ConsultaPagamentos(app)
    tela.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=20
    )

    app.mainloop()
