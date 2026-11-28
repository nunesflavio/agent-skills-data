# Relatório de Validação — Análise de Vendas de Papelaria

**Data da verificação:** 2026-11-28  
**Metodologia aplicada:** Skill `validate-data` (`.agents/skills/validate-data/skill.md`), usando exclusivamente os arquivos locais do projeto.

---

## 1. Avaliação Geral

**Status:** **Pronto para compartilhamento após as correções aplicadas** *(antes das correções em `resumo.md`, o status seria "Compartilhar com ressalvas / Revisão menor")*.

Os cálculos principais da base limpa (`papelaria_limpa.csv`) e dos gráficos (`src/multiagents/graficos.py`, `img/categorias.png` e `img/cidades.png`) estão corretos. Durante a auditoria de `resumo.md`, foram identificadas e corrigidas uma imprecisão de arredondamento, uma omissão na tabela mensal e ausências de ressalvas metodológicas explícitas.

---

## 2. Arquivos Conferidos

| Artefato | Caminho | O que foi verificado |
| :--- | :--- | :--- |
| CSV original | `data/raw/vendas_papelaria.csv` | Contagem de linhas/colunas, duplicatas exatas, espaços, capitalização, nulos e integridade (SHA-256) |
| Cópia limpa | `data/processed/papelaria_limpa.csv` | Deduplicação, padronização, ausência de nulos/espaços, recálculo linha a linha de `valor_venda` |
| Resumo analítico | `resumo.md` | Conferência de todas as contagens, médias, medianas, percentis, correlações, subtotais e conclusões |
| Código dos gráficos | `src/multiagents/graficos.py` | Fonte de dados lida, agrupamentos, cálculo de percentuais, escala do eixo Y (`ylim(0, ...)`), formatação em `R$` |
| Gráficos gerados | `img/categorias.png`, `img/cidades.png` | Inspeção visual dos valores exibidos, títulos, eixos começando em zero e nota de faturamento ≠ lucro |

---

## 3. Recálculo Independente — Total Vendido e Quantidade de Vendas

Os números foram recalculados de forma independente por dois métodos distintos: (a) leitura direta via módulo padrão `csv` + aritmética exata `Decimal`, e (b) `pandas.read_csv`.

### 3.1 Totais gerais (comparação Bruto × Limpo)

| Métrica | CSV Original (`vendas_papelaria.csv`) | Cópia Limpa (`papelaria_limpa.csv`) | Diferença | Motivo |
| :--- | :---: | :---: | :---: | :--- |
| **Quantidade de vendas (linhas)** | 182 | **180** | -2 | Remoção das 2 duplicatas exatas (`V0010` e `V0020`) |
| **IDs únicos (`id_venda`)** | 180 | **180** | 0 | Chave primária 100% única após deduplicação |
| **Quantidade total de itens (`quantidade`)** | 550 | **548** | -2 | 1 item de `V0010` + 1 item de `V0020` removidos |
| **Total vendido (`valor_venda`)** | R$ 20.066,00 | **R$ 20.059,00** | -R$ 7,00 | `2 × (1 × 3,50)` das vendas duplicadas |

- **Conferência linha a linha de `valor_venda`:** todas as `180` linhas de `papelaria_limpa.csv` satisfazem exatamente `Decimal(quantidade) * Decimal(preco_unitario) == Decimal(valor_venda)` (`0` divergências).
- **Verificação da transformação bruto → limpo:** comparado o CSV original após `drop_duplicates()` com `papelaria_limpa.csv`. A ordem e o conjunto de `id_venda` são idênticos, com exatamente **13 alterações pontuais de campo**:
  - `cidade` (6 registros): `' Santos '` (`V0009`, `V0049`), `' Campinas '` (`V0029`, `V0069`), `' Sorocaba '` (`V0089`, `V0109`) → sem espaços laterais.
  - `categoria` (3 registros): `'acessórios'` (`V0012`, `V0034`, `V0078`) → `'Acessórios'`.
  - `forma_pagamento` (4 registros): vazio (`V0004`, `V0018`, `V0067`, `V0121`) → `'Não informado'`.

### 3.2 Soma por categoria vs. Total geral

| Categoria | Qtd. Vendas | Qtd. Itens | Total Vendido (R$) | Participação Exata | Participação (1 casa, gráfico) | Valor Médio / Venda |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Acessórios | 65 | 196 | 10.517,00 | 52,43% | 52,4% | R$ 161,80 |
| Livros | 54 | 161 | 7.438,00 | 37,08% | 37,1% | R$ 137,74 |
| Papelaria | 61 | 191 | 2.104,00 | 10,49% | 10,5% | R$ 34,49 |
| **Soma das categorias** | **180** | **548** | **20.059,00** | **100,00%** | **100,0%** | **R$ 111,44** |
| **Total geral da base limpa** | **180** | **548** | **20.059,00** | **100,00%** | — | **R$ 111,44** |

- **Resultado:** a soma por categoria coincide **exatamente** com o total geral em todas as métricas (`180` vendas, `548` itens e `R$ 20.059,00`).

### 3.3 Demais quebras conferidas (Cidade, Forma de Pagamento e Mês)

- **Por cidade:**
  - Campinas: `70` vendas | `205` itens | `R$ 8.578,00` (`42,76%` exato; `42,8%` com 1 casa) | média `R$ 122,54`
  - Santos: `60` vendas | `191` itens | `R$ 6.937,50` (`34,59%` exato; `34,6%` com 1 casa) | média `R$ 115,625` (**R$ 115,63**)
  - Sorocaba: `50` vendas | `152` itens | `R$ 4.543,50` (`22,65%` exato; `22,7%` com 1 casa) | média `R$ 90,87`
  - **Soma:** `180` vendas | `548` itens | **`R$ 20.059,00`** (`100,00%` exato; `100,1%` pela soma dos rótulos arredondados a 1 casa decimal).
- **Por forma de pagamento:**
  - Dinheiro: `56` vendas | `174` itens | `R$ 7.456,00` | média `R$ 133,14`
  - Pix: `68` vendas | `223` itens | `R$ 6.831,50` | média `R$ 100,46`
  - Cartão: `52` vendas | `139` itens | `R$ 5.135,50` | média `R$ 98,76`
  - Não informado: `4` vendas | `12` itens | `R$ 636,00` | média `R$ 159,00`
  - **Soma:** `180` vendas | `548` itens | **`R$ 20.059,00`**.
- **Por mês:**
  - `2026-01` (31 dias): `62` vendas | `178` itens | `R$ 6.235,00` | média/venda `R$ 100,56` | média/dia `R$ 201,13`
  - `2026-02` (28 dias): `56` vendas | `177` itens | `R$ 6.181,00` | média/venda `R$ 110,38` | média/dia `R$ 220,75`
  - `2026-03` (31 dias): `62` vendas | `193` itens | `R$ 7.643,00` | média/venda `R$ 123,27` | média/dia `R$ 246,55`
  - **Soma:** `180` vendas | `548` itens | **`R$ 20.059,00`**.

---

## 4. Auditoria de `src/multiagents/graficos.py` e das Imagens Geradas

- **Base utilizada:** confirmado nas linhas 131 e 134 de `graficos.py` que o script lê `data/processed/papelaria_limpa.csv` (e não o arquivo bruto com duplicatas).
- **Agregação:** usa `df.groupby("categoria")["valor_venda"].sum()` (linha 149) e `df.groupby("cidade")["valor_venda"].sum()` (linha 164), produzindo exatamente os totais conferidos (`R$ 10.517,00`, `R$ 7.438,00`, `R$ 2.104,00` e `R$ 8.578,00`, `R$ 6.937,50`, `R$ 4.543,50`).
- **Eixos e escala:** confirmado `ax.set_ylim(0, valor_maximo * 1.22)` (linha 73) — ambas as visualizações começam em `R$ 0`.
- **Formatação e semântica:** títulos em português orientados ao achado, valores em reais (`R$`) no eixo Y e acima das barras, e nota explícita no rodapé informando que os valores representam **valor bruto vendido, não lucro**.
- **Observação de arredondamento em `cidades.png`:** os rótulos exibem 1 casa decimal (`42,8%`, `34,6%`, `22,7%`), cuja soma aparente é `100,1%` devido ao arredondamento individual para cima em todos os três termos (`42,76%`, `34,59%`, `22,65%` somam exatos `100,00%`). Não há erro de cálculo no código.

---

## 5. Erros e Lacunas Encontrados e Corrigidos em `resumo.md`

1. **[Corrigido — Precisão numérica] Valor médio por venda de Santos (`115,62` → `115,63`):**
   - Em `resumo.md` (seção 5), constava `115,62` para o valor médio por venda de Santos (`R$ 6.937,50 / 60 = 115,625`). Pelo arredondamento padrão (*half-up*), o valor correto com 2 casas decimais é **`115,63`** (o valor anterior resultava de arredondamento bancário *half-to-even*). Corrigido em `resumo.md`.
2. **[Corrigido — Completude] Quantidade de itens por mês omitida (`—` → `178`, `177`, `193`):**
   - As linhas mensais (`2026-01`, `2026-02`, `2026-03`) na tabela da seção 5 traziam `—` na coluna `Quantidade`, apesar de a soma existir na base (`178 + 177 + 193 = 548`). Preenchido em `resumo.md`.
3. **[Corrigido — Transparência/Ressalva] Diferença entre valor bruto vendido e lucro:**
   - Embora os gráficos e as respostas já alertassem que `valor_venda` não é lucro, `resumo.md` usava o termo "Faturamento" sem explicitar que não há dados de custo, impostos ou margem. Adicionada ressalva explícita na seção 5 e ajustado o cabeçalho da tabela para `Valor Vendido (R$)` e `Valor Médio por Venda (R$)`.
4. **[Corrigido — Armadilha de período desigual] Comparação de fevereiro (28 dias) com janeiro e março (31 dias):**
   - A queda no total mensal de fevereiro (`R$ 6.181,00` e `56` vendas vs. `R$ 6.235,00` e `62` vendas em janeiro) ocorre porque fevereiro tem 28 dias (3 dias a menos). Como há exatamente 2 vendas/dia, o valor médio vendido **por dia** cresceu de forma contínua (`R$ 201,13/dia` → `R$ 220,75/dia` → `R$ 246,55/dia`). Nota adicionada em `resumo.md`.
5. **[Corrigido — Tamanho de amostra] Grupo `Não informado` (`n = 4`):**
   - Adicionada ressalva na seção 6 de `resumo.md` para não generalizar o valor médio de `Não informado` (`R$ 159,00`), pois se baseia em apenas 4 transações (`2,22%` da base).

---

## 6. Checklist Final (`validate-data`)

- [x] Fonte original (`data/raw/vendas_papelaria.csv`) preservada e separada da cópia tratada (`data/processed/papelaria_limpa.csv`).
- [x] Deduplicação verificada (`182 → 180` vendas únicas; `0` IDs duplicados).
- [x] Subtotais por categoria, cidade, forma de pagamento e mês somam exatamente `180` vendas, `548` itens e `R$ 20.059,00`.
- [x] Cálculos de média geral (`R$ 111,44`) não sofrem de erro de "média das médias" (a média simples dos valores médios por categoria seria `R$ 111,34`, distinta da média ponderada correta `R$ 111,44`).
- [x] Gráficos usam a base limpa correta, barras começam em zero e unidades monetárias estão em reais (`R$`).
- [x] Ressalvas obrigatórias (faturamento bruto ≠ lucro, meses de 28 vs. 31 dias, arredondamento de 1 casa em `cidades.png` e amostra `n = 4`) documentadas.
