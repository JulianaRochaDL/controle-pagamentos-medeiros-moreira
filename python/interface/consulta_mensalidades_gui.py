import sys
from pathlib import Path

# Localiza a pasta principal do projeto Python
PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

import customtkinter as ctk
import mysql.connector

from tkinter import messagebox
from conexao import conectar


class ConsultaMensalidades(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()
        self.consultar()

    
    def criar_tela(self):

        # Cabeçalho
        ctk.CTkLabel(
            self,
            text="Consulta de Mensalidades",
            font=("Arial", 26, "bold"),
            text_color="#F1F5F9"
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self,
            text="Consulte pagamentos, vencimentos e situação das mensalidades",
            font=("Arial", 14),
            text_color="#A9B8CC"
        ).pack(anchor="w", pady=(0, 20))

        # Cartão de filtros
        filtros_card = ctk.CTkFrame(
            self,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )
        filtros_card.pack(fill="x", pady=10)

        ctk.CTkLabel(
            filtros_card,
            text="Filtrar mensalidades",
            font=("Arial", 16, "bold"),
            text_color="#F1F5F9"
        ).pack(anchor="w", padx=18, pady=(15, 10))

        filtros = ctk.CTkFrame(
            filtros_card,
            fg_color="transparent"
        )
        filtros.pack(fill="x", padx=18, pady=(0, 18))

        self.pesquisa = ctk.CTkEntry(
            filtros,
            placeholder_text="Pesquisar pelo nome do cliente...",
            height=40,
            fg_color="#263B59",
            border_color="#2C405B",
            text_color="#F1F5F9",
            placeholder_text_color="#A9B8CC"
        )
        self.pesquisa.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.filtro = ctk.CTkComboBox(
            filtros,
            values=["Todas", "Pago", "Pendente", "Vencido"],
            width=150,
            height=40,
            fg_color="#263B59",
            border_color="#2C405B",
            button_color="#3478C5",
            button_hover_color="#438DDC",
            text_color="#F1F5F9",
            dropdown_fg_color="#1C2B40",
            dropdown_hover_color="#263B59",
            dropdown_text_color="#F1F5F9"
        )
        self.filtro.pack(side="left", padx=(0, 10))
        self.filtro.set("Todas")

        ctk.CTkButton(
            filtros,
            text="Pesquisar",
            width=115,
            height=40,
            fg_color="#3478C5",
            hover_color="#438DDC",
            command=self.consultar
        ).pack(side="left")

        ctk.CTkButton(
            filtros,
            text="Limpar",
            width=90,
            height=40,
            fg_color="#40536D",
            hover_color="#526985",
            command=self.limpar
        ).pack(side="left", padx=(10, 0))

        # Cartão de resumo
        resumo_card = ctk.CTkFrame(
            self,
            fg_color="#1C2B40",
            corner_radius=12,
            border_width=1,
            border_color="#2C405B"
        )
        resumo_card.pack(fill="x", pady=15)

        ctk.CTkLabel(
            resumo_card,
            text="Resumo dos resultados",
            font=("Arial", 15, "bold"),
            text_color="#F1F5F9"
        ).pack(anchor="w", padx=18, pady=(12, 5))

        self.resumo = ctk.CTkLabel(
            resumo_card,
            text="",
            font=("Arial", 13),
            text_color="#A9B8CC",
            justify="left",
            wraplength=1100
        )
        self.resumo.pack(anchor="w", padx=18, pady=(5, 15))

        # Título da listagem
        ctk.CTkLabel(
            self,
            text="Mensalidades encontradas",
            font=("Arial", 17, "bold"),
            text_color="#F1F5F9"
        ).pack(anchor="w", pady=(10, 5))

        # Área de resultados
        self.resultados = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )
        self.resultados.pack(
            fill="both",
            expand=True,
            pady=(5, 15)
        )

    def consultar(self):

        # Limpa os resultados anteriores
        for widget in self.resultados.winfo_children():
            widget.destroy()

        conexao = None
        cursor = None

        try:

            conexao = conectar()
            cursor = conexao.cursor(dictionary=True)

            consulta = """
                SELECT
                    c.nome,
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

                FROM mensalidades AS m

                INNER JOIN clientes AS c
                    ON m.id_cliente = c.id_cliente

                LEFT JOIN pagamentos AS p
                    ON m.id_mensalidade = p.id_mensalidade

                WHERE 1 = 1
            """

            parametros = []

            # Pesquisa pelo nome
            nome = self.pesquisa.get().strip()

            if nome:
                consulta += " AND c.nome LIKE %s"
                parametros.append(f"%{nome}%")

            # Filtro por situação
            situacao = self.filtro.get()

            if situacao != "Todas":

                consulta += """
                    AND (
                        CASE
                            WHEN p.id_pagamento IS NOT NULL
                                THEN 'Pago'
                            WHEN m.vencimento < CURRENT_DATE
                                THEN 'Vencido'
                            ELSE 'Pendente'
                        END
                    ) = %s
                """

                parametros.append(situacao)

            consulta += """
                ORDER BY m.vencimento DESC, c.nome
            """

            cursor.execute(consulta, tuple(parametros))
            mensalidades = cursor.fetchall()

            # Verifica se existem registros
            if not mensalidades:

                self.resumo.configure(
                    text="Nenhuma mensalidade encontrada."
                )

                ctk.CTkLabel(
                    self.resultados,
                    text="Não existem registros para os filtros informados."
                ).pack(pady=20)

                return

            # Calcula o resumo
            total = len(mensalidades)

            pagas = sum(
                1 for m in mensalidades
                if m["situacao"] == "Pago"
            )

            pendentes = sum(
                1 for m in mensalidades
                if m["situacao"] == "Pendente"
            )

            vencidas = sum(
                1 for m in mensalidades
                if m["situacao"] == "Vencido"
            )

            # Soma dos valores por situação
            valor_pendente = sum(
                (m["valor"] or 0) for m in mensalidades
                if m["situacao"] == "Pendente"
            )

            valor_vencido = sum(
                (m["valor"] or 0) for m in mensalidades
                if m["situacao"] == "Vencido"
            )

            valor_pago = sum(
                (m["valor_pago"] or 0) for m in mensalidades
                if m["situacao"] == "Pago"
            )

            valor_total = sum(
                (m["valor"] or 0) for m in mensalidades
            )

            def moeda(valor):
                return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

            self.resumo.configure(
                text=(
                    f"Total: {total} ({moeda(valor_total)})    |    "
                    f"Pagas: {pagas} ({moeda(valor_pago)})    |    "
                    f"Pendentes: {pendentes} ({moeda(valor_pendente)})    |    "
                    f"Vencidas: {vencidas} ({moeda(valor_vencido)})"
                )
            )

            # Exibe cada mensalidade
            for mensalidade in mensalidades:

                card = ctk.CTkFrame(
                    self.resultados,
                    fg_color="#1C2B40",
                    corner_radius=10,
                    border_width=1,
                    border_color="#2C405B"
                )
                card.pack(
                    fill="x",
                    padx=8,
                    pady=6
                )

                texto = (
                    f"Cliente: {mensalidade['nome']}\n"
                    f"Referência: "
                    f"{mensalidade['referencia'].strftime('%m/%Y')}\n"
                    f"Vencimento: {mensalidade['vencimento']}\n"
                    f"Valor: R$ {mensalidade['valor']:.2f}\n"
                    f"Situação: {mensalidade['situacao']}"
                )

                if mensalidade["situacao"] == "Pago":

                    texto += (
                        f"\nData do pagamento: "
                        f"{mensalidade['data_pagamento']}\n"
                        f"Valor pago: R$ "
                        f"{mensalidade['valor_pago']:.2f}\n"
                        f"Forma de pagamento: "
                        f"{mensalidade['forma_pagamento']}"
                    )

                ctk.CTkLabel(
                    card,
                    text=texto,
                    justify="left",
                    anchor="w",
                    font=("Arial", 13),
                    text_color="#F1F5F9"
                ).pack(
                    fill="x",
                    padx=15,
                    pady=12
                )

        except mysql.connector.Error as erro:

            messagebox.showerror(
                "Erro no banco de dados",
                str(erro)
            )

        except Exception as erro:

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

        self.pesquisa.delete(0, "end")
        self.filtro.set("Todas")
        self.consultar()


# Execução independente para teste
if __name__ == "__main__":

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Consulta de mensalidades")
    app.geometry("1100x700")
    app.configure(fg_color="#111827")

    area_externa = ctk.CTkScrollableFrame(
        app,
        fg_color="#111827",
        scrollbar_button_color="#263B59",
        scrollbar_button_hover_color="#3478C5"
    )
    area_externa.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=5
    )

    tela = ConsultaMensalidades(area_externa)
    tela.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    app.mainloop()
