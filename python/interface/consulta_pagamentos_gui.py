import sys
from pathlib import Path

PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from datetime import datetime, date
from conexao import conectar


class ConsultaPagamentos(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="transparent",
            scrollbar_button_color="#2C405B",
            scrollbar_button_hover_color="#3478C5"
        )

        self.criar_tela()

    def criar_tela(self):

        FUNDO_CARD = "#1C2B40"
        BORDA = "#2C405B"
        TEXTO = "#F1F5F9"
        SECUNDARIO = "#A9B8CC"
        AZUL = "#3478C5"
        AZUL_HOVER = "#438DDC"

        titulo = ctk.CTkLabel(
            self,
            text="Consulta de Pagamentos",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        )
        titulo.pack(anchor="w", pady=(10, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Consulte os recebimentos realizados em determinado período",
            font=("Arial", 13),
            text_color=SECUNDARIO
        )
        subtitulo.pack(anchor="w", pady=(0, 20))

        # Card de filtros
        card_filtros = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDA
        )
        card_filtros.pack(fill="x", pady=10)

        ctk.CTkLabel(
            card_filtros,
            text="Filtrar pagamentos por período",
            font=("Arial", 15, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=(15, 10))

        filtros = ctk.CTkFrame(
            card_filtros,
            fg_color="transparent"
        )
        filtros.pack(fill="x", padx=15, pady=(0, 15))

        filtros.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            filtros,
            text="Data inicial (AAAA-MM-DD):",
            text_color=SECUNDARIO
        ).grid(row=0, column=0, sticky="w", padx=5)

        ctk.CTkLabel(
            filtros,
            text="Data final (AAAA-MM-DD):",
            text_color=SECUNDARIO
        ).grid(row=0, column=1, sticky="w", padx=5)

        self.data_inicial = ctk.CTkEntry(
            filtros,
            placeholder_text="2026-11-01",
            height=40,
            fg_color="#293F5D",
            border_color=BORDA,
            text_color=TEXTO
        )
        self.data_inicial.grid(
            row=1, column=0,
            sticky="ew",
            padx=5, pady=7
        )

        self.data_final = ctk.CTkEntry(
            filtros,
            placeholder_text="2026-11-30",
            height=40,
            fg_color="#293F5D",
            border_color=BORDA,
            text_color=TEXTO
        )
        self.data_final.grid(
            row=1, column=1,
            sticky="ew",
            padx=5, pady=7
        )

        botoes = ctk.CTkFrame(
            filtros,
            fg_color="transparent"
        )
        botoes.grid(
            row=2, column=0,
            columnspan=2,
            sticky="w",
            padx=5,
            pady=(8, 0)
        )

        ctk.CTkButton(
            botoes,
            text="Consultar",
            width=130,
            height=38,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            command=self.consultar
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            botoes,
            text="Limpar",
            width=100,
            height=38,
            fg_color="#405570",
            hover_color="#526A87",
            command=self.limpar
        ).pack(side="left")

        # Card de resumo financeiro
        card_resumo = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDA
        )
        card_resumo.pack(fill="x", pady=10)

        ctk.CTkLabel(
            card_resumo,
            text="Resumo dos recebimentos",
            font=("Arial", 15, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=(15, 5))

        self.resumo = ctk.CTkLabel(
            card_resumo,
            text="Informe o período para consultar os pagamentos.",
            font=("Arial", 13),
            text_color=SECUNDARIO
        )
        self.resumo.pack(anchor="w", padx=18, pady=(5, 15))

        
        # Card do título dos resultados
        card_titulo = ctk.CTkFrame(
            self,
            fg_color=FUNDO_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDA
        )
        card_titulo.pack(fill="x", pady=(10, 5))

        ctk.CTkLabel(
            card_titulo,
            text="Pagamentos encontrados",
            font=("Arial", 15, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=15)

        # Área rolável dos resultados
        self.resultados = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#293F5D",
            scrollbar_button_hover_color=AZUL
        )
        self.resultados.configure(height=350)

        self.resultados.pack(
            fill="x",
            expand=False,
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
                    fg_color="#1C2B40",
                    corner_radius=10,
                    border_width=1,
                    border_color="#2C405B"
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
                    font=("Arial", 13),
                    text_color="#F1F5F9"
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

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.configure(fg_color="#111827")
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
