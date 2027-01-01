# Databricks notebook source
# MAGIC %md
# MAGIC ### Análise de entregas: atrasos por estado e nota do cliente
# MAGIC Tabelas lidas pelo Power BI. Guardam contagens e somas; os percentuais e médias são calculados no relatório.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Pedidos entregues no prazo e atrasados, por estado do cliente
# MAGIC -- Atrasado = entregue depois da data estimada informada ao cliente (compara só a data, sem a hora)
# MAGIC CREATE OR REPLACE TABLE workspace.olist.gestao_entregas_estado AS
# MAGIC SELECT
# MAGIC     c.customer_state AS estado,
# MAGIC     COUNT(*) AS pedidos,
# MAGIC     SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) <= CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) AS pedidos_no_prazo,
# MAGIC     SUM(CASE WHEN CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END) AS pedidos_atrasados,
# MAGIC     current_timestamp() AS data_carga
# MAGIC FROM workspace.olist.orders o
# MAGIC JOIN workspace.olist.customers c ON o.customer_id = c.customer_id
# MAGIC WHERE o.order_status = 'delivered'
# MAGIC     AND  o.order_delivered_customer_date IS NOT NULL
# MAGIC GROUP BY c.customer_state

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Nota média das avaliações: pedidos entregues no prazo vs atrasados
# MAGIC CREATE OR REPLACE TABLE workspace.olist.gestao_nota_entrega AS
# MAGIC SELECT
# MAGIC     CASE WHEN CAST(o.order_delivered_customer_date AS DATE) <= CAST(o.order_estimated_delivery_date AS DATE)
# MAGIC     THEN 'no prazo' ELSE 'Atrasado' END AS situacao,
# MAGIC     COUNT(DISTINCT o.order_id) AS pedidos,
# MAGIC     ROUND(AVG(r.review_score), 2) AS nota_media,
# MAGIC     current_timestamp() AS data_carga
# MAGIC FROM
# MAGIC     workspace.olist.orders o
# MAGIC JOIN
# MAGIC     workspace.olist.order_reviews r ON o.order_id = r.order_id
# MAGIC WHERE
# MAGIC     o.order_status = 'delivered'
# MAGIC     AND o.order_delivered_customer_date IS NOT NULL
# MAGIC GROUP BY situacao

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Soma e quantidade de notas por estado (a nota média é calculada no Power BI: soma ÷ avaliações)
# MAGIC CREATE OR REPLACE TABLE workspace.olist.gestao_nota_estado AS
# MAGIC SELECT
# MAGIC   c.customer_state AS estado,
# MAGIC   COUNT(DISTINCT o.order_id) AS pedidos,
# MAGIC   COUNT(r.review_score) AS avaliacoes,
# MAGIC   SUM(r.review_score) AS soma_notas,
# MAGIC   current_timestamp() AS data_carga
# MAGIC FROM workspace.olist.orders o
# MAGIC JOIN workspace.olist.customers c ON o.customer_id = c.customer_id
# MAGIC JOIN workspace.olist.order_reviews r ON o.order_id = r.order_id
# MAGIC WHERE o.order_status = 'delivered'
# MAGIC   AND o.order_delivered_customer_date IS NOT NULL
# MAGIC GROUP BY c.customer_state