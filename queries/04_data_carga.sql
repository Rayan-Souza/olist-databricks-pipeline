-- Prova de atualização: horário da última carga feita pelo job (UTC e Brasília)
SELECT
  date_format(MAX(data_carga), 'dd/MM/yyyy HH:mm:ss') AS ultima_atualizacao_utc,
  date_format(from_utc_timestamp(MAX(data_carga), 'America/Sao_Paulo'), 'dd/MM/yyyy HH:mm:ss') AS ultima_atualizacao_brasilia
FROM workspace.olist.gestao_vendas_mensal
