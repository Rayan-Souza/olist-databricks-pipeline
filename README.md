# Olist no Databricks: do CSV ao dashboard

Este é o meu primeiro pipeline de dados no Databricks. Peguei o dataset público da Olist (e-commerce brasileiro) e montei um fluxo que carrega os arquivos, prepara as tabelas, atualiza tudo sozinho todo dia às 20h e alimenta um relatório no Power BI.

Em cima disso, fiz uma pergunta de negócio: atraso na entrega derruba a nota do cliente?

![Página 1 do relatório](imagens/pagina1.png)
![Página 2 do relatório](imagens/pagina2.png)

Relatório completo em PDF: [relatorio/relatorio_olist.pdf](relatorio/relatorio_olist.pdf)

## A pergunta

Pedidos entregues depois da data prometida recebem notas piores? E onde esses atrasos se concentram? Queria chegar a uma recomendação que alguém pudesse usar, e não só a gráficos bonitos.

## O que os dados mostram

A diferença de nota é grande: pedidos atrasados têm média de 2,57, contra 4,29 nos entregues no prazo. Os atrasos são só 8% das entregas (7.661 de 95.824), mas são eles que puxam a satisfação para baixo.

Por estado, o quadro tem duas leituras:

- Maior taxa de atrasos: MA (19,7%), CE (15,3%), BA (14,0%), RJ (13,5%) e PA (12,4%).
- Maior volume de atrasos: SP (2.387), RJ (1.664), MG (637), BA (457) e RS (382).

O RJ e a BA aparecem nas duas listas. Só o Rio responde por cerca de 22% de todos os pedidos atrasados, e por isso é por onde eu começaria: priorizar RJ e BA e checar se o prazo prometido nesses estados é realista.

Nas vendas, o pico foi em novembro de 2017 (7.451 pedidos e R$ 1,01 milhão). O pior mês de entregas no prazo foi março de 2018, com 78,6%.

## Como funciona

Os nove CSVs ficam em um Volume do Databricks. Um notebook em Python lê cada arquivo e grava como tabela Delta, e dois notebooks em SQL montam as tabelas de gestão que o Power BI consome. Um job agenda tudo para rodar todo dia às 20h (horário de Brasília).

```
CSVs (Volume raw)
      |
      v
01_ingestao_olist  -->  9 tabelas Delta
      |
      +--> 02_gestao_vendas      -->  gestao_vendas_mensal
      |
      +--> 03_analise_entregas   -->  gestao_entregas_estado
                                      gestao_nota_entrega
                                      gestao_nota_estado
      |
      v
Job diário (20h)  -->  SQL warehouse  -->  Power BI
```

- `01_ingestao_olist` (Python): transforma cada CSV em tabela Delta e registra a data da carga.
- `02_gestao_vendas` (SQL): pedidos, receita, ticket médio e % de entregas no prazo por mês.
- `03_analise_entregas` (SQL): atrasos por estado e nota média do cliente.

O job roda o 01 primeiro. O 02 e o 03 só começam depois que ele termina.

## O projeto em prints

Os CSVs brutos, guardados no Volume:

![Volume raw](imagens/01_volume_raw.png)

As tabelas criadas: 9 da ingestão e 4 da camada de gestão:

![Catalog](imagens/02_catalog_tabelas.png)

O notebook de ingestão e a contagem de linhas de cada tabela:

![Notebook de ingestão](imagens/03_notebook_ingestao.png)

O job, com as tarefas encadeadas:

![Job](imagens/04_job_tarefas.png)

As execuções automáticas, disparadas pelo agendamento:

![Execuções](imagens/05_job_execucoes.png)

A coluna `data_carga` mostrando a última atualização, em UTC e no horário de Brasília:

![data_carga](imagens/06_data_carga.png)

A nota média de pedidos no prazo e atrasados:

![Nota média](imagens/07_analise_nota.png)

## Cuidados ao ler os números

- O Olist é um dataset estático. O job diário é uma demonstração: os dados não mudam, mas a coluna `data_carga` é atualizada a cada execução e mostra que o pipeline roda sozinho.
- O relatório cobre de janeiro de 2017 a agosto de 2018. As pontas do dataset têm poucos pedidos e distorceriam as tendências.
- A receita é o preço dos itens, sem frete, e inclui pedidos cancelados que tenham itens.
- "Atrasado" significa entregue depois da data estimada. Um prazo prometido curto demais também entra na conta.
- A análise mostra associação, e não causa. Pedidos atrasados têm nota menor, mas os dados não provam que o atraso foi o motivo.
- As taxas por estado só consideram estados com pelo menos 500 pedidos, para não tirar conclusões de amostras pequenas.

## O que aprendi

Foi a minha primeira vez com notebooks e jobs no Databricks, e alguns detalhes me ensinaram bastante:

- O horário gravado pelo Databricks vem em UTC. Por isso a conferência da última carga mostra os dois horários.
- É melhor guardar contagens nas tabelas e calcular os percentuais no Power BI. Um percentual pronto fica errado quando o relatório filtra ou agrupa.
- O token de acesso do Power BI tem validade. Quando expira, a atualização para até gerar outro.

## Como reproduzir

1. Crie uma conta no Databricks Free Edition (uso não comercial).
2. Baixe os CSVs do [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), no Kaggle. Os arquivos não estão neste repositório.
3. No Catalog, crie o schema `olist` e, dentro dele, o Volume `raw`. Envie os CSVs para o Volume.
4. Importe os notebooks da pasta `notebooks/` e rode o 01, depois o 02 e o 03.
5. Crie um job com três tarefas: `ingestao` (notebook 01), `gestao` (02) e `analise_entregas` (03). As duas últimas dependem da primeira. Agende a execução diária.
6. Para o Power BI, conecte ao SQL warehouse com o Server Hostname, o HTTP Path e um token de acesso pessoal. Essas credenciais são pessoais e não fazem parte deste repositório.

## Estrutura do repositório

```
olist-databricks-pipeline/
├── README.md
├── notebooks/
│   ├── 01_ingestao_olist.py
│   ├── 02_gestao_vendas.sql
│   └── 03_analise_entregas.py
├── queries/
│   ├── 01_nota_prazo_vs_atraso.sql
│   ├── 02_estados_por_taxa.sql
│   ├── 03_estados_por_volume.sql
│   └── 04_data_carga.sql
├── relatorio/
│   └── relatorio_olist.pdf
└── imagens/
```

Os notebooks foram exportados do Databricks e podem ser importados de volta pelo menu Workspace > Import. As consultas da pasta `queries/` são as exploratórias, que geraram os achados acima.

## Dados e licença

Os dados são da Olist, publicados no Kaggle para uso público. Confira os termos de uso na página do dataset. Este repositório tem só o código, as consultas e as imagens do projeto.

## Outros projetos com o mesmo dataset

- [Olist: análise em SQL](https://github.com/Rayan-Souza/olist_sql_analysis), feita com SQL Server.

## Contato

Rayan Souza
[LinkedIn](https://www.linkedin.com/in/rayansouza) · [GitHub](https://github.com/Rayan-Souza)
