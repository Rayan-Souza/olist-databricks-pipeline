-- Pergunta: pedidos entregues com atraso recebem notas menores?
SELECT
  CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date
       THEN 'No prazo' ELSE 'Atrasado' END AS situacao,
  COUNT(DISTINCT o.order_id) AS pedidos,
  ROUND(AVG(r.review_score), 2) AS nota_media
FROM workspace.olist.orders o
JOIN workspace.olist.order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY situacao
