import customtkinter as ctk
from tkinter import messagebox
from decimal import Decimal
from pathlib import Path
import sys


# Caminho da pasta Python do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

from conexao import conectar


# Configurações visuais
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class HistoricoFinanceiroGUI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Histórico Financeiro | Medeiros e Moreira")
        self.geometry("950x700")
        self.minsize(800, 550)
        self.configure(fg_color="#111827")

        # Cabeçalho
        titulo = ctk.CTkLabel(
            self,
            text="Histórico Financeiro",
            font=("Arial", 26, "bold"),
            text_color="#F1F5F9"
        )
        titulo.pack(anchor="w", padx=30, pady=(25, 5))

        descricao = ctk.CTkLabel(
            self,
            text="Consulte o histórico financeiro individual de um cliente",
            font=("Arial", 14),
            text_color="#A9B8CC"
        )
        descricao.pack(anchor="w", padx=30, pady=(0, 20))

        # Área de pesquisa
        frame_busca = ctk.CTkFrame(
            self,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )
        frame_busca.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            frame_busca,
            text="CPF do cliente:",
            font=("Arial", 14),
            text_color="#F1F5F9"
        ).pack(side="left", padx=(20, 10), pady=20)

        self.cpf = ctk.CTkEntry(
            frame_busca,
            width=200,
            placeholder_text="Digite o CPF",
            height=40,
            fg_color="#293F5C",
            border_color="#2C405B",
            text_color="#F1F5F9",
            placeholder_text_color="#A9B8CC"
        )
        self.cpf.pack(side="left", padx=5)

        botao_buscar = ctk.CTkButton(
            frame_busca,
            text="Buscar histórico",
            height=40,
            fg_color="#3478C5",
            hover_color="#438DDC",
            text_color="#FFFFFF",
            font=("Arial", 13, "bold"),
            command=self.consultar
        )
        botao_buscar.pack(side="left", padx=15)

        # Área de resultados com rolagem
        self.resultados = ctk.CTkScrollableFrame(
            self,
            fg_color="#111827",
            scrollbar_fg_color="#111827",
            scrollbar_button_color="#2C405B",
            scrollbar_button_hover_color="#3478C5",
            corner_radius=10
        )
        self.resultados.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        self.mensagem_inicial()

    # Formata valores em reais
    def formatar_moeda(self, valor):

        valor = Decimal(str(valor or 0))

        return (
            f"R$ {valor:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

    # Formata datas
    def formatar_data(self, data):

        if data is None:
            return "-"

        if hasattr(data, "strftime"):
            return data.strftime("%d/%m/%Y")

        return str(data)

    # Limpa os resultados
    def limpar_resultados(self):

        for widget in self.resultados.winfo_children():
            widget.destroy()

    # Mensagem inicial
    def mensagem_inicial(self):

        self.limpar_resultados()

        mensagem = ctk.CTkLabel(
            self.resultados,
            text="Digite o CPF para consultar o histórico financeiro",
            font=("Arial", 16)
        )
        mensagem.pack(pady=40)

    # Consulta o histórico no banco
    def consultar(self):

        cpf = self.cpf.get().strip()

        # Remove pontos, traços e espaços
        cpf = (
            cpf.replace(".", "")
               .replace("-", "")
               .replace(" ", "")
        )

        if not cpf.isdigit() or len(cpf) != 11:

            messagebox.showerror(
                "CPF inválido",
                "Digite um CPF válido com 11 números."
            )
            return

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
                    m.referencia,
                    m.vencimento,
                    m.valor,
                    p.data_pagamento,
                    p.valor_pago,
                    p.forma_pagamento,

                    CASE
                        WHEN p.id_pagamento IS NOT NULL
                            THEN 'Pago'

                        WHEN m.vencimento < CURRENT_DATE
                            THEN 'Vencido'

                        ELSE 'Pendente'
                    END AS situacao

                FROM clientes AS c

                INNER JOIN mensalidades AS m
                    ON c.id_cliente = m.id_cliente

                LEFT JOIN pagamentos AS p
                    ON m.id_mensalidade = p.id_mensalidade

                WHERE REPLACE(
                    REPLACE(
                        REPLACE(c.cpf, '.', ''),
                        '-', ''
                    ),
                    ' ',
                    ''
                ) = %s

                ORDER BY m.referencia;
            """

            cursor.execute(consulta, (cpf,))
            historico = cursor.fetchall()

            if not historico:

                self.limpar_resultados()

                messagebox.showinfo(
                    "Histórico financeiro",
                    "Nenhum histórico financeiro encontrado para esse CPF."
                )

                return

            self.exibir_historico(historico)

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível consultar o histórico.\n\n{erro}"
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    # Exibe os dados do histórico
    def exibir_historico(self, historico):

        self.limpar_resultados()

        cliente = historico[0]

        # Cálculos financeiros
        total_mensalidades = sum(
            (Decimal(str(item["valor"] or 0)) for item in historico),
            Decimal("0")
        )

        total_pago = sum(
            (
                Decimal(str(item["valor_pago"] or 0))
                for item in historico
            ),
            Decimal("0")
        )

        total_em_aberto = total_mensalidades - total_pago

        # Identificação do cliente
        frame_cliente = ctk.CTkFrame(
            self.resultados,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )
        frame_cliente.pack(fill="x", padx=5, pady=10)

        ctk.CTkLabel(
            frame_cliente,
            text="DADOS DO CLIENTE",
            font=("Arial", 15, "bold"),
            text_color="#F1F5F9"
        ).pack(anchor="w", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            frame_cliente,
            text=f"Nome: {cliente['nome']}",
            font=("Arial", 14),
            text_color="#F1F5F9"
        ).pack(anchor="w", padx=20, pady=5)

        ctk.CTkLabel(
            frame_cliente,
            text=f"CPF: {cliente['cpf']}",
            font=("Arial", 14),
            text_color="#F1F5F9"
        ).pack(anchor="w", padx=20, pady=(5, 15))

        # Resumo financeiro
        titulo_resumo = ctk.CTkLabel(
            self.resultados,
            text="Resumo financeiro",
            font=("Arial", 19, "bold"),
            text_color="#F1F5F9"
        )
        titulo_resumo.pack(anchor="w", padx=10, pady=(20, 5))

        frame_resumo = ctk.CTkFrame(
            self.resultados,
            fg_color="transparent"
        )
        frame_resumo.pack(fill="x", padx=5, pady=5)

        frame_resumo.grid_columnconfigure((0, 1), weight=1)

        indicadores = [
            ("Total de mensalidades", str(len(historico)), 0, 0),
            ("Total previsto", self.formatar_moeda(total_mensalidades), 0, 1),
            ("Total pago", self.formatar_moeda(total_pago), 1, 0),
            ("Total em aberto", self.formatar_moeda(total_em_aberto), 1, 1)
        ]

        for titulo, valor, linha, coluna in indicadores:

            card = ctk.CTkFrame(
                frame_resumo,
                fg_color="#1C2B40",
                corner_radius=12,
                border_width=1,
                border_color="#2C405B"
            )

            card.grid(
                row=linha,
                column=coluna,
                padx=5,
                pady=5,
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=titulo,
                font=("Arial", 13),
                text_color="#A9B8CC"
            ).pack(pady=(15, 5))

            ctk.CTkLabel(
                card,
                text=valor,
                font=("Arial", 19, "bold"),
                text_color="#F1F5F9"
            ).pack(pady=(5, 15))

        # Histórico das mensalidades
        titulo_historico = ctk.CTkLabel(
            self.resultados,
            text="Detalhamento das mensalidades",
            font=("Arial", 19, "bold"),
            text_color="#F1F5F9"
        )
        titulo_historico.pack(anchor="w", padx=10, pady=(25, 10))

        for mensalidade in historico:

            card = ctk.CTkFrame(
                self.resultados,
                fg_color="#1C2B40",
                corner_radius=10,
                border_width=1,
                border_color="#2C405B"
            )
            card.pack(fill="x", padx=5, pady=6)

            ctk.CTkLabel(
                card,
                text=f"Referência: {mensalidade['referencia']:%m/%Y}",
                font=("Arial", 15, "bold"),
                text_color="#F1F5F9"
            ).pack(anchor="w", padx=15, pady=(12, 5))

            ctk.CTkLabel(
                card,
                text=(
                    f"Vencimento: "
                    f"{self.formatar_data(mensalidade['vencimento'])}"
                ),
                font=("Arial", 13),
                text_color="#F1F5F9"
            ).pack(anchor="w", padx=15, pady=3)

            ctk.CTkLabel(
                card,
                text=f"Valor: {self.formatar_moeda(mensalidade['valor'])}",
                font=("Arial", 13),
                text_color="#F1F5F9"
            ).pack(anchor="w", padx=15, pady=3)

            ctk.CTkLabel(
                card,
                text=f"Situação: {mensalidade['situacao']}",
                font=("Arial", 13, "bold"),
                text_color="#F1F5F9"
            ).pack(anchor="w", padx=15, pady=3)

            if mensalidade["situacao"] == "Pago":

                ctk.CTkLabel(
                    card,
                    text=(
                        "Data do pagamento: "
                        f"{self.formatar_data(mensalidade['data_pagamento'])}"
                    ),
                    font=("Arial", 13),
                    text_color="#F1F5F9"
                ).pack(anchor="w", padx=15, pady=3)

                ctk.CTkLabel(
                    card,
                    text=(
                        "Valor pago: "
                        f"{self.formatar_moeda(mensalidade['valor_pago'])}"
                    ),
                    font=("Arial", 13),
                    text_color="#F1F5F9"
                ).pack(anchor="w", padx=15, pady=3)

                ctk.CTkLabel(
                    card,
                    text=(
                        "Forma de pagamento: "
                        f"{mensalidade['forma_pagamento']}"
                    ),
                    font=("Arial", 13),
                    text_color="#F1F5F9"
                ).pack(anchor="w", padx=15, pady=(3, 12))

            else:

                ctk.CTkLabel(
                    card,
                    text="Sem registro de pagamento.",
                    font=("Arial", 12),
                    text_color="#A9B8CC"
                ).pack(anchor="w", padx=15, pady=(3, 12))


if __name__ == "__main__":

    app = HistoricoFinanceiroGUI()
    app.mainloop()
