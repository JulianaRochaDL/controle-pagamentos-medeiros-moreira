
import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar


class ConsultaClientes(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()
        self.listar_clientes()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Consulta de Clientes",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 20))

        # Campo de pesquisa
        pesquisa_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        pesquisa_frame.pack(fill="x", pady=10)

        self.pesquisa = ctk.CTkEntry(
            pesquisa_frame,
            placeholder_text="Digite o nome ou CPF do cliente...",
            height=40
        )
        self.pesquisa.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            pesquisa_frame,
            text="Pesquisar",
            width=120,
            command=self.listar_clientes
        ).pack(side="left")

        ctk.CTkButton(
            pesquisa_frame,
            text="Limpar",
            width=90,
            fg_color="gray",
            hover_color="#555555",
            command=self.limpar_pesquisa
        ).pack(side="left", padx=(10, 0))

        # Filtro de situação
        filtro_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        filtro_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(
            filtro_frame,
            text="Situação:"
        ).pack(side="left", padx=(0, 10))

        self.filtro = ctk.CTkComboBox(
            filtro_frame,
            values=["Todos", "Ativos", "Inativos"],
            command=lambda valor: self.listar_clientes()
        )
        self.filtro.pack(side="left")
        self.filtro.set("Todos")

        # Área de resultados
        self.resultados = ctk.CTkScrollableFrame(
            self,
            label_text="Clientes cadastrados"
        )
        self.resultados.pack(
            fill="both",
            expand=True,
            pady=15
        )

    def listar_clientes(self):

        for widget in self.resultados.winfo_children():
            widget.destroy()

        conexao = None
        cursor = None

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
                WHERE 1 = 1
            """

            parametros = []

            termo = self.pesquisa.get().strip()

            if termo:
                consulta += """
                    AND (
                        nome LIKE %s
                        OR cpf LIKE %s
                        OR REPLACE(REPLACE(cpf, '.', ''), '-', '') LIKE %s
                    )
                """

                parametros.extend([
                    f"%{termo}%",
                    f"%{termo}%",
                    f"%{termo.replace('.', '').replace('-', '')}%"
                ])

            situacao = self.filtro.get()

            if situacao == "Ativos":
                consulta += " AND status_cliente = %s"
                parametros.append("Ativo")

            elif situacao == "Inativos":
                consulta += " AND status_cliente = %s"
                parametros.append("Inativo")

            consulta += " ORDER BY nome"

            cursor.execute(consulta, tuple(parametros))

            clientes = cursor.fetchall()

            if not clientes:
                ctk.CTkLabel(
                    self.resultados,
                    text="Nenhum cliente encontrado."
                ).pack(pady=20)
                return

            for cliente in clientes:

                card = ctk.CTkFrame(
                    self.resultados,
                    corner_radius=10
                )
                card.pack(fill="x", padx=8, pady=6)

                texto = (
                    f"ID: {cliente['id_cliente']}  |  "
                    f"{cliente['nome']}\n"
                    f"CPF: {cliente['cpf']}  |  "
                    f"Telefone: {cliente['telefone']}\n"
                    f"Mensalidade: R$ {cliente['valor_mensal']}  |  "
                    f"Vencimento: dia {cliente['dia_vencimento']}\n"
                    f"Situação: {cliente['status_cliente']}"
                )

                ctk.CTkLabel(
                    card,
                    text=texto,
                    justify="left",
                    anchor="w",
                    font=("Arial", 13)
                ).pack(
                    side="left",
                    fill="x",
                    expand=True,
                    padx=15,
                    pady=12
                )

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

    def limpar_pesquisa(self):

        self.pesquisa.delete(0, "end")
        self.filtro.set("Todos")
        self.listar_clientes()


if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Consulta")
    app.geometry("1000x650")

    tela = ConsultaClientes(app)
    tela.pack(fill="both", expand=True, padx=25, pady=20)

    app.mainloop()
