"""Aplicação FastAPI do Ateliê — catálogo de moda + sacola."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import bag, products
from .seed import seed

# Metadados das tags exibidas no /docs.
TAGS_METADATA = [
    {"name": "produtos", "description": "Catálogo de peças do ateliê."},
    {"name": "sacola", "description": "Cálculo da sacola e validação de estoque."},
    {"name": "saúde", "description": "Verificação de disponibilidade da API."},
]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Cria as tabelas e popula o catálogo (idempotente) no startup."""
    init_db()
    seed()
    yield


app = FastAPI(
    title="Ateliê — API da boutique",
    description=(
        "Catálogo de moda com filtros, detalhe por peça e sacola calculada "
        "com validação de estoque por tamanho."
    ),
    version="1.0.0",
    openapi_tags=TAGS_METADATA,
    lifespan=lifespan,
)

# CORS liberado p/ a demo do portfólio (frontend estático consumindo a API).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(bag.router)


@app.get("/api/health", tags=["saúde"], summary="Health check")
def health() -> dict[str, str]:
    """Retorna o estado da API."""
    return {"status": "ok"}
