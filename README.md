# Análise comercial: rede de varejo de eletrônicos (Power BI)

Relatório de Power BI que acompanha **faturamento, lucro, clientes e devoluções** de uma rede varejista fictícia, a **Vértice Eletro**, com 306 lojas em 34 países, de janeiro de 2020 a junho de 2022.

**[Ver o relatório online](https://app.powerbi.com/view?r=eyJrIjoiMGE1YWFmMTMtZTZjYS00NzE1LWIwOWUtMTZiZWI1YWUyOGRiIiwidCI6IjA2NWE1ZTM3LTFkMzUtNGNlZC04MjM0LTdhNjM2YjAxMjdkYiJ9&pageName=capa)** (Power BI, interativo: use os botões no topo para trocar de página e as listas para filtrar).

## O problema de negócio

A diretoria comercial quer responder, em uma tela por assunto:

1. **Resumo executivo:** a rede está crescendo? A margem se sustenta com o crescimento?
2. **Produtos:** quais produtos e categorias concentram o faturamento (curva ABC) e onde está a margem?
3. **Lojas e países:** onde a rede vende mais, como o canal online se compara ao físico e quais lojas lideram?
4. **Clientes:** qual perfil compra mais e quanto cada perfil gasta?
5. **Devoluções:** quanto volta, por quê e em quais produtos?

## Principais achados

Números do modelo (faturamento = quantidade × preço de tabela; período jan/2020 a jun/2022, total de **R$ 15,23 mi**):

1. **Dois tipos de produto fazem 78% da receita.** Notebooks respondem por 49% (R$ 7,47 mi) e celulares por 29% (R$ 4,43 mi). Só 43 produtos formam a classe A da curva ABC, entre os 128 que tiveram venda.
2. **Receita concentrada nos Estados Unidos (59%, R$ 8,95 mi).** Depois vêm China (R$ 1,67 mi), Alemanha (R$ 1,07 mi) e França (R$ 0,81 mi). A América do Norte soma R$ 9,30 mi, contra R$ 2,93 mi da Ásia e R$ 2,84 mi da Europa.
3. **A loja de catálogo lidera o ranking** (R$ 1,05 mi), seguida pela loja online da América do Norte (R$ 0,85 mi). As 3 lojas online somam R$ 2,50 mi (16% do total), com margem e taxa de devolução iguais às das lojas físicas.
4. **Europa rende mais por colaborador** (R$ 1.519), contra R$ 1.400 na América do Norte, R$ 1.214 na Ásia e R$ 1.128 na Oceania.
5. **Devolução é, quase toda, defeito.** Das 1.828 unidades devolvidas (2,17% das vendidas, R$ 433 mil, ou 2,84% do faturamento), 88% têm o motivo "Produto com defeito". Notebooks e celulares devolvem mais (3,1%), e teclados menos (1,6%).
6. **O cliente de 25 a 34 anos gasta mais (R$ 970 em média)**, e o gasto cai a cada faixa seguinte, até R$ 445 acima de 65 anos. Quem tem superior completo gasta R$ 947, contra R$ 669 de quem não terminou o ensino médio.

### Como ler os números (limites da base)

- **2020 não é comparável com os anos seguintes.** Todo pedido de 2020 tem 1 item (2.630 pedidos, 2.630 linhas); em 2021 são 3,4 itens por pedido e, em 2022, 3,8. Por isso o crescimento de **+174%** (2021) e **+565%** (1º semestre de 2022 contra o de 2021) reflete em boa parte a mudança na base, e não só o desempenho comercial. A conclusão segura é a comparação 2022 × 2021 no mesmo período.
- **A margem é de cerca de 75% em quase tudo.** O custo cadastrado equivale a 25% do preço na maior parte dos produtos, então a margem não diferencia lojas nem continentes. Só camisas e casacos fogem (56 a 58%).
- **Faturamento a preço de tabela.** A base não traz desconto nem preço praticado por venda.
- **Só 130 dos 293 produtos cadastrados têm venda**, e 4 nomes de produto se repetem em SKUs diferentes (os gráficos agrupam por nome).
- **A taxa de devolução por mês é aproximada**, porque a devolução é datada no dia em que ocorre, e não no dia da venda.


## Páginas

Seis páginas em tema escuro, com banner, navegação por botões e filtros sincronizados entre as páginas (ano, continente e tipo de produto):

- **Capa:** três números-chave e os botões de navegação.
- **Resumo executivo:** cartões com selo de variação (▲ verde / ▼ vermelho contra o ano anterior), linha do tempo em área, sazonalidade por ano, rosca por continente e treemap por tipo de produto.
- **Produtos:** top 10, margem por tipo, curva ABC e um **gráfico de bolhas com eixo de reprodução**: aperte ▶ e faturamento × margem evoluem ano a ano.
- **Lojas e países:** treemap por país, loja física × online, produtividade por colaborador e ranking de lojas.
- **Clientes:** gasto por faixa etária e escolaridade, perfil por gênero e estado civil, clientes ativos por mês.
- **Devoluções:** motivos, taxa mensal, taxa por tipo de produto e produtos mais devolvidos.

![Capa](docs/prints/00-capa.png)

| Resumo executivo | Produtos |
|---|---|
| ![Resumo](docs/prints/01-resumo.png) | ![Produtos](docs/prints/02-produtos.png) |
| **Lojas e países** | **Clientes** |
| ![Lojas](docs/prints/03-lojas.png) | ![Clientes](docs/prints/04-clientes.png) |
| **Devoluções** | |
| ![Devoluções](docs/prints/05-devolucoes.png) | |

## Modelo de dados

Modelo estrela: duas tabelas fato (vendas e devoluções) e quatro dimensões.

```mermaid
erDiagram
    dCalendario ||--o{ fVendas : "Data"
    dProdutos   ||--o{ fVendas : "SKU"
    dLojas      ||--o{ fVendas : "ID Loja"
    dClientes   ||--o{ fVendas : "ID Cliente"
    dCalendario ||--o{ fDevolucoes : "Data"
    dProdutos   ||--o{ fDevolucoes : "SKU"
    dLojas      ||--o{ fDevolucoes : "ID Loja"
```

| Tabela | Origem | Linhas |
|---|---|---|
| `fVendas` | 3 planilhas anuais combinadas no Power Query | 56.046 |
| `fDevolucoes` | planilha de devoluções | 1.809 |
| `dProdutos` | cadastro de produtos + imagem por tipo | 293 |
| `dLojas` | cadastro de lojas + país e continente | 306 |
| `dClientes` | cadastro de clientes anonimizado | 18.148 |
| `dCalendario` | tabela calculada em DAX (anos completos) | 1.096 |

Todas as relações são 1:N, com filtro em uma só direção. As colunas de chave e as colunas numéricas das fatos ficam ocultas, e todo número do relatório vem de uma **medida explícita**: o modelo desliga as agregações implícitas.

## Decisões técnicas

- **Comparação com o ano anterior no mesmo período.** A base termina em 30/06/2022. Uma comparação ingênua (`SAMEPERIODLASTYEAR` sobre o ano inteiro) colocaria o 1º semestre de 2022 contra o ano cheio de 2021. A coluna `dCalendario[Tem Vendas]` limita o ano anterior aos dias que já têm venda no ano atual:

  ```dax
  Faturamento AA =
  CALCULATE (
      [Faturamento],
      CALCULATETABLE ( SAMEPERIODLASTYEAR ( dCalendario[Data] ), dCalendario[Tem Vendas] = TRUE () )
  )
  ```

- **Curva ABC dinâmica.** `% Acumulado` e `Classe ABC` são medidas, não colunas calculadas, então a classificação respeita os filtros de ano, continente e tipo de produto.
- **Top 10 sem filtro de visual.** `Faturamento Top 10 Produtos` devolve em branco fora do top 10 (`RANKX` sobre `ALLSELECTED`), e o gráfico funciona com qualquer filtro.
- **Uma só fonte de dados no Power Query.** Todas as consultas partem de `Folder.Files(PastaDados)`. Assim não há combinação de fontes diferentes (o que dispara o *firewall* de privacidade do Power Query), e basta trocar um parâmetro para atualizar em outra máquina.
- **Tratamentos no Power Query:**
  - o preço vem como texto com ponto decimal e é convertido com a cultura `en-US`;
  - a data de nascimento vem como texto `m/d/aaaa` e é convertida no script de anonimização;
  - os códigos de gênero e estado civil viram rótulos legíveis;
  - a escolaridade e a faixa etária ganham colunas de ordenação.
- **Idade calculada na data da última venda**, e não em `TODAY()`, para o perfil não mudar conforme o dia em que o relatório é aberto.
- **Controle de qualidade no próprio modelo:** a medida `Vendas sem Cadastro` conta as vendas cujo produto, loja ou cliente não existe no cadastro. O resultado é 0.
- **Selos de variação como medidas.** O texto (▲ 12,3% vs ano anterior) e a cor do selo vêm de medidas (`Selo Var Faturamento`, `Cor Var Faturamento`), e a cor é aplicada por formatação condicional. Sem um ano selecionado a comparação não existe, e o selo pede para escolher um ano.
- **Relatório gerado por código.** As páginas e visuais (PBIR) saem de [`scripts/gerar-relatorio.py`](scripts/gerar-relatorio.py): `python scripts/gerar-relatorio.py <pasta do repositório>` recria a pasta `AnaliseComercial.Report/definition`. Ajustes feitos à mão no Desktop devem ser salvos, e rodar o script os sobrescreve.
- **Formato PBIP** (modelo em TMDL e relatório em PBIR): o projeto fica em texto, versionável e revisável no Git.

## Validação

Os totais do modelo foram conferidos contra um cálculo independente feito direto nas planilhas (quantidade × preço linha a linha):

| Conferência | Planilhas | Modelo |
|---|---|---|
| Linhas de venda | 56.046 | 56.046 |
| Faturamento 2020 | R$ 2.183.760,41 | R$ 2.183.760,41 |
| Faturamento 2021 | R$ 5.982.860,68 | R$ 5.982.860,68 |
| Faturamento 2022 (jan–jun) | R$ 7.059.459,47 | R$ 7.059.459,47 |
| Valor devolvido | R$ 433.032,87 | R$ 433.032,87 |
| Vendas sem cadastro | 0 | 0 |

## Como abrir

1. Instale o [Power BI Desktop](https://www.microsoft.com/pt-br/power-platform/products/power-bi/desktop).
2. Clone o repositório e abra `AnaliseComercial.pbip`.
3. Em **Transformar dados > Editar parâmetros**, aponte `PastaDados` para a pasta `data\` do seu clone, com a barra no final.
4. Clique em **Atualizar**.

## Dados e privacidade

- As bases são **material de estudo de um curso de Power BI**. O nome da empresa e da marca própria foi trocado por um nome fictício (parâmetro `NomeEmpresa`). Nenhum número representa uma empresa real.
- O cadastro original de clientes traz nome, e-mail e documento, e o de lojas traz nome e documento do gerente. Mesmo sendo dados de exemplo, **essas colunas não entram no repositório**: o script [`scripts/anonimizar-bases.ps1`](scripts/anonimizar-bases.ps1) gera `data/clientes.csv` e `data/lojas.csv` só com as colunas que o relatório usa (gênero, nascimento, estado civil, filhos e escolaridade; nome, tipo, colaboradores e localidade da loja).
- As imagens por tipo de produto são links externos que vieram na base do curso. O relatório não as exibe.

## Lista de componentes (SBOM)

[`docs/sbom.cyclonedx.json`](docs/sbom.cyclonedx.json) lista, em CycloneDX 1.5, as bases (com SHA-256), os formatos do projeto, os scripts e as ferramentas usadas. Para regenerar depois de mudar as bases: `python scripts/gerar-sbom.py .`

O que **não** cobre: o Power BI Desktop e o serviço de publicação são da Microsoft e ficam fora do controle do repositório. O projeto não usa pacotes de terceiros (os scripts Python usam só a biblioteca padrão), então não há dependências a varrer por vulnerabilidades.

## Estrutura

```
AnaliseComercial.pbip              abre o projeto no Power BI Desktop
AnaliseComercial.SemanticModel/    modelo (TMDL): tabelas, Power Query, relações e medidas
AnaliseComercial.Report/           relatório (PBIR): páginas, visuais e tema
data/                              bases usadas pelo relatório
scripts/anonimizar-bases.ps1       gera data/ a partir das planilhas originais
scripts/gerar-relatorio.py         gera as páginas e visuais do relatório (PBIR)
scripts/gerar-sbom.py              gera o SBOM em docs/sbom.cyclonedx.json
docs/prints/                       capturas das páginas
docs/sbom.cyclonedx.json           lista de componentes (CycloneDX)
```
