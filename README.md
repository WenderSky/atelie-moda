# Ateliê — Boutique de moda (full-stack demo)

> ⚠️ **Aviso — código proprietário.** Este repositório é **somente para visualização** (demonstração de portfólio). **Proibido clonar, copiar, usar, modificar ou redistribuir**, no todo ou em parte, sem autorização por escrito. Todos os direitos reservados — ver [LICENSE](LICENSE).


Demonstração full-stack de uma boutique de moda: vitrine de catálogo e sacola
de compras, com **backend REST profissional** em FastAPI e frontend estático.

**🔗 Demo ao vivo:** https://devanshelltech.com.br/demos/loja-roupas/

---

## O que esta demo demonstra

- API REST bem estruturada em **camadas** (router → service → repository).
- Tratamento de **dinheiro com `Decimal`** (2 casas, sem erros de ponto flutuante).
- **Validação de estoque por tamanho** e cálculo da sacola no domínio (service).
- Schemas de entrada/saída com **Pydantic v2** e documentação automática em `/docs`.
- Persistência com **SQLAlchemy 2.x** sobre **SQLite**, com carga inicial idempotente.
- Suíte de **testes automatizados** (pytest + TestClient) cobrindo os fluxos-chave.

## Arquitetura

```
backend/
  app/
    main.py          # app FastAPI, CORS, metadata/tags, /docs, /api/health
    database.py      # engine + sessão SQLAlchemy 2.x (SQLite)
    models.py        # ORM: Product, ProductSize
    schemas.py       # Pydantic v2 (entrada/saída)
    repositories.py  # acesso a dados (sem regra de negócio)
    services.py      # regras: cálculo da sacola + validação de estoque
    seed.py          # ~10 produtos com tamanhos/estoque (idempotente)
    routers/
      products.py    # GET /api/products, GET /api/products/{id}
      bag.py         # POST /api/bag
  tests/             # pytest + TestClient (banco isolado em memória)
frontend/
  index.html         # vitrine estática (HTML/CSS/JS, sem build)
```

Fluxo de uma requisição: **router** (HTTP, validação, erros) → **service**
(regra de negócio, `Decimal`) → **repository** (consultas) → **banco**.

## Como rodar

### Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# popular o catálogo (opcional — também roda no startup)
.venv/bin/python -m app.seed

# subir a API
.venv/bin/uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Documentação interativa: http://127.0.0.1:8000/docs

### Testes

```bash
cd backend
.venv/bin/python -m pytest -q
```

### Frontend

Abra `frontend/index.html` no navegador (página única, sem dependências nem build).

## Endpoints

| Método | Rota                  | Descrição                                                        |
|--------|-----------------------|------------------------------------------------------------------|
| GET    | `/api/health`         | Health check — `{"status":"ok"}`                                 |
| GET    | `/api/products`       | Lista o catálogo. Filtros: `categoria`, `q`; `ordenacao` = `price_asc` \| `price_desc` |
| GET    | `/api/products/{id}`  | Detalhe da peça com tamanhos disponíveis (`404` se não existir)  |
| POST   | `/api/bag`            | Recebe itens `{product_id, tamanho, qty}`, valida estoque por tamanho e devolve a sacola calculada (subtotais + total em `Decimal`) |

Exemplo de corpo do `POST /api/bag`:

```json
[
  { "product_id": 1, "tamanho": "P", "qty": 2 },
  { "product_id": 3, "tamanho": "M", "qty": 1 }
]
```

## Stack

- **Python** 3.9+
- **FastAPI** — framework web e documentação OpenAPI
- **SQLAlchemy** 2.x — ORM
- **SQLite** — banco de dados
- **Pydantic** v2 — validação e serialização
- **pytest** — testes automatizados

---

© 2026 Wender Fernando Azevedo Falido · Devan Shell Tech — Todos os direitos reservados.
Código proprietário, ver [LICENSE](LICENSE).
