"""Carga inicial do catálogo (idempotente)."""
from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select

from .database import SessionLocal, init_db
from .models import Product, ProductSize

# Catálogo de demonstração: ~10 peças com tamanhos e estoque.
# (nome, descricao, preco, categoria, imagem_url, [(tamanho, estoque), ...])
CATALOGO = [
    (
        "Vestido Midi Linho",
        "Vestido midi em linho leve, caimento fluido p/ o verão.",
        Decimal("289.90"),
        "Vestidos",
        "https://images.unsplash.com/photo-1515372039744-b8f02a3ae446",
        [("PP", 3), ("P", 5), ("M", 4), ("G", 2)],
    ),
    (
        "Blazer Alfaiataria",
        "Blazer estruturado de alfaiataria, ombro marcado.",
        Decimal("459.00"),
        "Casacos",
        "https://images.unsplash.com/photo-1591047139829-d91aecb6caea",
        [("P", 2), ("M", 3), ("G", 3), ("GG", 1)],
    ),
    (
        "Calça Pantalona",
        "Calça pantalona de cintura alta, tecido encorpado.",
        Decimal("219.90"),
        "Calças",
        "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1",
        [("PP", 4), ("P", 6), ("M", 5), ("G", 3), ("GG", 2)],
    ),
    (
        "Camisa Seda Off-White",
        "Camisa de seda com toque acetinado, gola clássica.",
        Decimal("329.00"),
        "Camisas",
        "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf",
        [("P", 4), ("M", 4), ("G", 2)],
    ),
    (
        "Saia Plissada",
        "Saia plissada midi, movimento elegante a cada passo.",
        Decimal("199.90"),
        "Saias",
        "https://images.unsplash.com/photo-1583496661160-fb5886a0aaaa",
        [("PP", 2), ("P", 3), ("M", 3), ("G", 1)],
    ),
    (
        "Tricô Gola Alta",
        "Tricô macio de gola alta, perfeito p/ dias frios.",
        Decimal("179.90"),
        "Tricôs",
        "https://images.unsplash.com/photo-1576566588028-4147f3842f27",
        [("P", 5), ("M", 6), ("G", 4), ("GG", 2)],
    ),
    (
        "Vestido Slip Cetim",
        "Vestido slip de cetim, alças finas, brilho discreto.",
        Decimal("259.90"),
        "Vestidos",
        "https://images.unsplash.com/photo-1566174053879-31528523f8ae",
        # Esgotado de propósito no PP p/ demonstrar validação de estoque.
        [("PP", 0), ("P", 3), ("M", 4), ("G", 2)],
    ),
    (
        "Jaqueta Jeans",
        "Jaqueta jeans clássica com lavagem média.",
        Decimal("249.00"),
        "Casacos",
        "https://images.unsplash.com/photo-1551537482-f2075a1d41f2",
        [("P", 3), ("M", 5), ("G", 4), ("GG", 1)],
    ),
    (
        "Blusa Cropped Canelada",
        "Blusa cropped canelada de algodão, modelagem justa.",
        Decimal("89.90"),
        "Blusas",
        "https://images.unsplash.com/photo-1564257631407-4deb1f99d992",
        [("PP", 6), ("P", 8), ("M", 5), ("G", 3)],
    ),
    (
        "Macacão Pantacourt",
        "Macacão pantacourt com amarração na cintura.",
        Decimal("309.90"),
        "Macacões",
        "https://images.unsplash.com/photo-1490481651871-ab68de25d43d",
        [("P", 2), ("M", 3), ("G", 2)],
    ),
]


def seed() -> None:
    """Popula o catálogo se ainda estiver vazio (idempotente)."""
    init_db()
    with SessionLocal() as db:
        # Se já houver qualquer produto, não faz nada (evita duplicar).
        if db.scalar(select(Product).limit(1)) is not None:
            return

        for nome, descricao, preco, categoria, imagem_url, tamanhos in CATALOGO:
            produto = Product(
                nome=nome,
                descricao=descricao,
                preco=preco,
                categoria=categoria,
                imagem_url=imagem_url,
                tamanhos=[
                    ProductSize(tamanho=t, estoque=e) for t, e in tamanhos
                ],
            )
            db.add(produto)

        db.commit()


if __name__ == "__main__":
    seed()
    print("Catálogo populado.")
