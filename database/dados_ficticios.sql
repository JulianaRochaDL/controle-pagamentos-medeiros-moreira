USE medeiros_moreira;

-- 1. CADASTRO DOS CLIENTES
INSERT INTO clientes
(nome, telefone, data_entrada, valor_mensal, dia_vencimento, status_cliente)
VALUES
('Ana Souza', '84900000001', '2026-09-02', 150.00, 5, 'Ativo'),
('Bruno Lima', '84900000002', '2026-09-04', 180.00, 10, 'Ativo'),
('Carla Mendes', '84900000003', '2026-09-06', 200.00, 15, 'Ativo'),
('Daniel Costa', '84900000004', '2026-09-08', 160.00, 20, 'Ativo'),
('Eduarda Alves', '84900000005', '2026-09-10', 175.00, 25, 'Ativo'),
('Felipe Rocha', '84900000006', '2026-09-12', 190.00, 8, 'Ativo'),
('Gabriela Nunes', '84900000007', '2026-09-14', 150.00, 12, 'Ativo'),
('Henrique Melo', '84900000008', '2026-09-16', 220.00, 18, 'Ativo'),
('Isabela Freitas', '84900000009', '2026-09-18', 185.00, 22, 'Ativo'),
('João Pedro', '84900000010', '2026-09-20', 210.00, 28, 'Ativo'),
('Karina Ribeiro', '84900000011', '2026-09-22', 165.00, 5, 'Ativo'),
('Lucas Martins', '84900000012', '2026-09-24', 195.00, 10, 'Ativo'),
('Mariana Oliveira', '84900000013', '2026-09-26', 230.00, 15, 'Ativo'),
('Nicolas Santos', '84900000014', '2026-09-28', 150.00, 20, 'Ativo'),
('Olívia Ferreira', '84900000015', '2026-09-30', 175.00, 25, 'Ativo'),
('Paulo Henrique', '84900000016', '2026-10-02', 200.00, 7, 'Ativo'),
('Quitéria Silva', '84900000017', '2026-10-04', 185.00, 12, 'Ativo'),
('Rafael Gomes', '84900000018', '2026-10-06', 215.00, 17, 'Ativo'),
('Sabrina Castro', '84900000019', '2026-10-08', 160.00, 22, 'Ativo'),
('Tiago Barros', '84900000020', '2026-10-10', 190.00, 27, 'Ativo'),
('Úrsula Azevedo', '84900000021', '2026-10-12', 225.00, 3, 'Ativo'),
('Vinícius Cardoso', '84900000022', '2026-10-14', 170.00, 9, 'Ativo'),
('Wesley Araújo', '84900000023', '2026-10-16', 205.00, 14, 'Ativo'),
('Yasmin Bezerra', '84900000024', '2026-10-18', 180.00, 19, 'Ativo'),
('Zeca Monteiro', '84900000025', '2026-10-20', 155.00, 24, 'Ativo'),
('Amanda Duarte', '84900000026', '2026-10-22', 240.00, 6, 'Ativo'),
('Breno Tavares', '84900000027', '2026-10-24', 195.00, 11, 'Ativo'),
('Cecília Farias', '84900000028', '2026-10-26', 175.00, 16, 'Ativo'),
('Diego Fernandes', '84900000029', '2026-10-28', 210.00, 21, 'Inativo'),
('Elaine Batista', '84900000030', '2026-10-30', 185.00, 26, 'Inativo');

-- 2. GERACAO DAS MENSALIDADES
-- Cada cliente recebe uma mensalidade por mes a partir da sua entrada.
-- Clientes inativos nao recebem mensalidade em novembro nesta simulacao.
-- O vencimento e ajustado para o ultimo dia do mes quando necessario.
INSERT INTO mensalidades (id_cliente, referencia, vencimento, valor)
SELECT
    c.id_cliente,
    meses.referencia,
    DATE_ADD(
        meses.referencia,
        INTERVAL (LEAST(c.dia_vencimento, DAY(LAST_DAY(meses.referencia))) - 1) DAY
    ) AS vencimento,
    c.valor_mensal
FROM clientes AS c
CROSS JOIN (
    SELECT DATE('2026-09-01') AS referencia
    UNION ALL SELECT DATE('2026-10-01')
    UNION ALL SELECT DATE('2026-11-01')
) AS meses
WHERE c.data_entrada <= LAST_DAY(meses.referencia)
  AND (c.status_cliente = 'Ativo' OR meses.referencia < '2026-11-01');
  
-- 3. PAGAMENTOS
-- Clientes identificados pelo nome apenas nesta base ficticia.
-- Na integracao real, sera usado identificador cadastral confiavel.
INSERT INTO pagamentos (id_mensalidade, data_pagamento, valor_pago, forma_pagamento)
SELECT m.id_mensalidade, p.data_pagamento, p.valor_pago, p.forma_pagamento
FROM (
    SELECT 'Ana Souza' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-04') AS data_pagamento, 150.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Ana Souza' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-04') AS data_pagamento, 150.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Ana Souza' AS nome, DATE('2026-11-01') AS referencia, DATE('2026-11-04') AS data_pagamento, 150.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Bruno Lima' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-09') AS data_pagamento, 180.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Bruno Lima' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-10') AS data_pagamento, 180.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Carla Mendes' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-14') AS data_pagamento, 200.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Carla Mendes' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-16') AS data_pagamento, 200.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Daniel Costa' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-22') AS data_pagamento, 160.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Daniel Costa' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-19') AS data_pagamento, 160.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Daniel Costa' AS nome, DATE('2026-11-01') AS referencia, DATE('2026-11-09') AS data_pagamento, 160.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Eduarda Alves' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-24') AS data_pagamento, 175.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Eduarda Alves' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-24') AS data_pagamento, 175.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Felipe Rocha' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-07') AS data_pagamento, 190.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Felipe Rocha' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-07') AS data_pagamento, 190.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Felipe Rocha' AS nome, DATE('2026-11-01') AS referencia, DATE('2026-11-07') AS data_pagamento, 190.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Gabriela Nunes' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-11') AS data_pagamento, 150.00 AS valor_pago, 'Dinheiro' AS forma_pagamento
    UNION ALL
    SELECT 'Gabriela Nunes' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-11') AS data_pagamento, 150.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Henrique Melo' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-17') AS data_pagamento, 220.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Henrique Melo' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-18') AS data_pagamento, 220.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Isabela Freitas' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-21') AS data_pagamento, 185.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Isabela Freitas' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-23') AS data_pagamento, 185.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'João Pedro' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-27') AS data_pagamento, 210.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'João Pedro' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-28') AS data_pagamento, 210.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Karina Ribeiro' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-04') AS data_pagamento, 165.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Karina Ribeiro' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-06') AS data_pagamento, 165.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Karina Ribeiro' AS nome, DATE('2026-11-01') AS referencia, DATE('2026-11-05') AS data_pagamento, 165.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Lucas Martins' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-09') AS data_pagamento, 195.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Lucas Martins' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-09') AS data_pagamento, 195.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Mariana Oliveira' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-14') AS data_pagamento, 230.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Mariana Oliveira' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-15') AS data_pagamento, 230.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Nicolas Santos' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-19') AS data_pagamento, 150.00 AS valor_pago, 'Dinheiro' AS forma_pagamento
    UNION ALL
    SELECT 'Olívia Ferreira' AS nome, DATE('2026-09-01') AS referencia, DATE('2026-09-24') AS data_pagamento, 175.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Olívia Ferreira' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-24') AS data_pagamento, 175.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Paulo Henrique' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-06') AS data_pagamento, 200.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Quitéria Silva' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-11') AS data_pagamento, 185.00 AS valor_pago, 'Dinheiro' AS forma_pagamento
    UNION ALL
    SELECT 'Quitéria Silva' AS nome, DATE('2026-11-01') AS referencia, DATE('2026-11-11') AS data_pagamento, 185.00 AS valor_pago, 'Dinheiro' AS forma_pagamento
    UNION ALL
    SELECT 'Rafael Gomes' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-16') AS data_pagamento, 215.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Sabrina Castro' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-25') AS data_pagamento, 160.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Tiago Barros' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-10-26') AS data_pagamento, 190.00 AS valor_pago, 'Transferência' AS forma_pagamento
    UNION ALL
    SELECT 'Úrsula Azevedo' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-11-02') AS data_pagamento, 225.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Vinícius Cardoso' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-11-08') AS data_pagamento, 170.00 AS valor_pago, 'PIX' AS forma_pagamento
    UNION ALL
    SELECT 'Wesley Araújo' AS nome, DATE('2026-10-01') AS referencia, DATE('2026-11-10') AS data_pagamento, 205.00 AS valor_pago, 'PIX' AS forma_pagamento
) AS p
INNER JOIN clientes AS c ON c.nome = p.nome
INNER JOIN mensalidades AS m ON m.id_cliente = c.id_cliente AND m.referencia = p.referencia
WHERE m.valor = p.valor_pago;

-- 4. VERIFICACAO
SELECT COUNT(*) AS total_clientes FROM clientes;
SELECT COUNT(*) AS total_mensalidades FROM mensalidades;
SELECT COUNT(*) AS total_pagamentos FROM pagamentos;
SELECT m.id_mensalidade, c.nome, m.referencia, m.vencimento, m.valor,
       COALESCE(p.valor_pago, 0) AS valor_pago,
       CASE WHEN p.id_pagamento IS NOT NULL THEN 'Pago'
            WHEN m.vencimento < CURRENT_DATE() THEN 'Atrasado'
            ELSE 'Pendente' END AS situacao
FROM mensalidades AS m
JOIN clientes AS c ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p ON p.id_mensalidade = m.id_mensalidade
ORDER BY c.nome, m.referencia;

SELECT COUNT(*) AS total_clientes FROM clientes;
SELECT COUNT(*) AS total_mensalidades FROM mensalidades;
SELECT COUNT(*) AS total_pagamentos FROM pagamentos;

START TRANSACTION;

UPDATE clientes SET cpf = '10000000108' WHERE id_cliente = 26;
UPDATE clientes SET cpf = '10000000280' WHERE id_cliente = 1;
UPDATE clientes SET cpf = '10000000361' WHERE id_cliente = 27;
UPDATE clientes SET cpf = '10000000442' WHERE id_cliente = 2;
UPDATE clientes SET cpf = '10000000523' WHERE id_cliente = 3;
UPDATE clientes SET cpf = '10000000604' WHERE id_cliente = 28;
UPDATE clientes SET cpf = '10000000795' WHERE id_cliente = 4;
UPDATE clientes SET cpf = '10000000876' WHERE id_cliente = 29;
UPDATE clientes SET cpf = '10000000957' WHERE id_cliente = 5;
UPDATE clientes SET cpf = '10000001090' WHERE id_cliente = 30;
UPDATE clientes SET cpf = '10000001171' WHERE id_cliente = 7;
UPDATE clientes SET cpf = '10000001252' WHERE id_cliente = 8;
UPDATE clientes SET cpf = '10000001333' WHERE id_cliente = 9;
UPDATE clientes SET cpf = '10000001414' WHERE id_cliente = 10;
UPDATE clientes SET cpf = '10000001503' WHERE id_cliente = 11;
UPDATE clientes SET cpf = '10000001686' WHERE id_cliente = 12;
UPDATE clientes SET cpf = '10000001767' WHERE id_cliente = 13;
UPDATE clientes SET cpf = '10000001848' WHERE id_cliente = 14;
UPDATE clientes SET cpf = '10000001929' WHERE id_cliente = 15;
UPDATE clientes SET cpf = '10000002062' WHERE id_cliente = 16;
UPDATE clientes SET cpf = '10000002143' WHERE id_cliente = 17;
UPDATE clientes SET cpf = '10000002224' WHERE id_cliente = 18;
UPDATE clientes SET cpf = '10000002305' WHERE id_cliente = 19;
UPDATE clientes SET cpf = '10000002496' WHERE id_cliente = 20;
UPDATE clientes SET cpf = '10000002577' WHERE id_cliente = 21;
UPDATE clientes SET cpf = '10000002658' WHERE id_cliente = 22;
UPDATE clientes SET cpf = '10000002739' WHERE id_cliente = 23;
UPDATE clientes SET cpf = '10000002810' WHERE id_cliente = 24;
UPDATE clientes SET cpf = '10000002909' WHERE id_cliente = 25;
UPDATE clientes SET cpf = '10000002944' WHERE id_cliente = 6;

COMMIT;

