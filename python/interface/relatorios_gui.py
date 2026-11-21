import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from decimal import Decimal
import sys
from pathlib import Path


# Caminho da pasta Python do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

from conexao import conectar


# Configurações visuais
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class RelatoriosGUI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Relatórios Financeiros | Medeiros e Moreira")
        self.geometry("950x700")
        self.minsize(800, 600)
        self.configure(fg_color="#111827")

        # Cabeçalho
        titulo = ctk.CTkLabel(
            self,
            text="Relatório Financeiro Mensal",
            font=("Arial", 26, "bold"),
            text_color="#F1F5F9"
        )
        titulo.pack(anchor="w", padx=30, pady=(30, 10))

        descricao = ctk.CTkLabel(
            self,
            text="Consulte o resumo financeiro de um mês específico",
            font=("Arial", 14),
            text_color="#A9B8CC"
        )
        descricao.pack(anchor="w", padx=30, pady=(0, 25))

        # Filtros
        frame_filtros = ctk.CTkFrame(
            self,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )
        frame_filtros.pack(fill="x", padx=30, pady=10)

        mes_atual = datetime.now().month
        ano_atual = datetime.now().year

        ctk.CTkLabel(
            frame_filtros,
            text="Mês:",
            text_color="#F1F5F9"
        ).pack(side="left", padx=(20, 5), pady=20)

        self.mes = ctk.CTkEntry(
            frame_filtros,
            width=80,
            placeholder_text="MM",
            height=38,
            fg_color="#293F5C",
            border_color="#2C405B",
            text_color="#F1F5F9",
            placeholder_text_color="#A9B8CC"
        )
        self.mes.pack(side="left", padx=5)
        self.mes.insert(0, f"{mes_atual:02d}")

        ctk.CTkLabel(
            frame_filtros,
            text="Ano:",
            text_color="#F1F5F9"
        ).pack(side="left", padx=(15, 5))

        self.ano = ctk.CTkEntry(
            frame_filtros,
            width=100,
            placeholder_text="AAAA",
            height=38,
            fg_color="#293F5C",
            border_color="#2C405B",
            text_color="#F1F5F9",
            placeholder_text_color="#A9B8CC"
        )
        self.ano.pack(side="left", padx=5)
        self.ano.insert(0, str(ano_atual))

        botao = ctk.CTkButton(
            frame_filtros,
            text="Gerar relatório",
            height=40,
            fg_color="#3478C5",
            hover_color="#438DDC",
            text_color="#FFFFFF",
            font=("Arial", 13, "bold"),
            command=self.gerar_relatorio
        )
        botao.pack(side="left", padx=20)

        
        # Área dos resultados com barra de rolagem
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
            pady=20
        )


        self.mensagem_inicial()

    # Exibe mensagem inicial
    def mensagem_inicial(self):

        self.limpar_resultados()

        mensagem = ctk.CTkLabel(
            self.resultados,
            text="Selecione o mês e o ano para gerar o relatório.",
            font=("Arial", 16),
            text_color="#A9B8CC"
        )
        mensagem.pack(pady=40)

    # Limpa os resultados anteriores
    def limpar_resultados(self):

        for widget in self.resultados.winfo_children():
            widget.destroy()

    # Cria os cartões dos indicadores
    def criar_indicador(self, titulo, valor, linha, coluna):

        card = ctk.CTkFrame(
            self.resultados,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )

        card.grid(
            row=linha,
            column=coluna,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        texto_titulo = ctk.CTkLabel(
            card,
            text=titulo,
            font=("Arial", 14),
            text_color="#A9B8CC"
        )
        texto_titulo.pack(pady=(20, 10))

        texto_valor = ctk.CTkLabel(
            card,
            text=valor,
            font=("Arial", 22, "bold"),
            text_color="#F1F5F9"
        )
        texto_valor.pack(pady=(0, 20))

    # Consulta o banco e gera o relatório
    def gerar_relatorio(self):

        mes = self.mes.get().strip()
        ano = self.ano.get().strip()

        if not mes.isdigit() or not ano.isdigit():

            messagebox.showerror(
                "Dados inválidos",
                "Digite um mês e um ano válidos."
            )
            return

        mes = int(mes)
        ano = int(ano)

        if not 1 <= mes <= 12 or not 1900 <= ano <= 9999:

            messagebox.showerror(
                "Dados inválidos",
                "Mês ou ano inválido."
            )
            return

        referencia = f"{ano}-{mes:02d}-01"

        conexao = None
        cursor = None

        try:

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

            consulta = """
                SELECT
                    COALESCE(SUM(m.valor), 0) AS total_previsto,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN p.id_pagamento IS NOT NULL
                                THEN p.valor_pago
                                ELSE 0
                            END
                        ), 0
                    ) AS total_recebido,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN p.id_pagamento IS NULL
                                AND m.vencimento >= CURRENT_DATE
                                THEN m.valor
                                ELSE 0
                            END
                        ), 0
                    ) AS total_pendente,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN p.id_pagamento IS NULL
                                AND m.vencimento < CURRENT_DATE
                                THEN m.valor
                                ELSE 0
                            END
                        ), 0
                    ) AS total_vencido

                FROM mensalidades AS m

                LEFT JOIN pagamentos AS p
                    ON m.id_mensalidade = p.id_mensalidade

                WHERE m.referencia = %s;
            """

            cursor.execute(consulta, (referencia,))
            resultado = cursor.fetchone()

            total_previsto = Decimal(str(resultado["total_previsto"]))
            total_recebido = Decimal(str(resultado["total_recebido"]))
            total_pendente = Decimal(str(resultado["total_pendente"]))
            total_vencido = Decimal(str(resultado["total_vencido"]))

            if total_previsto == 0:

                self.limpar_resultados()

                messagebox.showinfo(
                    "Relatório",
                    "Nenhuma mensalidade encontrada para esse mês."
                )
                return

            taxa_recebimento = (
                total_recebido / total_previsto
            ) * 100

            self.exibir_resultado(
                mes,
                ano,
                total_previsto,
                total_recebido,
                total_pendente,
                total_vencido,
                taxa_recebimento
            )

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível gerar o relatório.\n\n{erro}"
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexao is not None:
                conexao.close()

    # Apresenta os indicadores na tela
    def exibir_resultado(
        self,
        mes,
        ano,
        previsto,
        recebido,
        pendente,
        vencido,
        taxa
    ):

        self.limpar_resultados()

        # Configuração das colunas
        self.resultados.grid_columnconfigure(0, weight=1)
        self.resultados.grid_columnconfigure(1, weight=1)

        # Referência
        referencia = ctk.CTkLabel(
            self.resultados,
            text=f"Referência: {mes:02d}/{ano}",
            font=("Arial", 18, "bold"),
            text_color="#F1F5F9"
        )

        referencia.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=10,
            pady=(5, 15)
        )

        # Cartões financeiros
        indicadores = [
            ("Total previsto", previsto, 1, 0),
            ("Total recebido", recebido, 1, 1),
            ("Total pendente", pendente, 2, 0),
            ("Total vencido", vencido, 2, 1)
        ]

        for titulo, valor, linha, coluna in indicadores:

            self.criar_indicador(
                titulo,
                f"R$ {valor:,.2f}",
                linha,
                coluna
            )

        # Taxa de recebimento
        taxa_frame = ctk.CTkFrame(
            self.resultados,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )

        taxa_frame.grid(
            row=3,
            column=0,
            columnspan=2,
            padx=10,
            pady=15,
            sticky="ew"
        )

        ctk.CTkLabel(
            taxa_frame,
            text="Taxa de recebimento",
            font=("Arial", 15),
            text_color="#A9B8CC"
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            taxa_frame,
            text=f"{taxa:.2f}%",
            font=("Arial", 28, "bold"),
            text_color="#34D399"
        ).pack(pady=(0, 15))


if __name__ == "__main__":

    app = RelatoriosGUI()
    app.mainloop()


