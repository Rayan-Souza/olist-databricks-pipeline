-- Pergunta: em quais estados há mais pedidos atrasados em volume? (mínimo de 500 pedidos)
SELECT
  c.customer_state AS estado,
  COUNT(*) AS pedidos,
  SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) <= CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) AS pedidos_no_prazo,
  SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) AS pedidos_atrasados,
  ROUND(100 * SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) <= CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_no_prazo,
  ROUND(100 * SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_atrasados
FROM workspace.olist.orders o
JOIN workspace.olist.customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(*) >= 500
ORDER BY pedidos_atrasados DESC
LIMIT 5
