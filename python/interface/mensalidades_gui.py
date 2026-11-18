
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

class GerarMensalidades(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.criar_tela()

    def criar_tela(self):

        titulo = ctk.CTkLabel(
            self,
            text="Geração de Mensalidades",
            font=("Arial", 26, "bold")
        )
        titulo.pack(anchor="w", pady=(10, 20))

        hoje = date.today()

        referencia = ctk.CTkLabel(
            self,
            text=f"Referência: {hoje.strftime('%m/%Y')}",
            font=("Arial", 18, "bold")
        )
        referencia.pack(anchor="w", pady=10)

        descricao = ctk.CTkLabel(
            self,
            text=(
                "Esta operação irá gerar as mensalidades do mês atual "
                "para todos os clientes ativos.\n\n"
                "Mensalidades já existentes não serão duplicadas."
            ),
            font=("Arial", 14),
            justify="left"
        )
        descricao.pack(anchor="w", pady=15)

        self.resultado = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 14),
            justify="left"
        )
        self.resultado.pack(anchor="w", pady=15)

        ctk.CTkButton(
            self,
            text="Gerar mensalidades",
            width=220,
            height=45,
            command=self.gerar
        ).pack(anchor="w", pady=15)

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

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Medeiros e Moreira | Mensalidades")
    app.geometry("900x550")

    tela = GerarMensalidades(app)
    tela.pack(fill="both", expand=True, padx=30, pady=20)

    app.mainloop()
