CREATE DATABASE medeiros_moreira;

USE medeiros_moreira;

-- TABELA DE CLIENTES
CREATE TABLE clientes (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    cpf VARCHAR(14) UNIQUE,
    telefone VARCHAR(20),
    data_entrada DATE NOT NULL,
    valor_mensal DECIMAL(10,2) NOT NULL,
    dia_vencimento INT NOT NULL,
    status_cliente ENUM('Ativo', 'Inativo') DEFAULT 'Ativo',
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- TABELA DE MENSALIDADES
CREATE TABLE mensalidades (
    id_mensalidade INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    referencia DATE NOT NULL,
    vencimento DATE NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_cliente)
        REFERENCES clientes(id_cliente),
    UNIQUE (id_cliente, referencia)
);

-- TABELA DE PAGAMENTOS
CREATE TABLE pagamentos (
    id_pagamento INT AUTO_INCREMENT PRIMARY KEY,
    id_mensalidade INT NOT NULL,
    data_pagamento DATE NOT NULL,
    valor_pago DECIMAL(10,2) NOT NULL,
    forma_pagamento VARCHAR(30),
    FOREIGN KEY (id_mensalidade)
        REFERENCES mensalidades(id_mensalidade)
);

ALTER TABLE pagamentos
ADD CONSTRAINT uq_pagamento_mensalidade
UNIQUE (id_mensalidade);

-- TABELA DE HISTÓRICOS
CREATE TABLE historico_clientes (
    id_historico INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    campo_alterado VARCHAR(50) NOT NULL,
    valor_anterior VARCHAR(255),
    valor_novo VARCHAR(255),
    usuario_responsavel VARCHAR(100),
    data_alteracao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_historico_cliente
        FOREIGN KEY (id_cliente)
        REFERENCES clientes(id_cliente)
);
