"""Rotas do catálogo de peças."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..repositories import ProductRepository
from ..schemas import Ordenacao, ProductDetailOut, ProductOut
from ..services import ProductService

router = APIRouter(prefix="/api/products", tags=["produtos"])


def get_service(db: Session = Depends(get_db)) -> ProductService:
    """Injeta o serviço de catálogo com seu repositório."""
    return ProductService(ProductRepository(db))


@router.get(
    "",
    response_model=list[ProductOut],
    summary="Listar peças do catálogo",
)
def listar_produtos(
    categoria: Optional[str] = Query(None, description="Filtra por categoria"),
    q: Optional[str] = Query(None, description="Busca textual no nome da peça"),
    ordenacao: Optional[Ordenacao] = Query(
        None, description="Ordena por preço: price_asc | price_desc"
    ),
    service: ProductService = Depends(get_service),
) -> list[ProductOut]:
    produtos = service.listar(categoria=categoria, q=q, ordenacao=ordenacao)
    return [ProductOut.model_validate(p) for p in produtos]


@router.get(
    "/{product_id}",
    response_model=ProductDetailOut,
    summary="Detalhar peça (com tamanhos disponíveis)",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Peça não encontrada"}},
)
def detalhar_produto(
    product_id: int,
    service: ProductService = Depends(get_service),
) -> ProductDetailOut:
    produto = service.detalhar(product_id)
    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Peça não encontrada."
        )
    return ProductDetailOut.model_validate(produto)
