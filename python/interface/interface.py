
import customtkinter as ctk
import subprocess
import sys
from pathlib import Path
from tkinter import messagebox


# Caminho da pasta python do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent


# Configurações visuais
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class SistemaGestao(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Medeiros e Moreira | Gestão")
        self.geometry("1100x650")
        self.minsize(900, 550)

        self.processos = {}

        # Menu lateral
        self.menu_lateral = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0
        )
        self.menu_lateral.pack(side="left", fill="y")
        self.menu_lateral.pack_propagate(False)

        titulo = ctk.CTkLabel(
            self.menu_lateral,
            text="MEDEIROS\nE MOREIRA",
            font=("Arial", 23, "bold")
        )
        titulo.pack(pady=(35, 40))

        # Área principal
        self.area_principal = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )
        self.area_principal.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        # Botões do menu
        opcoes = [
            ("Início", None),

            ("Cadastrar cliente", "interface.clientes_gui"),
            ("Consultar clientes", "interface.consulta_clientes_gui"),
            ("Alterar cliente", "interface.alterar_cliente_gui"),
            ("Alterar status", "interface.status_cliente_gui"),

            ("Gerar mensalidades", "interface.mensalidades_gui"),
            ("Consultar mensalidades", "interface.consulta_mensalidades_gui"),

            ("Registrar pagamento", "interface.pagamentos_gui"),
            ("Consultar pagamentos", "interface.consulta_pagamentos_gui"),

            ("Inadimplentes", "interface.inadimplentes_gui"),

            ("Relatórios", "interface.relatorios_gui"),
            ("Histórico", "interface.historico_financeiro_gui")
        ]

        for nome, modulo in opcoes:

            botao = ctk.CTkButton(
                self.menu_lateral,
                text=nome,
                height=36,
                anchor="w",
                command=lambda n=nome, m=modulo: self.abrir_tela(n, m)
            )

            botao.pack(
                fill="x",
                padx=15,
                pady=3
            )

        self.mostrar_inicio()

    def limpar_area(self):
        for widget in self.area_principal.winfo_children():
            widget.destroy()

    def mostrar_inicio(self):
        self.limpar_area()

        titulo = ctk.CTkLabel(
            self.area_principal,
            text="Painel de Controle",
            font=("Arial", 28, "bold")
        )
        titulo.pack(anchor="w", pady=(15, 25))

        mensagem = ctk.CTkLabel(
            self.area_principal,
            text=(
                "Bem-vindo ao Sistema de Gestão\n"
                "Medeiros e Moreira"
            ),
            font=("Arial", 18)
        )
        mensagem.pack(anchor="w", pady=10)

        descricao = ctk.CTkLabel(
            self.area_principal,
            text=(
                "Utilize o menu lateral para acessar as "
                "funcionalidades do sistema."
            ),
            font=("Arial", 14)
        )
        descricao.pack(anchor="w", pady=10)

    def abrir_tela(self, nome, modulo):

        if nome == "Início":
            self.mostrar_inicio()
            return

        if modulo is None:
            messagebox.showinfo(
                nome,
                "Esta funcionalidade ainda está em desenvolvimento."
            )
            return

        try:
            processo = self.processos.get(modulo)

            # Verifica se a tela já está aberta
            if processo is not None and processo.poll() is None:
                messagebox.showinfo(
                    "Aviso",
                    f"A tela '{nome}' já está aberta."
                )
                return

            # Abre a tela correspondente
            processo = subprocess.Popen(
                [sys.executable, "-m", modulo],
                cwd=str(PASTA_PYTHON)
            )

            self.processos[modulo] = processo

        except Exception as erro:
            messagebox.showerror(
                "Erro ao abrir tela",
                f"Não foi possível abrir {nome}.\n\n{erro}"
            )


if __name__ == "__main__":
    app = SistemaGestao()
    app.mainloop()

