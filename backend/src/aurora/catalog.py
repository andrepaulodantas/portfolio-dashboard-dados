"""Cadastro fixo da rede Mercadinho Aurora.

Lojas, produtos e a curva de tráfego são referência do gerador. Não vêm de
um sistema externo: a série inteira é sintética e reproduzível.
"""

from __future__ import annotations

from typing import NamedTuple

import pandas as pd

from aurora.schema import PRODUCT_COLUMNS, STORE_COLUMNS


class Store(NamedTuple):
    store_id: int
    store_name: str
    short_name: str
    city: str
    state: str
    region: str
    traffic: float
    price_delta: float


class Product(NamedTuple):
    product_id: int
    sku: str
    product_name: str
    category: str
    unit_price: float
    sold_by: str
    popularity: float


STORES: tuple[Store, ...] = (
    Store(1, "Aurora Centro", "Centro", "Niterói", "RJ", "Sudeste", 1.05, 0.00),
    Store(2, "Aurora Icaraí", "Icaraí", "Niterói", "RJ", "Sudeste", 0.92, 0.02),
    Store(3, "Aurora Copacabana", "Copacabana", "Rio de Janeiro", "RJ", "Sudeste", 1.48, 0.03),
    Store(4, "Aurora Savassi", "Savassi", "Belo Horizonte", "MG", "Sudeste", 1.12, 0.02),
    Store(5, "Aurora Batel", "Batel", "Curitiba", "PR", "Sul", 1.00, 0.01),
    Store(6, "Aurora Moinhos", "Moinhos", "Porto Alegre", "RS", "Sul", 0.88, 0.01),
    Store(7, "Aurora Boa Viagem", "Boa Viagem", "Recife", "PE", "Nordeste", 1.28, 0.00),
    Store(8, "Aurora Aldeota", "Aldeota", "Fortaleza", "CE", "Nordeste", 1.06, 0.02),
)

PRODUCTS: tuple[Product, ...] = (
    Product(1, "MER-ARZ-5", "Arroz tipo 1 5kg", "Mercearia", 28.90, "un", 1.8),
    Product(2, "MER-FEJ-1", "Feijão carioca 1kg", "Mercearia", 8.49, "un", 1.6),
    Product(3, "MER-ACU-1", "Açúcar refinado 1kg", "Mercearia", 4.79, "un", 1.2),
    Product(4, "MER-CAF-500", "Café torrado 500g", "Mercearia", 19.90, "un", 1.5),
    Product(5, "MER-OLE-900", "Óleo de soja 900ml", "Mercearia", 7.49, "un", 1.3),
    Product(6, "MER-MAC-500", "Macarrão espaguete 500g", "Mercearia", 4.69, "un", 1.2),
    Product(7, "MER-FAR-1", "Farinha de trigo 1kg", "Mercearia", 5.29, "un", 0.8),
    Product(8, "MER-MOL-340", "Molho de tomate 340g", "Mercearia", 3.19, "un", 1.0),
    Product(9, "BEB-AGU-15", "Água mineral 1,5L", "Bebidas", 2.99, "un", 1.6),
    Product(10, "BEB-COL-2", "Refrigerante cola 2L", "Bebidas", 8.99, "un", 1.4),
    Product(11, "BEB-SUC-1", "Suco de laranja 1L", "Bebidas", 8.49, "un", 0.9),
    Product(12, "BEB-CER-350", "Cerveja pilsen 350ml", "Bebidas", 3.99, "un", 1.5),
    Product(13, "BEB-GUA-2", "Refrigerante guaraná 2L", "Bebidas", 7.99, "un", 1.2),
    Product(14, "BEB-UVA-1", "Suco de uva 1L", "Bebidas", 10.90, "un", 0.7),
    Product(15, "HOR-BAN", "Banana prata kg", "Hortifruti", 6.49, "kg", 1.4),
    Product(16, "HOR-TOM", "Tomate kg", "Hortifruti", 7.99, "kg", 1.2),
    Product(17, "HOR-BAT", "Batata inglesa kg", "Hortifruti", 4.99, "kg", 1.1),
    Product(18, "HOR-CEB", "Cebola kg", "Hortifruti", 4.49, "kg", 0.9),
    Product(19, "HOR-ALF", "Alface crespa un", "Hortifruti", 3.49, "un", 0.8),
    Product(20, "HOR-MAC", "Maçã gala kg", "Hortifruti", 9.49, "kg", 1.0),
    Product(21, "LIM-DET", "Detergente neutro 500ml", "Limpeza", 2.99, "un", 1.1),
    Product(22, "LIM-SAB", "Sabão em pó 1kg", "Limpeza", 13.90, "un", 0.9),
    Product(23, "LIM-SAN", "Água sanitária 1L", "Limpeza", 4.29, "un", 1.0),
    Product(24, "LIM-PAP", "Papel higiênico 12 rolos", "Limpeza", 19.90, "un", 1.1),
    Product(25, "LIM-DES", "Desinfetante 2L", "Limpeza", 10.50, "un", 0.8),
    Product(26, "PAD-PFR", "Pão francês kg", "Padaria", 16.90, "kg", 1.9),
    Product(27, "PAD-PFO", "Pão de forma 500g", "Padaria", 8.79, "un", 1.0),
    Product(28, "PAD-BIS", "Biscoito cream cracker 400g", "Padaria", 6.29, "un", 0.9),
    Product(29, "PAD-BOL", "Bolo simples un", "Padaria", 18.90, "un", 0.6),
    Product(30, "PAD-PQJ", "Pão de queijo 500g", "Padaria", 16.50, "un", 0.8),
    Product(31, "LAT-LEI", "Leite integral 1L", "Laticínios", 5.69, "un", 1.7),
    Product(32, "LAT-QUE", "Queijo mussarela kg", "Laticínios", 44.90, "kg", 0.7),
    Product(33, "LAT-MAN", "Manteiga 200g", "Laticínios", 12.90, "un", 0.9),
    Product(34, "LAT-IOG", "Iogurte natural 170g", "Laticínios", 3.49, "un", 1.1),
    Product(35, "LAT-REQ", "Requeijão cremoso 220g", "Laticínios", 8.99, "un", 0.8),
    Product(36, "LAT-CON", "Leite condensado 395g", "Laticínios", 7.49, "un", 0.9),
)

CATEGORIES: tuple[str, ...] = (
    "Mercearia",
    "Bebidas",
    "Hortifruti",
    "Limpeza",
    "Padaria",
    "Laticínios",
)


def products_frame() -> pd.DataFrame:
    frame = pd.DataFrame([item._asdict() for item in PRODUCTS])
    return frame[PRODUCT_COLUMNS]


def stores_frame() -> pd.DataFrame:
    frame = pd.DataFrame([item._asdict() for item in STORES])
    return frame[STORE_COLUMNS]
