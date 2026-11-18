class OperacaoCancelada(Exception):
    """Indica que o usuário cancelou a operação."""
    pass


def solicitar_input(mensagem):
    """Recebe uma informação ou permite voltar ao menu."""

    valor = input(mensagem)

    if valor.strip() == "0":
        raise OperacaoCancelada

    return valor
