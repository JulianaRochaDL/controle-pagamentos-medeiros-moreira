USE medeiros_moreira;

-- 1. CONSULTA DE MENSALIDADES E CLIENTES
SELECT
    c.id_cliente,
    c.nome,
    m.id_mensalidade,
    m.referencia,
    m.vencimento,
    m.valor
FROM clientes AS c
INNER JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
ORDER BY c.nome, m.referencia;

-- 2. CONSULTA DE MENSALIDADES E PAGAMENTOS
SELECT
    c.nome,
    m.referencia,
    m.vencimento,
    m.valor AS valor_mensalidade,
    COALESCE(p.valor_pago, 0) AS valor_pago,
    m.valor - COALESCE(p.valor_pago, 0) AS saldo_devedor
FROM clientes AS c
INNER JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
ORDER BY c.nome, m.referencia;

-- 3. CLASSIFICACAO AUTOMATICA DAS MENSALIDADES
SELECT
    c.nome,
    m.referencia,
    m.vencimento,
    m.valor AS valor_mensalidade,
    COALESCE(p.valor_pago, 0) AS valor_pago,
    m.valor - COALESCE(p.valor_pago, 0) AS saldo_devedor,
    CASE
        WHEN p.id_pagamento IS NOT NULL THEN 'Pago'
        WHEN m.vencimento < CURRENT_DATE() THEN 'Atrasado'
        ELSE 'Pendente'
    END AS situacao
FROM clientes AS c
INNER JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
ORDER BY m.vencimento, c.nome;

-- 4. RESUMO FINANCEIRO DAS MENSALIDADES
SELECT
    SUM(m.valor) AS total_mensalidades,
    SUM(COALESCE(p.valor_pago, 0)) AS total_recebido,
    SUM(m.valor - COALESCE(p.valor_pago, 0)) AS total_em_aberto,
    COUNT(m.id_mensalidade) AS quantidade_mensalidades,
    COUNT(p.id_pagamento) AS quantidade_pagas
FROM mensalidades AS m
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade;
    
-- 5. INDICADORES DE INADIMPLENCIA

SELECT
    COUNT(m.id_mensalidade) AS total_mensalidades,
    SUM(
        CASE
            WHEN p.id_pagamento IS NOT NULL THEN 1
            ELSE 0
        END
    ) AS quantidade_pagas,
    SUM(
        CASE
            WHEN p.id_pagamento IS NULL
             AND m.vencimento >= CURRENT_DATE() THEN 1
            ELSE 0
        END
    ) AS quantidade_pendentes,
    SUM(
        CASE
            WHEN p.id_pagamento IS NULL
             AND m.vencimento < CURRENT_DATE() THEN 1
            ELSE 0
        END
    ) AS quantidade_atrasadas,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN p.id_pagamento IS NULL
                 AND m.vencimento < CURRENT_DATE() THEN 1
                ELSE 0
            END
        ) / COUNT(m.id_mensalidade),
        2
    ) AS percentual_inadimplencia
FROM mensalidades AS m
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade;
    
-- 6. SITUACAO FINANCEIRA POR CLIENTE
SELECT
    c.id_cliente,
    c.nome,
    COUNT(m.id_mensalidade) AS total_mensalidades,
    SUM(
        CASE
            WHEN p.id_pagamento IS NOT NULL THEN 1
            ELSE 0
        END
    ) AS mensalidades_pagas,
    SUM(
        CASE
            WHEN p.id_pagamento IS NULL
             AND m.vencimento < CURRENT_DATE() THEN 1
            ELSE 0
        END
    ) AS mensalidades_atrasadas,
    SUM(COALESCE(p.valor_pago, 0)) AS total_pago,
    SUM(
        m.valor - COALESCE(p.valor_pago, 0)
    ) AS total_em_aberto
FROM clientes AS c
LEFT JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
GROUP BY c.id_cliente, c.nome
ORDER BY total_em_aberto DESC;

-- 7. MENSALIDADES EM ATRASO
SELECT
    c.id_cliente,
    c.nome,
    c.telefone,
    m.referencia,
    m.vencimento,
    m.valor AS valor_mensalidade,
    DATEDIFF(CURRENT_DATE(), m.vencimento) AS dias_em_atraso
FROM clientes AS c
INNER JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
WHERE p.id_pagamento IS NULL
  AND m.vencimento < CURRENT_DATE()
ORDER BY m.vencimento;

-- 8. TOTAL RECEBIDO POR MES
SELECT
    DATE_FORMAT(m.referencia, '%Y-%m') AS mes_referencia,
    COUNT(p.id_pagamento) AS quantidade_pagamentos,
    SUM(p.valor_pago) AS total_recebido
FROM mensalidades AS m
INNER JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
GROUP BY DATE_FORMAT(m.referencia, '%Y-%m')
ORDER BY mes_referencia;

-- 9. TOTAL DE MENSALIDADES POR MES
SELECT
    DATE_FORMAT(referencia, '%Y-%m') AS mes_referencia,
    COUNT(id_mensalidade) AS quantidade_mensalidades,
    SUM(valor) AS total_previsto
FROM mensalidades
GROUP BY DATE_FORMAT(referencia, '%Y-%m')
ORDER BY mes_referencia;

-- 10. COMPARATIVO MENSAL: PREVISTO X RECEBIDO
SELECT
    DATE_FORMAT(m.referencia, '%Y-%m') AS mes_referencia,
    COUNT(m.id_mensalidade) AS quantidade_mensalidades,
    SUM(m.valor) AS total_previsto,
    SUM(COALESCE(p.valor_pago, 0)) AS total_recebido,
    SUM(m.valor - COALESCE(p.valor_pago, 0)) AS total_em_aberto
FROM mensalidades AS m
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
GROUP BY DATE_FORMAT(m.referencia, '%Y-%m')
ORDER BY mes_referencia;

-- 11. CLIENTES POR STATUS
SELECT
    status_cliente,
    COUNT(id_cliente) AS quantidade_clientes
FROM clientes
GROUP BY status_cliente
ORDER BY status_cliente;

-- 12. CLIENTES CADASTRADOS POR MES
SELECT
    DATE_FORMAT(data_entrada, '%Y-%m') AS mes_entrada,
    COUNT(id_cliente) AS quantidade_clientes
FROM clientes
GROUP BY DATE_FORMAT(data_entrada, '%Y-%m')
ORDER BY mes_entrada;

-- 13. CLIENTES MAIS ANTIGOS
SELECT
    id_cliente,
    nome,
    data_entrada,
    TIMESTAMPDIFF(
        MONTH,
        data_entrada,
        CURRENT_DATE()
    ) AS meses_na_empresa
FROM clientes
ORDER BY data_entrada ASC
LIMIT 10;

-- 14. MENSALIDADES POR SITUACAO
SELECT
    CASE
        WHEN p.id_pagamento IS NOT NULL THEN 'Pago'
        WHEN m.vencimento < CURRENT_DATE() THEN 'Atrasado'
        ELSE 'Pendente'
    END AS situacao,
    COUNT(m.id_mensalidade) AS quantidade_mensalidades,
    SUM(m.valor) AS valor_total
FROM mensalidades AS m
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
GROUP BY situacao
ORDER BY quantidade_mensalidades DESC;

-- 15. RECEITA POR FORMA DE PAGAMENTO
SELECT
    forma_pagamento,
    COUNT(id_pagamento) AS quantidade_pagamentos,
    SUM(valor_pago) AS total_recebido
FROM pagamentos
GROUP BY forma_pagamento
ORDER BY total_recebido DESC;

-- 16. CLIENTES COM MAIOR SALDO EM ABERTO

SELECT
    c.id_cliente,
    c.nome,
    SUM(
        m.valor - COALESCE(p.valor_pago, 0)
    ) AS saldo_em_aberto
FROM clientes AS c
INNER JOIN mensalidades AS m
    ON c.id_cliente = m.id_cliente
LEFT JOIN pagamentos AS p
    ON m.id_mensalidade = p.id_mensalidade
GROUP BY c.id_cliente, c.nome
HAVING saldo_em_aberto > 0
ORDER BY saldo_em_aberto DESC
LIMIT 10;

-- 17. INDICADORES CONSOLIDADOS

SELECT
    (SELECT COUNT(*)
     FROM clientes
     WHERE status_cliente = 'Ativo') AS clientes_ativos,
    (SELECT COUNT(*)
     FROM clientes
     WHERE status_cliente = 'Inativo') AS clientes_inativos,
    (SELECT COUNT(*)
     FROM mensalidades) AS total_mensalidades,
    (SELECT COUNT(*)
     FROM pagamentos) AS mensalidades_pagas,
    (SELECT COALESCE(SUM(valor), 0)
     FROM mensalidades) AS total_previsto,
    (SELECT COALESCE(SUM(valor_pago), 0)
     FROM pagamentos) AS total_recebido,
    (SELECT COALESCE(SUM(m.valor - COALESCE(p.valor_pago, 0)), 0)
     FROM mensalidades AS m
     LEFT JOIN pagamentos AS p
        ON m.id_mensalidade = p.id_mensalidade) AS total_em_aberto,
    (SELECT COUNT(*)
     FROM mensalidades AS m
     LEFT JOIN pagamentos AS p
        ON m.id_mensalidade = p.id_mensalidade
     WHERE p.id_pagamento IS NULL
       AND m.vencimento < CURRENT_DATE()) AS mensalidades_atrasadas;


