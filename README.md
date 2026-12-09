# MM Gestão Financeira

Sistema desktop desenvolvido para a **Medeiros e Moreira Benefícios**, com o objetivo de facilitar o gerenciamento de clientes, mensalidades, pagamentos e informações financeiras.

A aplicação foi desenvolvida em Python, com interface gráfica e banco de dados MySQL, oferecendo recursos para organizar a rotina administrativa e financeira da empresa.

## Sobre o projeto

O MM Gestão Financeira surgiu a partir da necessidade de centralizar o controle de clientes e pagamentos em uma aplicação simples e organizada.

O desenvolvimento envolveu a estruturação do banco de dados, implementação das regras de negócio, criação da interface gráfica, integração com MySQL e preparação de uma versão executável para Windows.

O sistema foi instalado e validado no ambiente da empresa.

## Funcionalidades

### Gestão de clientes
- Cadastro de clientes.
- Consulta de clientes cadastrados.
- Alteração de dados cadastrais.
- Ativação e inativação de clientes.
- Consulta de clientes por situação.

### Gestão financeira
- Geração de mensalidades.
- Consulta da situação das mensalidades.
- Registro de pagamentos.
- Consulta de pagamentos por período.
- Identificação de mensalidades em atraso.
- Consulta de clientes inadimplentes.
- Relatórios financeiros mensais.
- Exclusão de mensalidades não pagas.

### Histórico financeiro
- Consulta do histórico de alterações e movimentações relacionadas aos clientes.

### Integração com Excel
- Importação de clientes por planilhas Excel.
- Validação dos dados antes da importação.
- Inclusão de novos clientes e atualização de registros existentes.
- Exportação dos dados cadastrados no MySQL para planilhas Excel.

### Monitoramento de planilhas
O projeto também possui um módulo independente de monitoramento de arquivos Excel, desenvolvido com Watchdog. Ele identifica alterações na planilha e aciona a rotina de importação para sincronizar os dados com o banco MySQL.

**Observação:** esse módulo é executado separadamente e não é iniciado automaticamente pela aplicação principal.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| CustomTkinter | Desenvolvimento da interface gráfica |
| MySQL | Banco de dados relacional |
| MySQL Connector/Python | Conexão com o banco de dados |
| SQL | Criação e consultas ao banco |
| python-dotenv | Gerenciamento de configurações e credenciais |
| OpenPyXL | Manipulação de planilhas Excel |
| Watchdog | Monitoramento de alterações em arquivos |
| PyInstaller | Geração do executável para Windows |

## Estrutura do projeto

```text
├── database/
│   ├── consultas.sql
│   ├── dados_ficticios.sql
│   ├── estrutura.sql
│   └── modelagem_medeiros_moreira.mwb
│
├── python/
│   ├── interface/
│   ├── MM_GestaoFinanceira.spec
│   ├── app.py
│   ├── clientes.py
│   ├── conexao.py
│   ├── entrada.py
│   ├── exportar_clientes.py
│   ├── importar_clientes.py
│   ├── main.py
│   ├── mensalidades.py
│   ├── monitorar_clientes.py
│   └── pagamentos.py
│
├── .gitattributes
├── .gitignore
└── requirements.txt
```

## Banco de dados

O sistema utiliza o MySQL como banco de dados principal.

Banco de dados: `medeiros_moreira`

O modelo foi estruturado com quatro tabelas principais:

| Tabela | Responsabilidade |
|---|---|
| `clientes` | Armazenamento dos dados cadastrais |
| `mensalidades` | Controle das mensalidades e vencimentos |
| `pagamentos` | Registro dos pagamentos realizados |
| `historico_clientes` | Registro das alterações cadastrais |

O projeto inclui arquivos SQL para criação da estrutura, consultas e inserção de dados fictícios para testes.

## Configuração e execução

### Pré-requisitos

Para executar o projeto a partir do código-fonte, são necessários:

- Python 3.
- MySQL Server.
- Git.
- Bibliotecas listadas em `requirements.txt`.

### 1. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
```

### 2. Instalar as dependências

Na pasta do projeto:

```bash
pip install -r requirements.txt
```

### 3. Configurar o banco de dados

Execute o arquivo `database/estrutura.sql` no MySQL para criar o banco e suas tabelas.

Para utilizar dados de uma instalação existente, restaure também o backup correspondente do banco de dados.

### 4. Configurar as variáveis de ambiente

Crie um arquivo `.env` na pasta `python`, utilizando o seguinte modelo:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_NAME=medeiros_moreira
```

Substitua os valores de exemplo pelas configurações do ambiente.

**Importante:** o arquivo `.env` contém credenciais de acesso e não deve ser enviado ao GitHub.

### 5. Executar a aplicação

No terminal, acesse a pasta `python` e execute:

```bash
python app.py
```

A aplicação abrirá sua interface gráfica principal.

## Executável para Windows

O projeto também possui uma versão executável gerada com PyInstaller, utilizando o formato `onedir`.

A distribuição contém o executável e seus arquivos de suporte. Para funcionar corretamente, a pasta gerada pelo PyInstaller deve ser mantida completa.

O banco MySQL precisa estar instalado e configurado no computador de destino, e o arquivo `.env` deve estar junto ao executável, conforme a configuração de conexão utilizada pelo projeto.

## Resultados

O sistema foi desenvolvido, testado e instalado no ambiente da Medeiros e Moreira Benefícios.

A implementação permitiu centralizar o controle de clientes, mensalidades e pagamentos em uma aplicação desktop integrada a um banco de dados relacional.

## Possíveis evoluções

- Ampliação dos recursos de análise financeira.
- Melhorias na automação dos processos administrativos.
- Expansão dos recursos de relatórios e visualização de dados.
- Aprimoramento dos mecanismos de backup e segurança.

## Demonstração do Sistema

As imagens abaixo apresentam as principais funcionalidades
do MM Gestão Financeira.

*As informações exibidas são fictícias e utilizadas
exclusivamente para demonstração.*

### Painel de Controle
<img width="1365" height="720" alt="Painel de controle" src="https://github.com/user-attachments/assets/75ad1480-3ba6-4b0c-827f-76629ae4cce9" />

### Cadastro de Clientes
<img width="1364" height="710" alt="Cadastro de clientes" src="https://github.com/user-attachments/assets/218c4512-b565-40b7-b60f-e666ba1e5e90" />

### Consulta de Mensalidades
<img width="1365" height="705" alt="Consulta de mensalidades" src="https://github.com/user-attachments/assets/b633a9f8-51dd-4bf4-ba47-316faec8717d" />

### Registro de Pagamentos
<img width="1321" height="634" alt="registro de pagamentos" src="https://github.com/user-attachments/assets/a53f0b96-63ea-4aac-a2cd-adf47a9f64d2" />

### Controle de Inadimplência
<img width="1364" height="713" alt="inadimplentes" src="https://github.com/user-attachments/assets/c8c50cb9-54bc-46b0-a25b-75a13461c079" />

### Relatórios Financeiros
<img width="1365" height="713" alt="relatório financeiro" src="https://github.com/user-attachments/assets/f3598f29-7ba5-4e97-b701-c9b926382bb2" />

## Autoria

Projeto desenvolvido individualmente por **Juliana Rocha**, contemplando modelagem de banco de dados, desenvolvimento da aplicação, integração com MySQL, implementação das funcionalidades e preparação da versão executável.

Desenvolvido como projeto aplicado à gestão financeira da Medeiros e Moreira Benefícios.
