import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar


class ConsultaClientes(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#111827",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.criar_tela()
        self.listar_clientes()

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
        titulo = ctk.CTkLabel(
            self,
            text="Consulta de Clientes",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        )
        titulo.pack(anchor="w", pady=(10, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Pesquise, consulte e acompanhe os clientes cadastrados.",
            font=("Arial", 14),
            text_color=SECUNDARIA
        )
        subtitulo.pack(anchor="w", pady=(0, 20))

        # Cartão de pesquisa
        pesquisa_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        pesquisa_card.pack(fill="x", pady=8)

        ctk.CTkLabel(
            pesquisa_card,
            text="Pesquisar cliente",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 10))

        pesquisa_frame = ctk.CTkFrame(
            pesquisa_card,
            fg_color="transparent"
        )
        pesquisa_frame.pack(fill="x", padx=20, pady=(0, 18))

        self.pesquisa = ctk.CTkEntry(
            pesquisa_frame,
            placeholder_text="Digite o nome ou CPF do cliente...",
            height=40,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO,
            placeholder_text_color=SECUNDARIA
        )
        self.pesquisa.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ctk.CTkButton(
            pesquisa_frame,
            text="Pesquisar",
            width=120,
            height=40,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            corner_radius=8,
            font=("Arial", 13, "bold"),
            command=self.listar_clientes
        ).pack(side="left")

        ctk.CTkButton(
            pesquisa_frame,
            text="Limpar",
            width=90,
            height=40,
            fg_color="#40516A",
            hover_color="#526782",
            corner_radius=8,
            font=("Arial", 13),
            command=self.limpar_pesquisa
        ).pack(side="left", padx=(10, 0))

        # Filtro de situação
        filtro_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        filtro_frame.pack(fill="x", pady=(15, 5))

        ctk.CTkLabel(
            filtro_frame,
            text="Filtrar por situação:",
            font=("Arial", 13, "bold"),
            text_color=SECUNDARIA
        ).pack(side="left", padx=(0, 12))

        self.filtro = ctk.CTkComboBox(
            filtro_frame,
            values=["Todos", "Ativos", "Inativos"],
            width=160,
            height=38,
            fg_color=CAMPO,
            border_color=BORDA,
            text_color=TEXTO,
            button_color=AZUL,
            button_hover_color=AZUL_HOVER,
            dropdown_fg_color=CARTAO,
            dropdown_hover_color=BORDA,
            dropdown_text_color=TEXTO,
            command=lambda valor: self.listar_clientes()
        )
        self.filtro.pack(side="left")
        self.filtro.set("Todos")

        # Resumo dos clientes
        resumo_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=10,
            border_width=1,
            border_color=BORDA
        )
        resumo_card.pack(fill="x", pady=12)

        self.resumo = ctk.CTkLabel(
            resumo_card,
            text="",
            font=("Arial", 13, "bold"),
            text_color=TEXTO
        )
        self.resumo.pack(anchor="w", padx=18, pady=14)

        # Título da área de resultados
        ctk.CTkLabel(
            self,
            text="Clientes cadastrados",
            font=("Arial", 16, "bold"),
            text_color="#F1F5F9"
        ).pack(
            anchor="w",
            pady=(15, 8)
        )

        # Lista de resultados com rolagem própria
        self.resultados = ctk.CTkScrollableFrame(
            self,
            height=350,
            fg_color="transparent",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.resultados.pack(
            fill="both",
            expand=True,
            pady=(0, 15)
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

            # Consulta o total de clientes por situação
            consulta_resumo = """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE
                        WHEN status_cliente = 'Ativo' THEN 1
                        ELSE 0
                    END) AS ativos,
                    SUM(CASE
                        WHEN status_cliente = 'Inativo' THEN 1
                        ELSE 0
                    END) AS inativos
                FROM clientes
                WHERE 1 = 1
            """

            parametros_resumo = []

            if termo:
                consulta_resumo += """
                    AND (
                        nome LIKE %s
                        OR cpf LIKE %s
                        OR REPLACE(REPLACE(cpf, '.', ''), '-', '') LIKE %s
                    )
                """

                parametros_resumo.extend([
                    f"%{termo}%",
                    f"%{termo}%",
                    f"%{termo.replace('.', '').replace('-', '')}%"
                ])

            cursor.execute(consulta_resumo, tuple(parametros_resumo))
            resumo = cursor.fetchone()

            total = resumo["total"] or 0
            ativos = resumo["ativos"] or 0
            inativos = resumo["inativos"] or 0

            self.resumo.configure(
                text=(
                    f"Total cadastrados: {total}    |    "
                    f"Ativos: {ativos}    |    "
                    f"Inativos: {inativos}"
                )
            )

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
                    fg_color="#1C2B40",
                    corner_radius=12,
                    border_width=1,
                    border_color="#2C405B"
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
                    font=("Arial", 13),
                    text_color="#F1F5F9"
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

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Consulta")
    app.geometry("1000x650")
    app.configure(fg_color="#111827")

    tela = ConsultaClientes(app)
    tela.pack(fill="both", expand=True, padx=25, pady=20)

    app.mainloop()
