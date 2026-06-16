"""Camada de acesso a dados (repositories). Sem regra de negócio aqui."""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .models import Product


class ProductRepository:
    """Consultas de leitura sobre o catálogo de peças."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        categoria: Optional[str] = None,
        q: Optional[str] = None,
        ordenacao: Optional[str] = None,
    ) -> list[Product]:
        """Lista peças aplicando filtros e ordenação por preço."""
        stmt = select(Product)

        if categoria:
            stmt = stmt.where(Product.categoria == categoria)
        if q:
            # Busca case-insensitive no nome (ilike funciona no SQLite).
            stmt = stmt.where(Product.nome.ilike(f"%{q}%"))

        if ordenacao == "price_asc":
            stmt = stmt.order_by(Product.preco.asc())
        elif ordenacao == "price_desc":
            stmt = stmt.order_by(Product.preco.desc())
        else:
            stmt = stmt.order_by(Product.id.asc())

        return list(self.db.scalars(stmt).all())

    def get(self, product_id: int) -> Optional[Product]:
        """Busca uma peça pelo id, já carregando os tamanhos (selectinload)."""
        stmt = (
            select(Product)
            .where(Product.id == product_id)
            .options(selectinload(Product.tamanhos))
        )
        return self.db.scalars(stmt).first()
