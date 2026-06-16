"""Regras de negócio (services). Cálculo da sacola e validação de estoque."""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

from .models import Product
from .repositories import ProductRepository
from .schemas import BagItemIn, BagItemOut, BagOut

# Dois centavos de precisão p/ todo valor monetário exibido.
CENTAVOS = Decimal("0.01")


def _quantizar(valor: Decimal) -> Decimal:
    """Arredonda um valor monetário p/ 2 casas (meio-pra-cima)."""
    return valor.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


class EstoqueInsuficienteError(Exception):
    """Levantada quando o tamanho não tem estoque p/ a quantidade pedida."""


class ProdutoNaoEncontradoError(Exception):
    """Levantada quando um product_id da sacola não existe."""


class ProductService:
    """Serviço de catálogo (listagem e detalhe)."""

    def __init__(self, repo: ProductRepository) -> None:
        self.repo = repo

    def listar(
        self,
        categoria: Optional[str] = None,
        q: Optional[str] = None,
        ordenacao: Optional[str] = None,
    ) -> list[Product]:
        return self.repo.list(categoria=categoria, q=q, ordenacao=ordenacao)

    def detalhar(self, product_id: int) -> Optional[Product]:
        return self.repo.get(product_id)


class BagService:
    """Serviço da sacola: calcula subtotais/total e valida estoque por tamanho."""

    def __init__(self, repo: ProductRepository) -> None:
        self.repo = repo

    def calcular(self, itens: list[BagItemIn]) -> BagOut:
        """Monta a sacola calculada a partir dos itens enviados.

        Regras:
        - product_id deve existir (senão ProdutoNaoEncontradoError);
        - o tamanho deve existir na peça e ter estoque >= qty
          (senão EstoqueInsuficienteError);
        - subtotal = preco * qty; total = soma dos subtotais; tudo em Decimal.
        """
        itens_out: list[BagItemOut] = []
        total = Decimal("0.00")

        for item in itens:
            produto = self.repo.get(item.product_id)
            if produto is None:
                raise ProdutoNaoEncontradoError(
                    f"Produto {item.product_id} não encontrado."
                )

            # Localiza o tamanho pedido entre os tamanhos da peça.
            size = next(
                (s for s in produto.tamanhos if s.tamanho == item.tamanho), None
            )
            if size is None or size.estoque < item.qty:
                disponivel = size.estoque if size is not None else 0
                raise EstoqueInsuficienteError(
                    f"Estoque insuficiente p/ '{produto.nome}' tamanho "
                    f"{item.tamanho}: pedido {item.qty}, disponível {disponivel}."
                )

            preco_unitario = _quantizar(Decimal(produto.preco))
            subtotal = _quantizar(preco_unitario * item.qty)
            total += subtotal

            itens_out.append(
                BagItemOut(
                    product_id=produto.id,
                    nome=produto.nome,
                    tamanho=item.tamanho,
                    qty=item.qty,
                    preco_unitario=preco_unitario,
                    subtotal=subtotal,
                )
            )

        return BagOut(itens=itens_out, total=_quantizar(total))
