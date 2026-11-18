
from pathlib import Path
from threading import Timer, Lock
from time import sleep
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from importar_clientes import importar_clientes_excel


# Localizar a planilha
PASTA_PROJETO = Path(__file__).resolve().parent.parent

CAMINHO_PLANILHA = (
    PASTA_PROJETO / "dados" / "entrada" / "clientes.xlsx"
).resolve()


# Configurações do monitor
temporizador = None
bloqueio = Lock()
bloqueio_importacao = Lock()


def sincronizar():
    """Executa a importação após a planilha estabilizar."""

    global temporizador

    with bloqueio_importacao:
        try:
            if not CAMINHO_PLANILHA.exists():
                print("Planilha não encontrada.")
                return

            # Aguarda o arquivo terminar de ser salvo
            tamanho_anterior = -1

            for tentativa in range(10):
                sleep(1)

                tamanho_atual = CAMINHO_PLANILHA.stat().st_size

                if tamanho_atual == tamanho_anterior:
                    break

                tamanho_anterior = tamanho_atual

            print("\nAlteração detectada no Excel.")
            print("Iniciando sincronização...")

            importar_clientes_excel()

            print("Verificação concluída.")

        except Exception as erro:
            print(f"Erro na sincronização automática: {erro}")


class MonitorClientes(FileSystemEventHandler):

    def verificar_evento(self, caminho):
        global temporizador

        if Path(caminho).resolve() != CAMINHO_PLANILHA:
            return

        with bloqueio:
            if temporizador is not None:
                temporizador.cancel()

            # Aguarda novas alterações antes de importar
            temporizador = Timer(3, sincronizar)
            temporizador.start()

    def on_modified(self, event):
        if not event.is_directory:
            self.verificar_evento(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self.verificar_evento(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self.verificar_evento(event.dest_path)


def iniciar_monitoramento():

    pasta_monitorada = CAMINHO_PLANILHA.parent

    observador = Observer()

    observador.schedule(
        MonitorClientes(),
        str(pasta_monitorada),
        recursive=False
    )

    observador.start()

    print("=" * 45)
    print("MONITOR DE CLIENTES INICIADO")
    print("=" * 45)
    print(f"Arquivo monitorado: {CAMINHO_PLANILHA}")
    print("Aguardando alterações na planilha...")
    print("Pressione CTRL + C para encerrar.")

    try:
        while True:
            sleep(1)

    except KeyboardInterrupt:
        observador.stop()
        print("\nMonitoramento encerrado.")

    observador.join()


if __name__ == "__main__":
    iniciar_monitoramento()
