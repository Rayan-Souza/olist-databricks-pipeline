-- Databricks notebook source
-- Tabela de gestão: indicadores mensais de vendas e entregas (uma linha por mês)
-- Lida pelo Power BI. Recriada a cada execução do job (CREATE OR REPLACE).
CREATE OR REPLACE TABLE workspace.olist.gestao_vendas_mensal AS
WITH vendas AS (
  -- Pedidos, receita (sem frete) e ticket médio por mês de compra
  SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS mes,
    COUNT(DISTINCT o.order_id) AS pedidos,
    ROUND(SUM(i.price), 2) AS receita,
    ROUND(SUM(i.price) / COUNT(DISTINCT o.order_id), 2) AS ticket_medio
  FROM workspace.olist.orders o
  JOIN workspace.olist.order_items i ON o.order_id = i.order_id
  GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)
),
entregas AS (
  -- % de pedidos entregues até a data estimada (compara só a data, sem a hora), por mês de compra
  SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS mes,
    ROUND(100 * SUM(CASE WHEN CAST(order_delivered_customer_date AS DATE) <= CAST(order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_no_prazo
  FROM workspace.olist.orders
  WHERE order_status = 'delivered'
    AND order_delivered_customer_date IS NOT NULL
  GROUP BY DATE_TRUNC('month', order_purchase_timestamp)
)
SELECT
  v.mes,
  v.pedidos,
  v.receita,
  v.ticket_medio,
  e.pct_no_prazo,
  current_timestamp() AS data_carga
FROM vendas v
JOIN entregas e ON v.mes = e.mes
-- Só meses completos: jan/2017 a ago/2018 (as pontas têm poucos pedidos e distorcem a série)
WHERE v.mes BETWEEN '2017-01-01' AND '2018-08-01'
ORDER BY v.mes