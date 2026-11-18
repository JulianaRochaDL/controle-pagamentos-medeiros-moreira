
import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar
from clientes import validar_cpf


class StatusCliente(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.cliente = None
        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Inativar / Reativar Cliente",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 25))

        pesquisa = ctk.CTkFrame(self, fg_color="transparent")
        pesquisa.pack(fill="x", pady=10)

        self.campo_cpf = ctk.CTkEntry(
            pesquisa,
            placeholder_text="Digite o CPF do cliente",
            height=40
        )
        self.campo_cpf.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ctk.CTkButton(
            pesquisa,
            text="Buscar cliente",
            height=40,
            command=self.buscar_cliente
        ).pack(side="left")

        self.dados_frame = ctk.CTkFrame(
            self,
            corner_radius=10
        )
        self.dados_frame.pack(fill="x", pady=25)

        self.info = ctk.CTkLabel(
            self.dados_frame,
            text="Pesquise um cliente para visualizar seus dados.",
            font=("Arial", 15),
            justify="left"
        )
        self.info.pack(anchor="w", padx=20, pady=25)

        self.botao_status = ctk.CTkButton(
            self,
            text="Inativar cliente",
            height=42,
            width=200,
            command=self.alterar_status,
            state="disabled"
        )
        self.botao_status.pack(anchor="w", pady=10)

    def buscar_cliente(self):

        conexao = None
        cursor = None

        try:
            cpf = validar_cpf(self.campo_cpf.get())

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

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
            self.cliente = cursor.fetchone()

            if not self.cliente:
                self.info.configure(
                    text="Cliente não encontrado."
                )
                self.botao_status.configure(state="disabled")

                messagebox.showwarning(
                    "Não encontrado",
                    "Não existe cliente com esse CPF."
                )
                return

            self.exibir_cliente()

        except ValueError as erro:
            messagebox.showwarning("CPF inválido", str(erro))

        except mysql.connector.Error as erro:
            messagebox.showerror("Erro no banco de dados", str(erro))

        finally:
            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    def exibir_cliente(self):

        cliente = self.cliente

        texto = (
            f"ID: {cliente['id_cliente']}\n"
            f"Nome: {cliente['nome']}\n"
            f"CPF: {cliente['cpf']}\n"
            f"Telefone: {cliente['telefone']}\n"
            f"Situação atual: {cliente['status_cliente']}"
        )

        self.info.configure(text=texto)

        if cliente["status_cliente"] == "Ativo":
            self.botao_status.configure(
                text="Inativar cliente",
                state="normal",
                fg_color="#C0392B",
                hover_color="#922B21"
            )
        else:
            self.botao_status.configure(
                text="Reativar cliente",
                state="normal",
                fg_color="#218838",
                hover_color="#19692C"
            )

    def alterar_status(self):

        if not self.cliente:
            return

        status_atual = self.cliente["status_cliente"]

        novo_status = (
            "Inativo" if status_atual == "Ativo"
            else "Ativo"
        )

        nome = self.cliente["nome"]

        confirmar = messagebox.askyesno(
            "Confirmar alteração",
            f"Deseja alterar a situação de {nome} "
            f"para {novo_status}?"
        )

        if not confirmar:
            return

        conexao = None
        cursor = None

        try:
            conexao = conectar()
            cursor = conexao.cursor()

            consulta = """
                UPDATE clientes
                SET status_cliente = %s
                WHERE id_cliente = %s;
            """

            cursor.execute(
                consulta,
                (novo_status, self.cliente["id_cliente"])
            )

            conexao.commit()

            self.cliente["status_cliente"] = novo_status
            self.exibir_cliente()

            messagebox.showinfo(
                "Sucesso",
                f"Cliente {novo_status.lower()} com sucesso!"
            )

        except mysql.connector.Error as erro:
            if conexao is not None:
                conexao.rollback()

            messagebox.showerror(
                "Erro no banco de dados",
                str(erro)
            )

        finally:
            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()


if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Situação do cliente")
    app.geometry("900x550")

    tela = StatusCliente(app)
    tela.pack(fill="both", expand=True, padx=30, pady=20)

    app.mainloop()
