
import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from decimal import Decimal

from conexao import conectar

from clientes import (
    validar_nome,
    validar_cpf,
    validar_telefone,
    validar_data,
    validar_valor,
    validar_dia,
    validar_status,
    cpf_existente
)


class CadastroCliente(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Cadastro de Clientes",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 25))

        subtitulo = ctk.CTkLabel(
            self,
            text="Preencha os dados para cadastrar um novo cliente.",
            font=("Arial", 14)
        )
        subtitulo.pack(anchor="w", pady=(0, 20))

        formulario = ctk.CTkFrame(self, fg_color="transparent")
        formulario.pack(fill="x")

        formulario.grid_columnconfigure((0, 1), weight=1)

        self.campos = {}

        campos = [
            ("Nome completo", "nome"),
            ("CPF", "cpf"),
            ("Telefone", "telefone"),
            ("Data de entrada (AAAA-MM-DD)", "data_entrada"),
            ("Valor mensal (R$)", "valor_mensal"),
            ("Dia do vencimento", "dia_vencimento")
        ]

        for indice, (rotulo, chave) in enumerate(campos):

            linha = indice // 2
            coluna = indice % 2

            campo_frame = ctk.CTkFrame(
                formulario,
                fg_color="transparent"
            )
            campo_frame.grid(
                row=linha,
                column=coluna,
                padx=10,
                pady=10,
                sticky="ew"
            )

            label = ctk.CTkLabel(
                campo_frame,
                text=rotulo,
                font=("Arial", 13, "bold")
            )
            label.pack(anchor="w", pady=(0, 5))

            entrada = ctk.CTkEntry(
                campo_frame,
                height=38,
                placeholder_text=rotulo
            )
            entrada.pack(fill="x")

            self.campos[chave] = entrada

        # Campo de status
        status_frame = ctk.CTkFrame(
            formulario,
            fg_color="transparent"
        )
        status_frame.grid(
            row=3,
            column=0,
            padx=10,
            pady=10,
            sticky="ew"
        )

        ctk.CTkLabel(
            status_frame,
            text="Situação do cliente",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))

        self.status = ctk.CTkComboBox(
            status_frame,
            values=["Ativo", "Inativo"],
            height=38
        )
        self.status.pack(fill="x")
        self.status.set("Ativo")

        # Botões
        botoes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botoes.pack(anchor="w", pady=30)

        ctk.CTkButton(
            botoes,
            text="Cadastrar cliente",
            width=180,
            height=42,
            command=self.cadastrar
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            botoes,
            text="Limpar campos",
            width=140,
            height=42,
            fg_color="gray",
            hover_color="#555555",
            command=self.limpar
        ).pack(side="left")

    def cadastrar(self):

        conexao = None
        cursor = None

        try:
            # Obter e validar os dados
            nome = validar_nome(
                self.campos["nome"].get()
            )

            cpf = validar_cpf(
                self.campos["cpf"].get()
            )

            telefone = validar_telefone(
                self.campos["telefone"].get()
            )

            data_entrada = validar_data(
                self.campos["data_entrada"].get()
            )

            valor_mensal = validar_valor(
                self.campos["valor_mensal"].get()
            )

            dia_vencimento = validar_dia(
                self.campos["dia_vencimento"].get()
            )

            status_cliente = validar_status(
                self.status.get()
            )

            # Conectar ao banco
            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

            # Verificar CPF duplicado
            existente = cpf_existente(cursor, cpf)

            if existente:
                messagebox.showwarning(
                    "CPF já cadastrado",
                    f"Este CPF já pertence a {existente['nome']}."
                )
                return

            # Inserir cliente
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

            dados = (
                nome,
                cpf,
                telefone,
                data_entrada,
                valor_mensal,
                dia_vencimento,
                status_cliente
            )

            cursor.execute(consulta, dados)
            conexao.commit()

            novo_id = cursor.lastrowid

            messagebox.showinfo(
                "Cadastro realizado",
                f"Cliente cadastrado com sucesso!\n\n"
                f"ID do cliente: {novo_id}"
            )

            self.limpar()

        except ValueError as erro:
            messagebox.showwarning(
                "Dados inválidos",
                str(erro)
            )

        except mysql.connector.Error as erro:
            if conexao is not None:
                conexao.rollback()

            messagebox.showerror(
                "Erro no banco de dados",
                str(erro)
            )

        except Exception as erro:
            if conexao is not None:
                conexao.rollback()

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

        for campo in self.campos.values():
            campo.delete(0, "end")

        self.status.set("Ativo")


if __name__ == "__main__":

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Cadastro")
    app.geometry("900x600")

    tela = CadastroCliente(app)
    tela.pack(fill="both", expand=True, padx=30, pady=20)

    app.mainloop()
