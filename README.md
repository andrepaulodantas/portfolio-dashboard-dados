# Mercadinho Aurora

Pipeline de vendas de uma rede de minimercados e o painel que lê esse dado.
Sales pipeline for a mini-market chain, and the dashboard that reads it.

![Painel de vendas do Mercadinho Aurora. O recorte é o primeiro semestre de 2026, com receita líquida, cupons, ticket médio, unidades, série semanal, categorias, lojas e ranking de produtos. / Mercadinho Aurora sales dashboard for the first half of 2026: net revenue, tickets, average ticket, units, a weekly series, categories, stores and a product ranking.](docs/screenshot.png)

A figura acima é o painel depois de um `python -m aurora.pipeline` com a semente 42. A série do gráfico está em semanas, de segunda a domingo. A última semana termina em 30 de junho e por isso a linha cai na ponta.
The figure above is the dashboard after `python -m aurora.pipeline` with seed 42. The chart is weekly, Monday to Sunday. The last week ends on 30 June, so the line drops at the right edge.

## English

Mercadinho Aurora is a fictional eight-store chain. This repository builds a semester of receipts, checks data quality, writes Parquet and DuckDB, and serves a dashboard. There is no customer data: the series is synthetic and, with seed 42, it is the same every time. That run writes a fact table of 147,953 rows, 49,427 tickets and R$ 3,276,917.48 in net revenue.

![Mercadinho Aurora sales dashboard for the first half of 2026.](docs/screenshot.png)

```mermaid
flowchart LR
  gen["Synthetic generator"] --> raw["Raw Parquet"]
  raw --> qa["Quality checks"]
  qa --> tr["pandas transforms"]
  tr --> cur["Curated Parquet"]
  tr --> db["DuckDB"]
  db --> api["FastAPI"]
  api --> ui["Next.js dashboard"]
```

The generator draws tickets from a fixed seed. Each store has a base traffic level; weekends and the turn of the month raise volume; drinks weigh more in January, February and March; bakery and produce weigh more on weekends. On Wednesdays, part of grocery and cleaning goes on an 8% promotion. Each line is closed in cents: gross = quantity × price, discount = gross × rate, net = gross − discount.

### Stack

| Layer | Tool | Version used here |
| --- | --- | --- |
| Language | Python | 3.12.3 (3.11 minimum) |
| Tables | pandas | 3.1.2 |
| Numerics | NumPy | 2.5.5 |
| Columnar files | PyArrow | 26.0.1 |
| Analytical store | DuckDB | 2.0.1 |
| API | FastAPI | 0.166.0 |
| Server | Uvicorn | 0.56.0 |
| Tests | pytest | 9.2.0 |
| Interface | Next.js | 15.5.29 |
| UI | React | 19.3.1 |
| UI language | TypeScript | 5.9.3 |
| Style | Tailwind CSS | 3.4.19 |
| Charts | Recharts | 2.15.4 |
| Node.js | Node and npm | 22.23.5 and 10.9.9 |

### Data model

The fact grain is a receipt line: one row per product inside a sale. The receipt is `sale_id`. Net revenue is the sum of `net_amount`. Average ticket is that sum divided by the number of distinct receipts.

`dim_store`: `store_id`, `store_name`, `short_name`, `city`, `state`, `region`.

`dim_product`: `product_id`, `sku`, `product_name`, `category`, `unit_price`, `sold_by` (`un` or `kg`).

`fact_sales`: the keys and names above, plus `line_id`, `sale_id`, `sale_date`, `quantity`, `unit_price`, `discount_rate`, `gross_amount`, `discount_amount`, `net_amount`.

Categories: Mercearia, Bebidas, Hortifruti, Limpeza, Padaria and Laticínios (grocery, drinks, produce, cleaning, bakery and dairy). Stores are in Niterói, Rio de Janeiro, Belo Horizonte, Curitiba, Porto Alegre, Recife and Fortaleza. The default period is 1 January through 30 June 2026.

Quality checks reject an empty extract, null keys, a repeated `line_id`, non-positive quantity or price, a discount outside 0–0.5, a date outside the period, an unknown store or product, and an amount that does not match the formula. Any failure stops the pipeline with exit code 1 and does not publish the database.

### Layout

```text
.
├── backend/
│   ├── pyproject.toml
│   ├── src/aurora/
│   │   ├── catalog.py        stores and products
│   │   ├── generate.py       synthetic series
│   │   ├── quality.py        checks
│   │   ├── transform.py      cents and aggregations
│   │   ├── load.py           Parquet and DuckDB
│   │   ├── pipeline.py       orchestration
│   │   └── api/              FastAPI reads
│   └── tests/
├── frontend/                 Next.js, Tailwind and Recharts
├── scripts/dev.sh            venv, ETL, API and dashboard
├── docs/screenshot.png
├── docker-compose.yml
├── Dockerfile.api
├── Dockerfile.web
└── .github/workflows/ci.yml
```

`backend/data/` is produced locally and is not committed. It holds `raw/`, `curated/` and `warehouse/aurora.duckdb`.

### Prerequisites

- Git 2.43 or newer
- Python 3.12 (3.11 or newer also works)
- Node.js 22
- npm 10
- A current browser
- Optional: Docker 24 or newer, with Docker Compose v2

The commands below were run with Python 3.12.3, Node.js 22.23.5 and npm 10.9.9.

### Run it locally

1. Clone the repository and enter it.

```bash
git clone https://github.com/andrepaulodantas/portfolio-dashboard-dados.git
cd portfolio-dashboard-dados
```

2. Create the virtual environment and install the package, including test dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"
```

On Windows, the second command is `.venv\Scripts\activate`.

3. Run the ETL. It rebuilds the Parquet files and the DuckDB database under `backend/data/`.

```bash
python -m aurora.pipeline
```

For a shorter window, or another seed:

```bash
python -m aurora.pipeline --start 2026-03-01 --end 2026-03-31 --seed 7
```

4. Start the API, with the virtual environment still active.

```bash
uvicorn aurora.api.main:app --host 127.0.0.1 --port 8000
```

Interactive docs are at <http://127.0.0.1:8000/docs>.

5. In another terminal, install and start the dashboard.

```bash
cd frontend
npm install
npm run dev
```

6. Open <http://127.0.0.1:3000>. Date, category and store filters send the queries again. If the API was already running and you rerun the pipeline, restart the API: the old process can keep the file that was replaced.

`./scripts/dev.sh` does steps 2 through 5: it creates `.venv` when missing, installs, runs the ETL and starts both services. `Ctrl+C` stops both. The script requires Python 3.11 or newer.

### Tests

With the virtual environment active, from the repository root:

```bash
cd backend
pytest
cd ../frontend
npm install
npm run typecheck
```

`pytest` covers the cent calculation, the aggregations, the generator, the quality checks, the pipeline on a short window, and the API against a temporary DuckDB file. The typecheck is `tsc --noEmit`. The same pair of jobs runs in GitHub Actions, on Python 3.12 and Node.js 22.

### Docker

From the repository root:

```bash
docker compose up --build
```

The `api` service builds the series on startup and listens on port 8000. The `web` service listens on port 3000, and the browser calls the API at `http://localhost:8000`.

### API

Every aggregate route takes `start` and `end` (`YYYY-MM-DD`). `category` and `store_id` are optional. Without the DuckDB file they return 503. If `start` is after `end` they return 400.

| Method | Path | Returns |
| --- | --- | --- |
| GET | `/api/health` | `{"status": "ok"}` |
| GET | `/api/meta` | min and max dates, categories, stores, counts |
| GET | `/api/kpis` | net revenue, tickets, average ticket, units, discount |
| GET | `/api/sales/by-period` | series; `granularity` is `day`, `week` or `month` |
| GET | `/api/sales/by-category` | revenue by category |
| GET | `/api/sales/by-store` | revenue by store |
| GET | `/api/products/top` | ranking; `limit` from 1 to 50 |

Weeks start on Monday, the same cut as `date_trunc('week', ...)` in DuckDB.

### Author and license

André Paulo Dantas de Araújo, PhD in Computer Science from Universidade Federal Fluminense (UFF). I work on full-stack development, MLOps, data engineering, computer vision and generative AI.

Contact: andrepaulodantas@gmail.com

MIT license. The text is in `LICENSE`.

## Português

O Mercadinho Aurora é uma rede fictícia de oito lojas. Este repositório gera um semestre de cupons, confere a qualidade, grava Parquet e DuckDB e serve um painel. Não há dado de cliente: a série é sintética e, com a semente 42, sai sempre igual. Nesse recorte o fato tem 147.953 linhas, 49.427 cupons e R$ 3.276.917,48 de receita líquida.

```mermaid
flowchart LR
  gen["Gerador sintético"] --> raw["Parquet bruto"]
  raw --> qa["Checagens de qualidade"]
  qa --> tr["Transformação em pandas"]
  tr --> cur["Parquet curado"]
  tr --> db["DuckDB"]
  db --> api["FastAPI"]
  api --> ui["Dashboard Next.js"]
```

O gerador sorteia os cupons com uma semente fixa. Cada loja tem um movimento de base; fim de semana e virada de mês aumentam o volume; bebidas pesam mais em janeiro, fevereiro e março; padaria e hortifruti pesam mais no fim de semana. Às quartas, parte da mercearia e da limpeza entra em promoção de 8%. O valor de cada linha fecha em centavos: bruto = quantidade × preço, desconto = bruto × taxa, líquido = bruto − desconto.

### Stack

| Camada | Ferramenta | Versão usada aqui |
| --- | --- | --- |
| Linguagem | Python | 3.12.3 (mínimo 3.11) |
| Tabela | pandas | 3.1.2 |
| Números | NumPy | 2.5.5 |
| Arquivo colunar | PyArrow | 26.0.1 |
| Banco analítico | DuckDB | 2.0.1 |
| API | FastAPI | 0.166.0 |
| Servidor | Uvicorn | 0.56.0 |
| Testes | pytest | 9.2.0 |
| Interface | Next.js | 15.5.29 |
| UI | React | 19.3.1 |
| Linguagem da UI | TypeScript | 5.9.3 |
| Estilo | Tailwind CSS | 3.4.19 |
| Gráficos | Recharts | 2.15.4 |
| Node.js | Node e npm | 22.23.5 e 10.9.9 |

### Modelo de dados

O grão do fato é o item do cupom: uma linha por produto dentro de uma venda. O cupom é o `sale_id`. A receita líquida é a soma de `net_amount`. O ticket médio é essa soma dividida pelo número de cupons distintos.

`dim_store`: `store_id`, `store_name`, `short_name`, `city`, `state`, `region`.

`dim_product`: `product_id`, `sku`, `product_name`, `category`, `unit_price`, `sold_by` (`un` ou `kg`).

`fact_sales`: as chaves e os nomes acima, mais `line_id`, `sale_id`, `sale_date`, `quantity`, `unit_price`, `discount_rate`, `gross_amount`, `discount_amount`, `net_amount`.

Categorias: Mercearia, Bebidas, Hortifruti, Limpeza, Padaria e Laticínios. Lojas em Niterói, Rio de Janeiro, Belo Horizonte, Curitiba, Porto Alegre, Recife e Fortaleza. O período padrão é 1º de janeiro a 30 de junho de 2026.

As checagens recusam extrato vazio, chave nula, `line_id` repetido, quantidade ou preço não positivos, desconto fora de 0 a 0,5, data fora do período, loja ou produto desconhecido e valor que não fecha com a fórmula. Se alguma falha, o pipeline para com código 1 e não publica o banco.

### Estrutura

```text
.
├── backend/
│   ├── pyproject.toml
│   ├── src/aurora/
│   │   ├── catalog.py        cadastro de lojas e produtos
│   │   ├── generate.py       série sintética
│   │   ├── quality.py        checagens
│   │   ├── transform.py      centavos e agregações
│   │   ├── load.py           Parquet e DuckDB
│   │   ├── pipeline.py       orquestração
│   │   └── api/              leitura em FastAPI
│   └── tests/
├── frontend/                 Next.js, Tailwind e Recharts
├── scripts/dev.sh            venv, ETL, API e painel
├── docs/screenshot.png
├── docker-compose.yml
├── Dockerfile.api
├── Dockerfile.web
└── .github/workflows/ci.yml
```

A pasta `backend/data/` é gerada na hora e não entra no Git. Ela fica com `raw/`, `curated/` e `warehouse/aurora.duckdb`.

### Pré-requisitos

- Git 2.43 ou superior
- Python 3.12 (3.11 ou superior também serve)
- Node.js 22
- npm 10
- Um navegador atual
- Opcional: Docker 24 ou superior, com Docker Compose v2

Os comandos abaixo foram executados com Python 3.12.3, Node.js 22.23.5 e npm 10.9.9.

### Execução local

1. Clone o repositório e entre na pasta.

```bash
git clone https://github.com/andrepaulodantas/portfolio-dashboard-dados.git
cd portfolio-dashboard-dados
```

2. Crie o ambiente virtual e instale o pacote, com as dependências de teste.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"
```

No Windows, o segundo comando é `.venv\Scripts\activate`.

3. Rode o ETL. Ele recria o Parquet e o DuckDB em `backend/data/`.

```bash
python -m aurora.pipeline
```

Para um recorte menor, ou outra semente:

```bash
python -m aurora.pipeline --start 2026-03-01 --end 2026-03-31 --seed 7
```

4. Suba a API, ainda com o virtualenv ativo.

```bash
uvicorn aurora.api.main:app --host 127.0.0.1 --port 8000
```

A documentação interativa fica em <http://127.0.0.1:8000/docs>.

5. Em outro terminal, instale e suba o painel.

```bash
cd frontend
npm install
npm run dev
```

6. Abra <http://127.0.0.1:3000>. Os filtros de data, categoria e loja disparam de novo as consultas. Se a API já estava no ar e você rodou o pipeline outra vez, reinicie a API: o processo antigo pode continuar com o arquivo que foi substituído.

O atalho `./scripts/dev.sh` faz os passos 2 a 5: cria o `.venv` se faltar, instala, roda o ETL e sobe os dois serviços. `Ctrl+C` encerra os dois. O script pede Python 3.11 ou superior.

### Testes

Com o virtualenv ativo, na raiz do repositório:

```bash
cd backend
pytest
cd ../frontend
npm install
npm run typecheck
```

`pytest` cobre o cálculo em centavos, as agregações, o gerador, as checagens de qualidade, o pipeline numa janela curta e a API em cima de um DuckDB temporário. O typecheck é o `tsc --noEmit`. O mesmo par de jobs roda no GitHub Actions, em Python 3.12 e Node.js 22.

### Docker

Na raiz:

```bash
docker compose up --build
```

O serviço `api` gera a série ao subir e escuta a porta 8000. O serviço `web` escuta a 3000 e o navegador chama a API em `http://localhost:8000`.

### API

Todas as rotas de agregação recebem `start` e `end` (`AAAA-MM-DD`). `category` e `store_id` são opcionais. Sem o DuckDB, elas respondem 503. Com `start` posterior a `end`, respondem 400.

| Método | Caminho | O que devolve |
| --- | --- | --- |
| GET | `/api/health` | `{"status": "ok"}` |
| GET | `/api/meta` | datas mínima e máxima, categorias, lojas, contagens |
| GET | `/api/kpis` | receita líquida, cupons, ticket médio, unidades, desconto |
| GET | `/api/sales/by-period` | série; `granularity` = `day`, `week` ou `month` |
| GET | `/api/sales/by-category` | receita por categoria |
| GET | `/api/sales/by-store` | receita por loja |
| GET | `/api/products/top` | ranking; `limit` de 1 a 50 |

A semana começa na segunda-feira, o mesmo corte de `date_trunc('week', ...)` no DuckDB.

### Autor e licença

André Paulo Dantas de Araújo, doutor em Ciência da Computação pela Universidade Federal Fluminense (UFF). Trabalho com desenvolvimento full stack, MLOps, engenharia de dados, visão computacional e IA generativa.

Contato: andrepaulodantas@gmail.com

Licença MIT. O texto está em `LICENSE`.
