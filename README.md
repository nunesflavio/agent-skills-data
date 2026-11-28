# multiagents

Projeto prático do curso de **Análise de Dados com Python**, voltado à exploração, tratamento, visualização e validação de dados em Python com suporte de fluxos e *skills* de agentes.

> **Sobre os dados:** todas as planilhas e arquivos CSV presentes em `data/` contêm **dados fictícios** elaborados exclusivamente para fins didáticos e de experimentação. Por esse motivo, os conjuntos de dados são **versionados no repositório** (não sendo ignorados no `.gitignore`).

## Requisitos

- Python `>=3.14`
- [Poetry](https://python-poetry.org/) (`poetry-core >=2.0.0,<3.0.0`)

## Instalação

```bash
poetry install
```

## Estrutura do projeto

```text
multiagents/
├── .agents/
│   └── skills/          # Skills personalizadas do projeto (SKILL.md)
├── data/
│   ├── raw/             # Dados brutos fictícios (preservados sem alteração)
│   └── processed/       # Bases limpas e prontas para análise
├── img/                 # Gráficos gerados em PNG
├── notebooks/           # Notebooks de exploração e prototipagem
├── src/
│   └── multiagents/     # Código-fonte principal do pacote (ex.: graficos.py)
├── tests/               # Testes automatizados
├── .gitignore
├── pyproject.toml       # Configuração do projeto e dependências (Poetry)
├── resumo.md            # Relatório de exploração e tratamento dos dados
├── verificacao.md       # Relatório de validação e auditoria da análise
└── README.md
```

## Executando os gráficos

```bash
poetry run python src/multiagents/graficos.py
```

O script lê `data/processed/papelaria_limpa.csv` e gera os gráficos `img/categorias.png` e `img/cidades.png`.

## Executando testes

```bash
poetry run pytest
```

## Skills do projeto

As Agent Skills específicas deste workspace devem ser criadas em `.agents/skills/<nome-da-skill>/SKILL.md`, contendo o frontmatter YAML (`name` e `description`) e as instruções da skill.

> **Nota:** A pasta `skills/system/`, quando presente, é gerada automaticamente pelo ambiente ACP/Antigravity para skills internas do sistema (como `run-workflow`), estando listada no `.gitignore` e não devendo ser usada para skills customizadas do projeto.
