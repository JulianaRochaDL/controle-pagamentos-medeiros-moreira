
import sys
from pathlib import Path

PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar


class ConsultaInadimplentes(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()
        self.consultar()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Clientes Inadimplentes",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 5))

        descricao = ctk.CTkLabel(
            self,
            text="Clientes com mensalidades vencidas e ainda não pagas.",
            font=("Arial", 13)
        )
        descricao.pack(anchor="w", pady=(0, 15))

        # Área de busca
        busca = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        busca.pack(fill="x", pady=10)

        self.pesquisa = ctk.CTkEntry(
            busca,
            placeholder_text="Buscar por nome, CPF ou telefone...",
            height=38
        )
        self.pesquisa.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ctk.CTkButton(
            busca,
            text="Pesquisar",
            width=110,
            height=38,
            command=self.consultar
        ).pack(side="left")

        ctk.CTkButton(
            busca,
            text="Limpar",
            width=90,
            height=38,
            fg_color="gray",
            hover_color="#555555",
            command=self.limpar
        ).pack(side="left", padx=(10, 0))

        # Resumo geral
        self.resumo = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 14, "bold")
        )
        self.resumo.pack(anchor="w", pady=10)

        # Resultados
        self.resultados = ctk.CTkScrollableFrame(
            self,
            label_text="Relatório de inadimplência"
        )
        self.resultados.pack(
            fill="both",
            expand=True,
            pady=10
        )

        ctk.CTkButton(
            self,
            text="Atualizar consulta",
            height=40,
            command=self.consultar
        ).pack(fill="x", pady=10)

    def consultar(self):

        for widget in self.resultados.winfo_children():
            widget.destroy()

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

                clientes[id_cliente]["mensalidades"].append(
                    mensalidade
                )

                clientes[id_cliente]["total_devedor"] += (
                    mensalidade["valor"]
                )

            # Aplicar busca por nome, CPF ou telefone
            termo = self.pesquisa.get().strip().lower()

            if termo:

                clientes = {
                    id_cliente: cliente
                    for id_cliente, cliente in clientes.items()
                    if (
                        termo in cliente["nome"].lower()
                        or termo in cliente["cpf"].lower()
                        or termo in cliente["telefone"].lower()
                    )
                }

            if not clientes:

                self.resumo.configure(
                    text="Nenhum cliente inadimplente encontrado."
                )

                ctk.CTkLabel(
                    self.resultados,
                    text="Nenhum resultado para a pesquisa informada.",
                    font=("Arial", 14)
                ).pack(pady=25)

                return

            # Resumo geral dos resultados filtrados
            total_mensalidades = sum(
                len(cliente["mensalidades"])
                for cliente in clientes.values()
            )

            valor_total_devedor = sum(
                (
                    cliente["total_devedor"]
                    for cliente in clientes.values()
                ),
                0
            )

            self.resumo.configure(
                text=(
                    f"Clientes inadimplentes: {len(clientes)}   |   "
                    f"Mensalidades vencidas: {total_mensalidades}   |   "
                    f"Total em aberto: R$ {valor_total_devedor:.2f}"
                )
            )

            # Exibir clientes
            for cliente in clientes.values():

                card = ctk.CTkFrame(
                    self.resultados,
                    corner_radius=10
                )
                card.pack(
                    fill="x",
                    padx=8,
                    pady=8
                )

                dados = (
                    f"Cliente: {cliente['nome']}\n"
                    f"CPF: {cliente['cpf']}\n"
                    f"Telefone: {cliente['telefone']}"
                )

                ctk.CTkLabel(
                    card,
                    text=dados,
                    justify="left",
                    anchor="w",
                    font=("Arial", 14, "bold")
                ).pack(
                    fill="x",
                    padx=15,
                    pady=(15, 10)
                )

                ctk.CTkLabel(
                    card,
                    text="Mensalidades vencidas:",
                    font=("Arial", 13, "bold")
                ).pack(
                    anchor="w",
                    padx=15,
                    pady=5
                )

                for mensalidade in cliente["mensalidades"]:

                    referencia = mensalidade[
                        "referencia"
                    ].strftime("%m/%Y")

                    texto = (
                        f"• Referência: {referencia}   |   "
                        f"Vencimento: {mensalidade['vencimento']}   |   "
                        f"Valor: R$ {mensalidade['valor']:.2f}"
                    )

                    ctk.CTkLabel(
                        card,
                        text=texto,
                        justify="left",
                        anchor="w",
                        font=("Arial", 12)
                    ).pack(
                        fill="x",
                        padx=20,
                        pady=3
                    )

                ctk.CTkLabel(
                    card,
                    text=(
                        f"TOTAL EM ABERTO: "
                        f"R$ {cliente['total_devedor']:.2f}"
                    ),
                    font=("Arial", 15, "bold"),
                    text_color="#C0392B"
                ).pack(
                    anchor="w",
                    padx=15,
                    pady=15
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

        self.pesquisa.delete(0, "end")
        self.consultar()


if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Inadimplentes")
    app.geometry("1100x700")

    tela = ConsultaInadimplentes(app)
    tela.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=20
    )

    app.mainloop()
