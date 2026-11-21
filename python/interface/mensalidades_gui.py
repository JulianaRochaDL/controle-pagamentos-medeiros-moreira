import customtkinter as ctk
import mysql.connector
import calendar

from tkinter import messagebox
from datetime import date

import sys
from pathlib import Path

PASTA_PYTHON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_PYTHON))

from conexao import conectar

class GerarMensalidades(ctk.CTkScrollableFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#111827",
            scrollbar_button_color="#263B59",
            scrollbar_button_hover_color="#3478C5"
        )

        self.criar_tela()

    def criar_tela(self):

        CARTAO = "#1C2B40"
        BORDA = "#2C405B"
        AZUL = "#3478C5"
        AZUL_HOVER = "#438DDC"
        TEXTO = "#F1F5F9"
        SECUNDARIA = "#A9B8CC"

        hoje = date.today()

        # Título
        ctk.CTkLabel(
            self,
            text="Geração de Mensalidades",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self,
            text="Gere as mensalidades dos clientes ativos de forma automática",
            font=("Arial", 14),
            text_color=SECUNDARIA
        ).pack(anchor="w", pady=(0, 22))

        # Cartão de referência
        referencia_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        referencia_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            referencia_card,
            text="Mês de referência",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 5))

        ctk.CTkLabel(
            referencia_card,
            text=hoje.strftime("%m/%Y"),
            font=("Arial", 30, "bold"),
            text_color="#438DDC"
        ).pack(anchor="w", padx=20, pady=(0, 18))

        # Cartão de orientações
        orientacao_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        orientacao_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            orientacao_card,
            text="Como funciona a geração?",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 8))

        orientacoes = [
            "Serão consideradas somente as pessoas com cadastro ativo.",
            "O vencimento seguirá o dia definido no cadastro de cada cliente.",
            "Se o mês não tiver o dia escolhido, será utilizado seu último dia.",
            "Mensalidades já existentes não serão duplicadas."
        ]

        for item in orientacoes:
            linha = ctk.CTkFrame(
                orientacao_card,
                fg_color="transparent"
            )
            linha.pack(fill="x", padx=20, pady=3)

            ctk.CTkLabel(
                linha,
                text="•",
                font=("Arial", 16, "bold"),
                text_color="#438DDC"
            ).pack(side="left", padx=(0, 10))

            ctk.CTkLabel(
                linha,
                text=item,
                font=("Arial", 13),
                text_color=SECUNDARIA,
                justify="left",
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            orientacao_card,
            text="A operação não altera mensalidades de meses anteriores.",
            font=("Arial", 12, "italic"),
            text_color=SECUNDARIA
        ).pack(anchor="w", padx=20, pady=(8, 12))

        # Resultado da geração
        resultado_card = ctk.CTkFrame(
            self,
            fg_color=CARTAO,
            corner_radius=14,
            border_width=1,
            border_color=BORDA
        )
        resultado_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            resultado_card,
            text="Resultado da operação",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=20, pady=(18, 8))

        self.resultado = ctk.CTkLabel(
            resultado_card,
            text="Aguardando geração das mensalidades.",
            font=("Arial", 13),
            text_color=SECUNDARIA,
            justify="left",
            anchor="w"
        )
        self.resultado.pack(
            fill="x",
            padx=20,
            pady=(5, 18)
        )

        # Botão de geração
        ctk.CTkButton(
            self,
            text="Gerar mensalidades",
            width=220,
            height=42,
            fg_color=AZUL,
            hover_color=AZUL_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            font=("Arial", 14, "bold"),
            command=self.gerar
        ).pack(anchor="w", pady=(0, 10))

    def gerar(self):

        confirmar = messagebox.askyesno(
            "Confirmar geração",
            "Deseja gerar as mensalidades do mês atual "
            "para todos os clientes ativos?"
        )

        if not confirmar:
            return

        conexao = None
        cursor = None

        try:
            hoje = date.today()

            referencia = date(
                hoje.year,
                hoje.month,
                1
            )

            ultimo_dia = calendar.monthrange(
                hoje.year,
                hoje.month
            )[1]

            conexao = conectar()
            cursor = conexao.cursor()

            cursor.execute("""
                SELECT
                    id_cliente,
                    dia_vencimento,
                    valor_mensal
                FROM clientes
                WHERE status_cliente = 'Ativo';
            """)

            clientes = cursor.fetchall()

            if not clientes:
                messagebox.showinfo(
                    "Sem clientes ativos",
                    "Não existem clientes ativos para gerar mensalidades."
                )
                return

            quantidade = 0
            existentes = 0

            for cliente in clientes:

                id_cliente = cliente[0]
                dia_vencimento = cliente[1]
                valor = cliente[2]

                dia = min(dia_vencimento, ultimo_dia)

                vencimento = date(
                    hoje.year,
                    hoje.month,
                    dia
                )

                cursor.execute("""
                    SELECT id_mensalidade
                    FROM mensalidades
                    WHERE id_cliente = %s
                    AND referencia = %s;
                """, (id_cliente, referencia))

                if cursor.fetchone():
                    existentes += 1
                    continue

                cursor.execute("""
                    INSERT INTO mensalidades (
                        id_cliente,
                        referencia,
                        vencimento,
                        valor
                    )
                    VALUES (%s, %s, %s, %s);
                """, (
                    id_cliente,
                    referencia,
                    vencimento,
                    valor
                ))

                quantidade += 1

            conexao.commit()

            mensagem = (
                "Geração concluída com sucesso!\n\n"
                f"Referência: {referencia.strftime('%m/%Y')}\n"
                f"Mensalidades geradas: {quantidade}\n"
                f"Já existentes: {existentes}"
            )

            self.resultado.configure(text=mensagem)

            messagebox.showinfo(
                "Geração concluída",
                mensagem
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


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Mensalidades")
    app.geometry("1000x700")
    app.configure(fg_color="#111827")

    tela = GerarMensalidades(app)
    tela.pack(fill="both", expand=True, padx=25, pady=20)

    app.mainloop()
