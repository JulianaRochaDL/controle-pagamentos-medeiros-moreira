
import customtkinter as ctk


# Configurações visuais
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class SistemaGestao(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Medeiros e Moreira | Gestão")
        self.geometry("1100x650")
        self.minsize(900, 550)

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

        self.mostrar_inicio()

        # Botões do menu
        opcoes = [
            "Início",
            "Clientes",
            "Mensalidades",
            "Pagamentos",
            "Inadimplência",
            "Relatórios",
            "Histórico"
        ]

        for opcao in opcoes:
            botao = ctk.CTkButton(
                self.menu_lateral,
                text=opcao,
                height=40,
                command=lambda nome=opcao: self.abrir_tela(nome)
            )
            botao.pack(fill="x", padx=15, pady=5)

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
            text="Bem-vindo ao Sistema de Gestão\nMedeiros e Moreira",
            font=("Arial", 18)
        )
        mensagem.pack(anchor="w", pady=10)

    def abrir_tela(self, nome):
        if nome == "Início":
            self.mostrar_inicio()
            return

        self.limpar_area()

        titulo = ctk.CTkLabel(
            self.area_principal,
            text=nome,
            font=("Arial", 28, "bold")
        )
        titulo.pack(anchor="w", pady=20)

        mensagem = ctk.CTkLabel(
            self.area_principal,
            text=f"Área de {nome} em desenvolvimento.",
            font=("Arial", 16)
        )
        mensagem.pack(anchor="w", pady=10)


if __name__ == "__main__":
    app = SistemaGestao()
    app.mainloop()
