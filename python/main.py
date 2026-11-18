
import mysql.connector

from clientes import (
    cadastrar_cliente,
    consultar_cliente,
    alterar_cliente,
    alterar_status_cliente,
    consultar_clientes_por_status
)

from mensalidades import (
    gerar_mensalidades,
    consultar_mensalidades,
    consultar_inadimplentes,
    relatorio_financeiro_mensal,
    consultar_historico_financeiro,
    excluir_mensalidade
)

from pagamentos import (
    registrar_pagamento,
    consultar_pagamentos_periodo
)

from importar_clientes import importar_clientes_excel

from exportar_clientes import exportar_clientes_excel

from entrada import OperacaoCancelada


def menu():
    while True:

        print("\n================================")
        print("     CONTROLE DE PAGAMENTOS")
        print("       MEDEIROS E MOREIRA")
        print("================================")

        print("\n1 - Cadastrar cliente")
        print("2 - Consultar cliente")
        print("3 - Alterar dados do cliente")
        print("4 - Gerar mensalidades do mês")
        print("5 - Consultar situação das mensalidades")
        print("6 - Registrar pagamento")
        print("7 - Consultar clientes inadimplentes")
        print("8 - Relatório financeiro mensal")
        print("9 - Histórico financeiro do cliente")
        print("10 - Excluir mensalidade não paga")
        print("11 - Inativar / Reativar cliente")
        print("12 - Consultar clientes ativos e inativos")
        print("13 - Consultar pagamentos por período")
        print("14 - Importar clientes do Excel")
        print("15 - Exportar clientes do MySQL para Excel")
        print("0 - Sair")

        opcao = input("\nEscolha uma opção: ")

        try:

            if opcao == "1":
                cadastrar_cliente()

            elif opcao == "2":
                consultar_cliente()

            elif opcao == "3":
                alterar_cliente()

            elif opcao == "4":
                gerar_mensalidades()

            elif opcao == "5":
                consultar_mensalidades()

            elif opcao == "6":
                registrar_pagamento()

            elif opcao == "7":
                consultar_inadimplentes()

            elif opcao == "8":
                relatorio_financeiro_mensal()

            elif opcao == "9":
                consultar_historico_financeiro()

            elif opcao == "10":
                excluir_mensalidade()

            elif opcao == "11":
                alterar_status_cliente()

            elif opcao == "12":
                consultar_clientes_por_status()

            elif opcao == "13":
                consultar_pagamentos_periodo()

            elif opcao == "14":
                importar_clientes_excel()

            elif opcao == "15":
                exportar_clientes_excel()

            elif opcao == "0":
                print("\nEncerrando o sistema...")
                break

            else:
                print("\nOpção inválida!")

        except OperacaoCancelada:
            print("\nOperação cancelada.")
            print("Voltando ao menu principal...")

        except KeyboardInterrupt:
            print("\n\nOperação interrompida.")
            print("Voltando ao menu principal...")

        except mysql.connector.Error as erro:
            print("\nErro no banco de dados:")
            print(erro)

        except ValueError as erro:
            print("\nDados inválidos:")
            print(erro)

        except Exception as erro:
            print("\nOcorreu um erro inesperado:")
            print(erro)


if __name__ == "__main__":
    menu()

