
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


class AlterarCliente(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.cliente_id = None
        self.campos = {}

        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Alterar dados do cliente",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 20))

        # Pesquisa
        pesquisa_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        pesquisa_frame.pack(fill="x", pady=10)

        self.campo_cpf = ctk.CTkEntry(
            pesquisa_frame,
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
            pesquisa_frame,
            text="Buscar cliente",
            width=150,
            height=40,
            command=self.buscar_cliente
        ).pack(side="left")

        # Formulário
        self.formulario = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.formulario.pack(fill="both", expand=True, pady=20)

        self.formulario.grid_columnconfigure((0, 1), weight=1)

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

            frame = ctk.CTkFrame(
                self.formulario,
                fg_color="transparent"
            )
            frame.grid(
                row=linha,
                column=coluna,
                padx=10,
                pady=10,
                sticky="ew"
            )

            ctk.CTkLabel(
                frame,
                text=rotulo,
                font=("Arial", 13, "bold")
            ).pack(anchor="w", pady=(0, 5))

            entrada = ctk.CTkEntry(
                frame,
                height=38
            )
            entrada.pack(fill="x")

            self.campos[chave] = entrada

        # Status
        status_frame = ctk.CTkFrame(
            self.formulario,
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

        # Botões
        botoes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botoes.pack(anchor="w", pady=15)

        self.botao_salvar = ctk.CTkButton(
            botoes,
            text="Salvar alterações",
            width=180,
            height=42,
            command=self.salvar_alteracoes,
            state="disabled"
        )
        self.botao_salvar.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            botoes,
            text="Limpar",
            width=120,
            height=42,
            fg_color="gray",
            hover_color="#555555",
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

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Alterar cliente")
    app.geometry("1000x700")

    tela = AlterarCliente(app)
    tela.pack(fill="both", expand=True, padx=30, pady=20)

    app.mainloop()
