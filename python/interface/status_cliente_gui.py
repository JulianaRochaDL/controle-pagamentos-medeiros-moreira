import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar
from clientes import validar_cpf


class StatusCliente(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#111827",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.cliente = None
        self.criar_tela()

    def criar_tela(self):

        CARTAO = "#1C2B40"
        BORDA = "#2C405B"
        CAMPO = "#263B59"
        AZUL = "#3478C5"
        AZUL_HOVER = "#438DDC"
        TEXTO = "#F1F5F9"
        SECUNDARIA = "#A9B8CC"

        # Título
        ctk.CTkLabel(
            self,
            text="Inativar / Reativar Cliente",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self,
            text="Consulte um cliente e altere sua situação cadastral",
            font=("Arial", 14),
            text_color=SECUNDARIA
        ).pack(anchor="w", pady=(0, 20))

        # Cartão de pesquisa
        pesquisa_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        pesquisa_card.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            pesquisa_card,
            text="Localizar cliente",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        pesquisa = ctk.CTkFrame(
            pesquisa_card,
            fg_color="transparent"
        )
        pesquisa.pack(fill="x", padx=20, pady=(0, 18))

        self.campo_cpf = ctk.CTkEntry(
            pesquisa,
            placeholder_text="Digite o CPF do cliente",
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO,
            placeholder_text_color=SECUNDARIA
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
            width=150,
            height=40,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            corner_radius=8,
            font=("Arial", 13, "bold"),
            command=self.buscar_cliente
        ).pack(side="left")

        # Cartão de informações
        self.dados_frame = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        self.dados_frame.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            self.dados_frame,
            text="Informações do cliente",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        self.info = ctk.CTkLabel(
            self.dados_frame,
            text="Pesquise um cliente para visualizar seus dados.",
            font=("Arial", 14),
            text_color=SECUNDARIA,
            justify="left",
            anchor="w"
        )
        self.info.pack(
            fill="x",
            padx=20,
            pady=(5, 20)
        )

        # Botão de alteração
        botoes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botoes.pack(anchor="w", pady=5)

        self.botao_status = ctk.CTkButton(
            botoes,
            text="Inativar cliente",
            height=42,
            width=200,
            corner_radius=8,
            font=("Arial", 13, "bold"),
            text_color="#FFFFFF",
            text_color_disabled="#A9B8CC",
            fg_color="#C0392B",
            hover_color="#922B21",
            command=self.alterar_status,
            state="disabled"
        )
        self.botao_status.pack(side="left")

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

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Situação do cliente")
    app.geometry("900x550")
    app.configure(fg_color="#111827")

    tela = StatusCliente(app)
    tela.pack(fill="both", expand=True, padx=25, pady=20)

    app.mainloop()
