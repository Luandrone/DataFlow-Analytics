# DataFlow Analytics

Projeto de Engenharia de Dados que implementa um pipeline ETL utilizando dados de filmes da API do The Movie Database (TMDB).

O projeto realiza a extração, transformação e carga de dados em um banco MySQL, disponibilizando informações para consultas e análises SQL.

## Funcionalidades

- Extração de filmes populares pela API REST do TMDB.
- Armazenamento dos dados brutos em arquivos JSON.
- Limpeza, padronização e validação da qualidade dos dados com Pandas (valores numéricos, datas e gêneros).
- Geração de arquivos CSV.
- Carga e atualização de registros no MySQL.
- Orquestração das etapas ETL por um único comando.
- Consultas SQL e views para análises por gênero.
- Testes automatizados com Unittest.

## Arquitetura

**Fluxo ETL:**

TMDB API → Python / Requests → JSON → Pandas → CSV → MySQL → SQL Analytics

O pipeline é dividido em três etapas:

1. **Extract:** coleta os filmes e armazena os dados brutos.
2. **Transform:** limpa, padroniza e prepara os dados.
3. **Load:** insere ou atualiza os registros no MySQL.

## Tecnologias

- **Python 3.11:** linguagem principal.
- **Pandas:** processamento e transformação de dados.
- **Requests:** integração com a API do TMDB.
- **MySQL 8:** armazenamento relacional.
- **Unittest:** testes automatizados.
- **Git e GitHub:** controle de versão e hospedagem.

## Estrutura do projeto

```text
DataFlow-Analytics/
├── data/
│   ├── raw/
│   └── processed/
├── logs/
├── scripts/
│   ├── sql/
│   ├── extract_popular_movies.py
│   ├── transform_popular_movies.py
│   ├── load_popular_movies.py
│   └── run_pipeline.py
├── src/
│   ├── extraction/
│   ├── transformation/
│   └── loading/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Instalação e configuração

Clone o repositório:

```bash
git clone https://github.com/Luandrone/DataFlow-Analytics.git
cd DataFlow-Analytics
```

Crie e ative o ambiente virtual (Windows / PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Configure o arquivo `.env` na raiz do projeto, utilizando `.env.example` como referência. Informe as credenciais da API do TMDB e do MySQL.

Prepare o banco de dados MySQL e a tabela `movies` conforme a configuração do projeto.

**Importante:** não publique o arquivo `.env` nem suas credenciais.

## Execução

Execute o pipeline a partir da raiz do projeto:

```powershell
python scripts/run_pipeline.py --max-pages 3 --language pt-BR
```

- `--max-pages`: define a quantidade máxima de páginas extraídas.
- `--language`: define o idioma da consulta à API.

Os registros de execução são armazenados em `logs/pipeline.log`.

## Análises SQL

As consultas estão disponíveis em `scripts/sql/analytics_queries.sql`.

O projeto possui duas views analíticas:

- **vw_movie_genres:** relaciona os filmes aos seus gêneros.
- **vw_genre_analytics:** apresenta a quantidade de filmes e a média das avaliações por gênero.

## Testes automatizados

Execute os testes na raiz do projeto:

```bash
python -m unittest discover -s tests -t . -v
```

O projeto possui **16 testes automatizados**, executados com sucesso localmente e pelo GitHub Actions.
