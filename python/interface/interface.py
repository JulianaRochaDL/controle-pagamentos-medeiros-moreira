import customtkinter as ctk
import subprocess
import sys
import os
import runpy
from pathlib import Path
from tkinter import messagebox

# Caminho da pasta python do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent

# Adiciona a pasta python ao caminho de importação
sys.path.insert(0, str(PASTA_PYTHON))

# Importação da conexão com o banco
from conexao import conectar

# Configurações visuais
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Caminho da pasta python do projeto
PASTA_PYTHON = Path(__file__).resolve().parent.parent

# Configurações visuais
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Paleta de cores
FUNDO = "#111827"
MENU = "#172338"
MENU_HOVER = "#263B59"
AZUL = "#3478C5"
AZUL_HOVER = "#438DDC"
TEXTO = "#F1F5F9"
TEXTO_SECUNDARIO = "#A9B8CC"
CARTAO = "#1C2B40"
BORDA = "#2C405B"


class SistemaGestao(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Medeiros e Moreira | Gestão")
        self.geometry("1200x720")
        self.minsize(1000, 600)

        self.processos = {}
        self.botoes_menu = {}
        self.botao_ativo = None

        self.configure(fg_color=FUNDO)

        # Menu lateral
        self.menu_lateral = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=MENU
        )
        self.menu_lateral.pack(side="left", fill="y")
        self.menu_lateral.pack_propagate(False)

        # Identidade visual
        titulo = ctk.CTkLabel(
            self.menu_lateral,
            text="MEDEIROS\nE MOREIRA",
            font=("Arial", 24, "bold"),
            text_color=TEXTO,
            justify="left"
        )
        titulo.pack(anchor="w", padx=25, pady=(35, 5))

        subtitulo = ctk.CTkLabel(
            self.menu_lateral,
            text="GESTÃO DE BENEFÍCIOS",
            font=("Arial", 10, "bold"),
            text_color=TEXTO_SECUNDARIO
        )
        subtitulo.pack(anchor="w", padx=26, pady=(0, 30))

        # Menu com rolagem
        self.menu_opcoes = ctk.CTkScrollableFrame(
            self.menu_lateral,
            fg_color="transparent",
            scrollbar_button_color=MENU_HOVER,
            scrollbar_button_hover_color=AZUL
        )
        self.menu_opcoes.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        # Área principal com rolagem
        self.area_principal = ctk.CTkScrollableFrame(
            self,
            corner_radius=0,
            fg_color=FUNDO,
            scrollbar_fg_color="#111827",
            scrollbar_button_color="#2C405B",
            scrollbar_button_hover_color="#3478C5"
        )

        self.area_principal.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Opções do menu
        opcoes = [
            ("Início", None),

            ("CLIENTES", "titulo"),

            ("Cadastrar cliente", "interface.clientes_gui"),
            ("Consultar clientes", "interface.consulta_clientes_gui"),
            ("Alterar cliente", "interface.alterar_cliente_gui"),
            ("Alterar status", "interface.status_cliente_gui"),

            ("FINANCEIRO", "titulo"),

            ("Gerar mensalidades", "interface.mensalidades_gui"),
            ("Consultar mensalidades", "interface.consulta_mensalidades_gui"),
            ("Registrar pagamento", "interface.pagamentos_gui"),
            ("Consultar pagamentos", "interface.consulta_pagamentos_gui"),
            ("Inadimplentes", "interface.inadimplentes_gui"),

            ("GESTÃO", "titulo"),

            ("Relatórios", "interface.relatorios_gui"),
            ("Histórico", "interface.historico_financeiro_gui")
        ]

        for nome, modulo in opcoes:

            # Títulos de organização do menu
            if modulo == "titulo":
                ctk.CTkLabel(
                    self.menu_opcoes,
                    text=nome,
                    font=("Arial", 11, "bold"),
                    text_color="#71849E"
                ).pack(anchor="w", padx=12, pady=(15, 6))

                continue

            botao = ctk.CTkButton(
                self.menu_opcoes,
                text=nome,
                height=39,
                anchor="w",
                corner_radius=8,
                font=("Arial", 13),
                fg_color="transparent",
                hover_color=MENU_HOVER,
                text_color=TEXTO,
                command=lambda n=nome, m=modulo:
                    self.abrir_tela(n, m)
            )

            botao.pack(
                fill="x",
                padx=3,
                pady=3
            )

            self.botoes_menu[nome] = botao

        # Rodapé do menu
        rodape = ctk.CTkLabel(
            self.menu_lateral,
            text="Sistema de Gestão\nMedeiros e Moreira",
            font=("Arial", 10),
            text_color="#71849E",
            justify="left"
        )
        rodape.pack(anchor="w", padx=22, pady=18)

        self.mostrar_inicio()

    def obter_indicadores(self):

        conexao = conectar()
        cursor = None

        try:
            cursor = conexao.cursor()

            consulta = """
                SELECT

                    (
                        SELECT COUNT(*)
                        FROM clientes
                        WHERE status_cliente = 'Ativo'
                    ) AS clientes_ativos,

                    (
                        SELECT COALESCE(SUM(valor_pago), 0)
                        FROM pagamentos
                        WHERE MONTH(data_pagamento) = MONTH(CURRENT_DATE())
                        AND YEAR(data_pagamento) = YEAR(CURRENT_DATE())
                    ) AS recebido_mes,

                    (
                        SELECT COALESCE(SUM(m.valor), 0)
                        FROM mensalidades m
                        LEFT JOIN pagamentos p
                            ON m.id_mensalidade = p.id_mensalidade
                        WHERE p.id_pagamento IS NULL
                        AND m.vencimento >= CURRENT_DATE()
                    ) AS pendente,

                    (
                        SELECT COALESCE(SUM(m.valor), 0)
                        FROM mensalidades m
                        LEFT JOIN pagamentos p
                            ON m.id_mensalidade = p.id_mensalidade
                        WHERE p.id_pagamento IS NULL
                        AND m.vencimento < CURRENT_DATE()
                    ) AS vencido
            """

            cursor.execute(consulta)
            resultado = cursor.fetchone()

            return resultado

        finally:
            if cursor is not None:
                cursor.close()

            if conexao is not None and conexao.is_connected():
                conexao.close()

    def limpar_area(self):
        for widget in self.area_principal.winfo_children():
            widget.destroy()

    def selecionar_menu(self, nome):

        # Remove o destaque anterior
        for botao in self.botoes_menu.values():
            botao.configure(
                fg_color="transparent",
                text_color=TEXTO
            )

        # Destaca a opção selecionada
        if nome in self.botoes_menu:
            self.botoes_menu[nome].configure(
                fg_color=AZUL,
                hover_color=AZUL_HOVER,
                text_color="#FFFFFF"
            )

        self.botao_ativo = nome

    def mostrar_inicio(self):

        self.limpar_area()
        self.selecionar_menu("Início")

        # Cabeçalho
        cabecalho = ctk.CTkFrame(
            self.area_principal,
            fg_color="transparent"
        )
        cabecalho.pack(
            fill="x",
            padx=40,
            pady=(35, 20)
        )

        titulo = ctk.CTkLabel(
            cabecalho,
            text="Painel de Controle",
            font=("Arial", 28, "bold"),
            text_color=TEXTO
        )
        titulo.pack(anchor="w")

        descricao = ctk.CTkLabel(
            cabecalho,
            text="Sistema de gestão da Medeiros e Moreira",
            font=("Arial", 14),
            text_color=TEXTO_SECUNDARIO
        )
        descricao.pack(anchor="w", pady=(8, 0))

        # Cartão de boas-vindas
        boas_vindas = ctk.CTkFrame(
            self.area_principal,
            fg_color=CARTAO,
            corner_radius=15,
            border_width=1,
            border_color=BORDA
        )
        boas_vindas.pack(
            fill="x",
            padx=40,
            pady=(10, 25)
        )

        ctk.CTkLabel(
            boas_vindas,
            text="Olá! Seja bem-vindo(a)!",
            font=("Arial", 21, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=25, pady=(22, 8))

        ctk.CTkLabel(
            boas_vindas,
            text=(
                "Gerencie clientes, mensalidades e pagamentos "
                "em um só lugar.\n"
                "Utilize o menu lateral ou os atalhos abaixo "
                "para acessar as funcionalidades."
            ),
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO,
            justify="left"
        ).pack(anchor="w", padx=25, pady=(0, 22))

        # Seção de atalhos
        ctk.CTkLabel(
            self.area_principal,
            text="Acesso rápido",
            font=("Arial", 20, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=40, pady=(5, 15))

        grade = ctk.CTkFrame(
            self.area_principal,
            fg_color="transparent"
        )
        grade.pack(fill="x", padx=40)

        grade.grid_columnconfigure((0, 1), weight=1)

        atalhos = [
            (
                "Cadastrar cliente",
                "Adicionar um novo cliente ao sistema",
                "interface.clientes_gui"
            ),
            (
                "Registrar pagamento",
                "Registrar o pagamento de uma mensalidade",
                "interface.pagamentos_gui"
            ),
            (
                "Consultar inadimplentes",
                "Visualizar clientes com pagamentos em atraso",
                "interface.inadimplentes_gui"
            ),
            (
                "Relatórios financeiros",
                "Acompanhar os resultados financeiros",
                "interface.relatorios_gui"
            )
        ]

        for indice, (nome, descricao, modulo) in enumerate(atalhos):

            linha = indice // 2
            coluna = indice % 2

            cartao = ctk.CTkFrame(
                grade,
                fg_color=CARTAO,
                corner_radius=12,
                border_width=1,
                border_color=BORDA
            )
            cartao.grid(
                row=linha,
                column=coluna,
                sticky="nsew",
                padx=7,
                pady=9
            )

            ctk.CTkLabel(
                cartao,
                text=nome,
                font=("Arial", 15, "bold"),
                text_color=TEXTO
            ).pack(anchor="w", padx=18, pady=(17, 5))

            ctk.CTkLabel(
                cartao,
                text=descricao,
                font=("Arial", 13),
                text_color=TEXTO_SECUNDARIO,
                wraplength=300,
                justify="left"
            ).pack(anchor="w", padx=18, pady=(0, 12))

            ctk.CTkButton(
                cartao,
                text="Acessar funcionalidade",
                height=38,
                corner_radius=8,
                fg_color=AZUL,
                hover_color=AZUL_HOVER,
                font=("Arial", 12, "bold"),
                command=lambda n=nome, m=modulo:
                    self.abrir_tela(n, m)
            ).pack(anchor="w", padx=18, pady=(0, 20))

        # Indicadores financeiros
        ctk.CTkLabel(
            self.area_principal,
            text="Indicadores financeiros",
            font=("Arial", 20, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", padx=40, pady=(25, 12))

        # Consulta os dados do banco
        try:
            dados = self.obter_indicadores()

            clientes_ativos = dados[0]
            recebido_mes = dados[1]
            pendente = dados[2]
            vencido = dados[3]

            def formatar_moeda(valor):
                return (
                    f"R$ {float(valor or 0):,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", ".")
                )

            indicadores = [
                ("Clientes ativos", str(clientes_ativos), AZUL),
                ("Recebido no mês", formatar_moeda(recebido_mes), "#3BAA79"),
                ("Mensalidades pendentes", formatar_moeda(pendente), "#D6A441"),
                ("Inadimplência", formatar_moeda(vencido), "#D96B6B")
            ]

            erro_indicadores = None

        except Exception as erro:
            indicadores = [
                ("Clientes ativos", "Indisponível", AZUL),
                ("Recebido no mês", "Indisponível", "#3BAA79"),
                ("Mensalidades pendentes", "Indisponível", "#D6A441"),
                ("Inadimplência", "Indisponível", "#D96B6B")
            ]

            erro_indicadores = erro

        # Grade dos indicadores
        grade_indicadores = ctk.CTkFrame(
            self.area_principal,
            fg_color="transparent"
        )

        grade_indicadores.pack(
            fill="x",
            padx=33,
            pady=(0, 30)
        )

        for coluna in range(4):
            grade_indicadores.grid_columnconfigure(coluna, weight=1)

        for indice, (nome, valor, cor) in enumerate(indicadores):

            cartao = ctk.CTkFrame(
                grade_indicadores,
                fg_color=CARTAO,
                corner_radius=12,
                border_width=1,
                border_color=BORDA
            )

            cartao.grid(
                row=0,
                column=indice,
                sticky="nsew",
                padx=7,
                pady=7
            )

            ctk.CTkLabel(
                cartao,
                text=nome,
                font=("Arial", 12),
                text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=15, pady=(17, 8))

            ctk.CTkLabel(
                cartao,
                text=valor,
                font=("Arial", 17, "bold"),
                text_color=cor
            ).pack(anchor="w", padx=15, pady=(0, 18))

        if erro_indicadores:
            ctk.CTkLabel(
                self.area_principal,
                text="Não foi possível carregar os indicadores. "
                    "Verifique a conexão com o banco de dados.",
                font=("Arial", 12),
                text_color="#D96B6B"
            ).pack(anchor="w", padx=40, pady=(0, 15))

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

                self.selecionar_menu(nome)

                messagebox.showinfo(
                    "Aviso",
                    f"A tela '{nome}' já está aberta."
                )
                return

            
            # Abre a tela correspondente
            if getattr(sys, "frozen", False):
                comando = [sys.executable, "--tela", modulo]
            else:
                comando = [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--tela",
                    modulo
                ]

            processo = subprocess.Popen(
                comando,
                cwd=str(PASTA_PYTHON)
            )

            self.processos[modulo] = processo

            self.selecionar_menu(nome)

        except Exception as erro:

            messagebox.showerror(
                "Erro ao abrir tela",
                f"Não foi possível abrir {nome}.\n\n{erro}"
            )

if __name__ == "__main__":

    if len(sys.argv) >= 3 and sys.argv[1] == "--tela":

        modulo = sys.argv[2]

        runpy.run_module(modulo, run_name="__main__")

    else:

        app = SistemaGestao()
        app.mainloop()
