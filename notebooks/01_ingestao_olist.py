# Databricks notebook source
# MAGIC %md
# MAGIC ### Ingestão: transforma os CSVs do Volume em tabelas Delta

# COMMAND ----------

from pyspark.sql import functions as F

# Pasta (Volume) com os CSVs brutos do Olist
caminho = "/Volumes/workspace/olist/raw"

# Lista só os arquivos .csv da pasta; novos arquivos são incluídos automaticamente
arquivos = [f.name for f in dbutils.fs.ls(caminho) if f.name.endswith(".csv")]

for arquivo in arquivos:
    # Ex.: olist_orders_dataset.csv vira a tabela "orders"
    nome_tabela = arquivo.replace("olist_", "").replace("_dataset.csv", "").replace(".csv", "")

    # header: a 1ª linha traz os nomes das colunas
    # inferSchema: o Spark detecta os tipos (número, texto, data)
    # multiLine e escape: aceitam comentários com quebra de linha e aspas (order_reviews)
    df = (spark.read
          .option("header", True)
          .option("inferSchema", True)
          .option("multiLine", True)
          .option("escape", '"')
          .csv(f"{caminho}/{arquivo}"))

    # Registra quando a carga foi feita (usada para provar a atualização do job)
    df = df.withColumn("data_carga", F.current_timestamp())

    # overwrite: substitui a tabela, então o job pode rodar todo dia sem duplicar dados
    df.write.mode("overwrite").saveAsTable(f"workspace.olist.{nome_tabela}")
    print(f"{nome_tabela}: {df.count()} linhas")