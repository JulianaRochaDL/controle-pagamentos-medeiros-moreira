import customtkinter as ctk
import mysql.connector

from tkinter import messagebox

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


class AlterarCliente(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#111827",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.cliente_id = None
        self.campos = {}

        self.criar_tela()

    def criar_tela(self):

        FUNDO = "#111827"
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
            text="Alterar dados do cliente",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self,
            text="Pesquise um cliente pelo CPF e atualize seus dados cadastrais",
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
        pesquisa_card.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            pesquisa_card,
            text="Localizar cliente",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        pesquisa_frame = ctk.CTkFrame(
            pesquisa_card,
            fg_color="transparent"
        )
        pesquisa_frame.pack(fill="x", padx=20, pady=(0, 18))

        self.campo_cpf = ctk.CTkEntry(
            pesquisa_frame,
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
            pesquisa_frame,
            text="Buscar cliente",
            width=150,
            height=40,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            corner_radius=8,
            font=("Arial", 13, "bold"),
            command=self.buscar_cliente
        ).pack(side="left")

        # Cartão do formulário
        self.formulario = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        self.formulario.pack(fill="x", pady=5)

        self.formulario.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            self.formulario,
            text="Dados cadastrais",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(18, 12)
        )

        campos = [
            ("Nome completo", "nome"),
            ("CPF", "cpf"),
            ("Telefone", "telefone"),
            ("Data de entrada (AAAA-MM-DD)", "data_entrada"),
            ("Valor mensal (R$)", "valor_mensal"),
            ("Dia do vencimento", "dia_vencimento")
        ]

        for indice, (rotulo, chave) in enumerate(campos):

            linha = (indice // 2) + 1
            coluna = indice % 2

            frame = ctk.CTkFrame(
                self.formulario,
                fg_color="transparent"
            )
            frame.grid(
                row=linha,
                column=coluna,
                padx=12,
                pady=10,
                sticky="ew"
            )

            ctk.CTkLabel(
                frame,
                text=rotulo,
                font=("Arial", 13),
                text_color=SECUNDARIA
            ).pack(anchor="w", pady=(0, 6))

            entrada = ctk.CTkEntry(
                frame,
                height=40,
                fg_color=CAMPO,
                border_color=BORDA,
                text_color=TEXTO,
                placeholder_text_color=SECUNDARIA
            )
            entrada.pack(fill="x")

            self.campos[chave] = entrada

        # Situação do cliente
        status_frame = ctk.CTkFrame(
            self.formulario,
            fg_color="transparent"
        )
        status_frame.grid(
            row=4,
            column=0,
            columnspan=2,
            padx=12,
            pady=10,
            sticky="ew"
        )

        ctk.CTkLabel(
            status_frame,
            text="Situação do cliente",
            font=("Arial", 13),
            text_color=SECUNDARIA
        ).pack(anchor="w", pady=(0, 6))

        self.status = ctk.CTkComboBox(
            status_frame,
            values=["Ativo", "Inativo"],
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO,
            button_color=AZUL,
            button_hover_color=AZUL_HOVER,
            dropdown_fg_color=CARTAO,
            dropdown_hover_color=BORDA,
            dropdown_text_color=TEXTO,
            corner_radius=8
        )
        self.status.pack(fill="x")
        self.status.set("Ativo")

        # Botões
        botoes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botoes.pack(anchor="w", pady=18)

        self.botao_salvar = ctk.CTkButton(
            botoes,
            text="Salvar alterações",
            width=180,
            height=42,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            text_color="#FFFFFF",
            text_color_disabled="#A9B8CC",
            corner_radius=8,
            font=("Arial", 13, "bold"),
            command=self.salvar_alteracoes,
            state="disabled"
        )
        self.botao_salvar.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            botoes,
            text="Limpar",
            width=120,
            height=42,
            fg_color="#40516A",
            hover_color="#526782",
            corner_radius=8,
            font=("Arial", 13),
            command=self.limpar
        ).pack(side="left")

        self.limpar()

    def buscar_cliente(self):

        conexao = None
        cursor = None

        try:
            cpf = validar_cpf(self.campo_cpf.get())

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

            consulta = """
                SELECT *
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
            cliente = cursor.fetchone()

            if not cliente:
                self.cliente_id = None
                self.botao_salvar.configure(state="disabled")

                messagebox.showwarning(
                    "Cliente não encontrado",
                    "Não existe cliente cadastrado com esse CPF."
                )
                return

            self.cliente_id = cliente["id_cliente"]

            for chave, entrada in self.campos.items():

                entrada.delete(0, "end")

                valor = cliente[chave]

                if chave == "data_entrada":
                    valor = valor.strftime("%Y-%m-%d") if valor else ""

                entrada.insert(0, str(valor))

            self.status.set(cliente["status_cliente"])

            self.botao_salvar.configure(state="normal")

            messagebox.showinfo(
                "Cliente encontrado",
                f"Dados de {cliente['nome']} carregados."
            )

        except ValueError as erro:
            messagebox.showwarning("CPF inválido", str(erro))

        except mysql.connector.Error as erro:
            messagebox.showerror("Erro no banco de dados", str(erro))

        finally:
            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    def salvar_alteracoes(self):

        if self.cliente_id is None:
            messagebox.showwarning(
                "Atenção",
                "Primeiro pesquise um cliente."
            )
            return

        conexao = None
        cursor = None

        try:
            nome = validar_nome(self.campos["nome"].get())
            cpf = validar_cpf(self.campos["cpf"].get())
            telefone = validar_telefone(self.campos["telefone"].get())

            data_entrada = validar_data(
                self.campos["data_entrada"].get()
            )

            valor_mensal = validar_valor(
                self.campos["valor_mensal"].get()
            )

            dia_vencimento = validar_dia(
                self.campos["dia_vencimento"].get()
            )

            status_cliente = validar_status(self.status.get())

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

            duplicado = cpf_existente(
                cursor,
                cpf,
                self.cliente_id
            )

            if duplicado:
                messagebox.showwarning(
                    "CPF duplicado",
                    "Este CPF já pertence a outro cliente."
                )
                return

            consulta = """
                UPDATE clientes
                SET
                    nome = %s,
                    cpf = %s,
                    telefone = %s,
                    data_entrada = %s,
                    valor_mensal = %s,
                    dia_vencimento = %s,
                    status_cliente = %s
                WHERE id_cliente = %s;
            """

            dados = (
                nome,
                cpf,
                telefone,
                data_entrada,
                valor_mensal,
                dia_vencimento,
                status_cliente,
                self.cliente_id
            )

            if not messagebox.askyesno(
                "Confirmar alteração",
                f"Deseja salvar as alterações de {nome}?"
            ):
                return

            cursor.execute(consulta, dados)
            conexao.commit()

            messagebox.showinfo(
                "Sucesso",
                "Dados do cliente atualizados!"
            )

            self.campo_cpf.delete(0, "end")
            self.limpar()

        except ValueError as erro:
            messagebox.showwarning("Dados inválidos", str(erro))

        except mysql.connector.Error as erro:
            if conexao is not None:
                conexao.rollback()

            messagebox.showerror("Erro no banco de dados", str(erro))

        except Exception as erro:
            if conexao is not None:
                conexao.rollback()

            messagebox.showerror("Erro inesperado", str(erro))

        finally:
            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    def limpar(self):

        self.cliente_id = None

        for entrada in self.campos.values():
            entrada.delete(0, "end")

        self.status.set("Ativo")
        self.botao_salvar.configure(state="disabled")


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Alterar cliente")
    app.geometry("1000x700")
    app.configure(fg_color="#111827")

    tela = AlterarCliente(app)
    tela.pack(fill="both", expand=True, padx=25, pady=20)

    app.mainloop()
