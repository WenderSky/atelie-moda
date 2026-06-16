"""Rota da sacola (cálculo e validação de estoque)."""
from __future__ import annotations

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..repositories import ProductRepository
from ..schemas import BagItemIn, BagOut
from ..services import (
    BagService,
    EstoqueInsuficienteError,
    ProdutoNaoEncontradoError,
)

router = APIRouter(prefix="/api/bag", tags=["sacola"])


def get_service(db: Session = Depends(get_db)) -> BagService:
    """Injeta o serviço da sacola com seu repositório."""
    return BagService(ProductRepository(db))


@router.post(
    "",
    response_model=BagOut,
    summary="Calcular sacola",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Produto inexistente"},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Estoque insuficiente"},
    },
)
def calcular_sacola(
    itens: list[BagItemIn] = Body(..., description="Itens da sacola"),
    service: BagService = Depends(get_service),
) -> BagOut:
    try:
        return service.calcular(itens)
    except ProdutoNaoEncontradoError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except EstoqueInsuficienteError as exc:
        # 422: requisição bem-formada, mas semanticamente inválida (sem estoque).
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
