# Resumo da Exploração e Tratamento — Vendas de Papelaria

## 1. Visão Geral

- **Fonte original (preservada sem alterações):** `data/raw/vendas_papelaria.csv`
- **Cópia tratada:** `data/processed/papelaria_limpa.csv`
- **Grão:** 1 linha por venda
- **Chave primária:** `id_venda`
- **Dimensões originais:** **182 linhas** (registros de vendas, excluindo o cabeçalho) e **8 colunas**
- **Dimensões após tratamento:** **180 linhas** (vendas únicas `V0001` a `V0180`) e **9 colunas** (com a inclusão de `valor_venda`)
- **Cobertura temporal:** `2026-01-01` a `2026-03-31` (90 dias corridos, sem lacunas na série temporal; exatamente 2 vendas únicas por dia)
- **Escopo técnico:** Processamento realizado exclusivamente sobre o arquivo CSV local, sem integrações com bancos de dados.

---

## 2. Perfil das Colunas (Arquivo Original — `vendas_papelaria.csv`)

Classificação das 8 colunas originais: **1 identificador**, **1 temporal**, **4 dimensões** e **2 métricas**.

| Coluna | Tipo | Nulos / Vazios | Taxa de Nulos | Distintos | Cardinalidade | Completude | Observações no arquivo bruto |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `id_venda` | Identificador | 0 | 0,00% | 180 | 98,90% | Completa | Padrão `V0001`–`V0180`; 2 duplicatas exatas (`V0010`, `V0020`) |
| `data` | Temporal | 0 | 0,00% | 90 | 49,45% | Completa | Formato ISO `YYYY-MM-DD`; 90 dias contínuos (`2026-01-01` a `2026-03-31`) |
| `cidade` | Dimensão | 0 | 0,00% | 6 | 3,30% | Completa | 3 cidades reais (`Campinas`, `Santos`, `Sorocaba`), mas 6 valores com espaços laterais |
| `categoria` | Dimensão | 0 | 0,00% | 4 | 2,20% | Completa | `Papelaria` (63), `Acessórios` (62), `Livros` (54) e `acessórios` (3) em minúscula |
| `produto` | Dimensão | 0 | 0,00% | 6 | 3,30% | Completa | `Estojo` (39), `Livro de aventuras` (34), `Caneta` (32), `Caderno` (31), `Mochila` (26), `Livro de receitas` (20) |
| `forma_pagamento` | Dimensão | 4 | 2,20% | 3 | 1,65% | Quase completa | `Pix` (68), `Dinheiro` (57), `Cartão` (53) e 4 vazios |
| `quantidade` | Métrica | 0 | 0,00% | 5 | 2,75% | Completa | Inteiros de `1` a `5`; média `3,02`, mediana `3,00`, desvio padrão `1,43`; sem zeros ou negativos |
| `preco_unitario` | Métrica | 0 | 0,00% | 6 | 3,30% | Completa | Valores fixos por produto (`3.5`, `18`, `22`, `42`, `55`, `95`); média `35,86`, mediana `22,00`; sem zeros ou negativos |

---

## 3. Problemas de Qualidade Encontrados

1. **Duplicatas exatas da mesma venda (Severidade: Alta — 2 registros extras)**
   - O arquivo original apresenta 182 linhas para 180 identificadores distintos (`id_venda`).
   - Os dois registros duplicados aparecem repetidos de forma idêntica ao final do arquivo:
     - `V0010` (`2026-01-05, Campinas, Papelaria, Caneta, 1, 3.5, Dinheiro`) — linhas 11 e 182 do CSV.
     - `V0020` (`2026-01-10, Santos, Papelaria, Caneta, 1, 3.5, Cartão`) — linhas 21 e 183 do CSV.
   - Impacto: violava a unicidade da chave primária `id_venda`, inflava a contagem de vendas nos dias `2026-01-05` e `2026-01-10` (3 vendas em vez de 2) e superestimava o valor bruto vendido em R$ 7,00.

2. **Espaços em branco no início e no fim em `cidade` (Severidade: Média — 6 registros)**
   - Valores com espaços excedentes duplicavam artificialmente os nomes das cidades (6 valores distintos em vez de 3):
     - `' Santos '` em `V0009` (linha 10) e `V0049` (linha 50).
     - `' Campinas '` em `V0029` (linha 30) e `V0069` (linha 70).
     - `' Sorocaba '` em `V0089` (linha 90) e `V0109` (linha 110).
   - Impacto: quebrava agrupamentos e filtros por cidade.

3. **Inconsistência de capitalização em `categoria` (Severidade: Média — 3 registros)**
   - A categoria `Acessórios` aparece escrita como `'acessórios'` em minúscula em 3 vendas:
     - `V0012` (linha 13, `Estojo`), `V0034` (linha 35, `Estojo`) e `V0078` (linha 79, `Mochila`).
   - Impacto: fragmentava a categoria `Acessórios` em dois grupos distintos nas análises.

4. **Valores ausentes em `forma_pagamento` (Severidade: Baixa/Atenção — 4 registros, 2,20% do bruto / 2,22% após deduplicação)**
   - Registros sem forma de pagamento preenchida:
     - `V0004` (linha 5), `V0018` (linha 19), `V0067` (linha 68) e `V0121` (linha 122).
   - Impacto: valores vazios podem ser descartados silenciosamente em agregações ou gráficos se não forem rotulados explicitamente.

### Aspectos verificados sem anomalias
- **Consistência produto × categoria × preço unitário:** cada produto possui preço unitário único e mapeamento consistente para sua categoria (após padronização de `acessórios` → `Acessórios`).
- **Domínio numérico:** nenhum valor nulo, zero ou negativo em `quantidade` e `preco_unitario`.
- **Integridade temporal:** todas as datas seguem `YYYY-MM-DD`, dentro de janeiro a março de 2026, sem lacunas diárias.

---

## 4. Tratamento Aplicado na Cópia de Trabalho

O arquivo original `data/raw/vendas_papelaria.csv` foi mantido intacto (SHA-256 verificado antes e depois: `bf95b7609e30eb7e3e6a30cfc16e43d9fb5bdfc48a410e49148cceb92e2494ff`). Todas as transformações abaixo foram aplicadas na cópia salva em `data/processed/papelaria_limpa.csv`:

1. **Remoção de duplicatas exatas da mesma venda:** removidas apenas as 2 linhas exatamente idênticas em todas as colunas (`V0010` na linha 182 e `V0020` na linha 183), mantendo a primeira ocorrência e a ordem original dos registros (`182 → 180` linhas).
2. **Limpeza de espaços em `cidade`:** aplicado `strip()` em `cidade`, eliminando espaços iniciais e finais em 6 registros e consolidando o domínio em 3 cidades válidas (`Campinas`, `Santos`, `Sorocaba`).
3. **Padronização de `categoria`:** normalizados os valores para o conjunto padronizado `Livros`, `Papelaria` e `Acessórios`, corrigindo as 3 ocorrências de `acessórios` → `Acessórios`.
4. **Preenchimento de `forma_pagamento` vazio:** os 4 registros com campo vazio foram marcados explicitamente como `Não informado`.
5. **Cálculo de `valor_venda`:** adicionada a coluna derivada `valor_venda = quantidade * preco_unitario`, calculada com aritmética decimal exata e formatada com duas casas decimais (separador decimal `.`).

---

## 5. Validação e Perfil Pós-Tratamento (`papelaria_limpa.csv`)

### Checagens de integridade
- **Linhas e colunas:** `180` registros × `9` colunas (`id_venda`, `data`, `cidade`, `categoria`, `produto`, `quantidade`, `preco_unitario`, `forma_pagamento`, `valor_venda`).
- **Unicidade de `id_venda`:** `180` valores únicos (100% único).
- **Nulos/vazios:** `0` em todas as 9 colunas.
- **Espaços excedentes:** `0` em todas as 9 colunas.
- **Domínios padronizados:**
  - `cidade`: `Campinas` (70), `Santos` (60), `Sorocaba` (50).
  - `categoria`: `Acessórios` (65), `Papelaria` (61), `Livros` (54).
  - `forma_pagamento`: `Pix` (68), `Dinheiro` (56), `Cartão` (52), `Não informado` (4).

### Estatísticas das métricas (base limpa)

| Métrica | Soma | Mín | P25 | Mediana (P50) | Média | P75 | Máx | Desvio Padrão |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `quantidade` | 548 | 1,00 | 2,00 | 3,00 | 3,04 | 4,00 | 5,00 | 1,42 |
| `preco_unitario` | — | 3,50 | 18,00 | 22,00 | 36,22 | 55,00 | 95,00 | 28,79 |
| `valor_venda` | **20.059,00** | 3,50 | 36,00 | 84,00 | 111,44 | 135,75 | 475,00 | 114,11 |

> `valor_venda` apresenta distribuição assimétrica à direita (média R$ 111,44 > mediana R$ 84,00), impulsionada principalmente pelas vendas de `Mochila` (preço unitário R$ 95,00, alcançando R$ 475,00 em pedidos de 5 unidades). A correlação entre `preco_unitario` e `valor_venda` é forte (`r = 0,8116`), enquanto `quantidade` e `preco_unitario` são praticamente independentes (`r = 0,0290`).

### Resumo de valor vendido por dimensão

> **Ressalva importante:** todos os valores monetários abaixo representam **valor bruto vendido (`valor_venda`)**, isto é, faturamento bruto de vendas, e **não lucro** — a base não contém custos, descontos, impostos ou despesas operacionais.

| Dimensão | Segmento | Vendas | Quantidade (itens) | Valor Vendido (R$) | Valor Médio por Venda (R$) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Categoria** | Acessórios | 65 | 196 | 10.517,00 | 161,80 |
| **Categoria** | Livros | 54 | 161 | 7.438,00 | 137,74 |
| **Categoria** | Papelaria | 61 | 191 | 2.104,00 | 34,49 |
| **Cidade** | Campinas | 70 | 205 | 8.578,00 | 122,54 |
| **Cidade** | Santos | 60 | 191 | 6.937,50 | 115,63 |
| **Cidade** | Sorocaba | 50 | 152 | 4.543,50 | 90,87 |
| **Forma de Pagamento** | Dinheiro | 56 | 174 | 7.456,00 | 133,14 |
| **Forma de Pagamento** | Pix | 68 | 223 | 6.831,50 | 100,46 |
| **Forma de Pagamento** | Cartão | 52 | 139 | 5.135,50 | 98,76 |
| **Forma de Pagamento** | Não informado | 4 | 12 | 636,00 | 159,00 |
| **Mês** | 2026-01 (31 dias) | 62 | 178 | 6.235,00 | 100,56 |
| **Mês** | 2026-02 (28 dias) | 56 | 177 | 6.181,00 | 110,38 |
| **Mês** | 2026-03 (31 dias) | 62 | 193 | 7.643,00 | 123,27 |

> **Nota sobre comparação mensal:** fevereiro (`2026-02`) possui 28 dias, contra 31 dias em janeiro e março. Como o conjunto registra exatamente 2 vendas por dia, a quantidade menor de vendas em fevereiro (`56` vs. `62`) reflete diretamente o número menor de dias no mês. Em base diária, o valor médio vendido por dia cresceu continuamente ao longo do trimestre: **R$ 201,13/dia** (jan), **R$ 220,75/dia** (fev) e **R$ 246,55/dia** (mar).

---

## 6. Explorações Recomendadas

1. **Tendência temporal de valor vendido:** analisar a evolução mensal/semanal de `valor_venda` e valor médio por venda (que cresceu de R$ 100,56 em janeiro para R$ 123,27 em março) ajustada pelo número de dias de cada mês e quebrada por `categoria` e `cidade`.
2. **Mix de produtos por cidade:** investigar por que Sorocaba apresenta valor médio por venda menor (R$ 90,87) em comparação a Campinas (R$ 122,54) e Santos (R$ 115,63) — verificando a participação de `Mochila` e `Livros` em cada praça.
3. **Análise de meios de pagamento vs. valor da compra:** comparar o comportamento de `Dinheiro` (maior valor vendido total e maior valor médio entre os meios identificados) frente a `Pix` (maior volume de transações).
4. **Investigação operacional dos registros `Não informado`:** auditar na origem as 4 vendas (`V0004`, `V0018`, `V0067`, `V0121`) para identificar por que a forma de pagamento não foi registrada no ponto de venda — evitando extrapolar o valor médio desse grupo (`n = 4`, amostra muito pequena).
