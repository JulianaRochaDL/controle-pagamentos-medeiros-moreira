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


class CadastroCliente(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#111827",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.criar_tela()

    def criar_tela(self):

        COR_CARTAO = "#1C2B40"
        COR_BORDA = "#2C405B"
        COR_TEXTO = "#F1F5F9"
        COR_SECUNDARIA = "#A9B8CC"
        COR_CAMPO = "#263B59"
        COR_AZUL = "#3478C5"

        titulo = ctk.CTkLabel(
            self,
            text="Cadastro de Clientes",
            font=("Arial", 26, "bold"),
            text_color=COR_TEXTO
        )
        titulo.pack(anchor="w", pady=(10, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Preencha os dados para cadastrar um novo cliente",
            font=("Arial", 14),
            text_color=COR_SECUNDARIA
        )
        subtitulo.pack(anchor="w", pady=(0, 20))

        formulario = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        formulario.pack(fill="x", padx=5)

        formulario.grid_columnconfigure((0, 1), weight=1)

        self.campos = {}

        # Cartão de dados pessoais
        pessoais = ctk.CTkFrame(
            formulario,
            fg_color=COR_CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=COR_BORDA
        )
        pessoais.grid(
            row=0,
            column=0,
            columnspan=2,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ctk.CTkLabel(
            pessoais,
            text="Dados pessoais",
            font=("Arial", 17, "bold"),
            text_color=COR_TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 12))

        grade_pessoal = ctk.CTkFrame(
            pessoais,
            fg_color="transparent"
        )
        grade_pessoal.pack(fill="x", padx=12, pady=(0, 12))

        grade_pessoal.grid_columnconfigure((0, 1), weight=1)

        campos_pessoais = [
            ("Nome completo", "nome"),
            ("CPF", "cpf"),
            ("Telefone", "telefone"),
            ("Data de entrada (AAAA-MM-DD)", "data_entrada")
        ]

        for indice, (rotulo, chave) in enumerate(campos_pessoais):

            linha = indice // 2
            coluna = indice % 2

            campo_frame = ctk.CTkFrame(
                grade_pessoal,
                fg_color="transparent"
            )
            campo_frame.grid(
                row=linha,
                column=coluna,
                padx=8,
                pady=8,
                sticky="ew"
            )

            ctk.CTkLabel(
                campo_frame,
                text=rotulo,
                font=("Arial", 12, "bold"),
                text_color=COR_SECUNDARIA
            ).pack(anchor="w", pady=(0, 6))

            entrada = ctk.CTkEntry(
                campo_frame,
                height=40,
                placeholder_text=f"Digite {rotulo.lower()}",
                fg_color=COR_CAMPO,
                border_color=COR_BORDA,
                text_color=COR_TEXTO,
                placeholder_text_color=COR_SECUNDARIA
            )
            entrada.pack(fill="x")

            self.campos[chave] = entrada

        # Cartão de dados contratuais
        contratuais = ctk.CTkFrame(
            formulario,
            fg_color=COR_CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=COR_BORDA
        )
        contratuais.grid(
            row=1,
            column=0,
            columnspan=2,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ctk.CTkLabel(
            contratuais,
            text="Dados contratuais",
            font=("Arial", 17, "bold"),
            text_color=COR_TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 12))

        grade_contratual = ctk.CTkFrame(
            contratuais,
            fg_color="transparent"
        )
        grade_contratual.pack(fill="x", padx=12, pady=(0, 12))

        grade_contratual.grid_columnconfigure((0, 1), weight=1)

        campos_contratuais = [
            ("Valor mensal (R$)", "valor_mensal"),
            ("Dia do vencimento", "dia_vencimento")
        ]

        for indice, (rotulo, chave) in enumerate(campos_contratuais):

            campo_frame = ctk.CTkFrame(
                grade_contratual,
                fg_color="transparent"
            )
            campo_frame.grid(
                row=0,
                column=indice,
                padx=8,
                pady=8,
                sticky="ew"
            )

            ctk.CTkLabel(
                campo_frame,
                text=rotulo,
                font=("Arial", 12, "bold"),
                text_color=COR_SECUNDARIA
            ).pack(anchor="w", pady=(0, 6))

            entrada = ctk.CTkEntry(
                campo_frame,
                height=40,
                placeholder_text=f"Digite {rotulo.lower()}",
                fg_color=COR_CAMPO,
                border_color=COR_BORDA,
                text_color=COR_TEXTO,
                placeholder_text_color=COR_SECUNDARIA
            )
            entrada.pack(fill="x")

            self.campos[chave] = entrada

        # Situação do cliente
        status_frame = ctk.CTkFrame(
            contratuais,
            fg_color="transparent"
        )
        status_frame.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkLabel(
            status_frame,
            text="Situação do cliente",
            font=("Arial", 12, "bold"),
            text_color=COR_SECUNDARIA
        ).pack(anchor="w", pady=(0, 6))

        self.status = ctk.CTkComboBox(
            status_frame,
            values=["Ativo", "Inativo"],
            height=40,

            # Campo selecionado
            fg_color="#263B59",
            border_color="#2C405B",
            text_color="#F1F5F9",

            # Botão da seta
            button_color="#3478C5",
            button_hover_color="#438DDC",

            # Lista de opções
            dropdown_fg_color="#1C2B40",
            dropdown_hover_color="#2C405B",
            dropdown_text_color="#F1F5F9",

            corner_radius=8
        )

        self.status.pack(fill="x")
        self.status.set("Ativo")

        # Botões
        botoes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botoes.pack(anchor="w", padx=5, pady=22)

        ctk.CTkButton(
            botoes,
            text="Cadastrar cliente",
            width=180,
            height=42,
            corner_radius=8,
            fg_color=COR_AZUL,
            hover_color="#438DDC",
            font=("Arial", 13, "bold"),
            command=self.cadastrar
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            botoes,
            text="Limpar campos",
            width=150,
            height=42,
            corner_radius=8,
            fg_color="#40516A",
            hover_color="#526782",
            font=("Arial", 13),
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

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Cadastro")
    app.geometry("900x600")
    app.configure(fg_color="#111827")

    tela = CadastroCliente(app)
    tela.pack(fill="both", expand=True, padx=30, pady=20)

    app.mainloop()
