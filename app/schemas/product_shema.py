# Déclare les éléments Python de ce module.
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


# 1. Schéma pour créer un produit
# Décrit les champs nécessaires pour créer ou modifier un produit.
class ProductCreation(BaseModel):
    # Identifiant de la catégorie ou référence vers celle-ci.
    category_id: int = Field(gt=0)
    # Nom du produit, conservé dans la ligne historique si nécessaire.
    product_name: str = Field(
        min_length=1,
        max_length=150
    )
    # Description facultative de cet élément.
    description: str | None = None
    # Prix courant du produit.
    price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=0
    )
    # Nombre d'unités de cet article.
    quantity: int = Field(
        default=0,
        ge=0
    )
    # Indique si le produit est proposé au menu.
    is_available: bool = True


# 2. Schéma pour retourner un produit
# Décrit les informations d'un produit renvoyées par l'API.
class ProductResponse(BaseModel):
    # Identifiant du produit ou référence vers le catalogue.
    product_id: int
    # Identifiant de la catégorie ou référence vers celle-ci.
    category_id: int
    # Nom du produit, conservé dans la ligne historique si nécessaire.
    product_name: str
    # Description facultative de cet élément.
    description: str | None = None
    # Chemin de l'image associée au produit.
    image_url: str | None = None
    # Prix courant du produit.
    price: Decimal
    # Nombre d'unités de cet article.
    quantity: int
    # Indique si le produit est proposé au menu.
    is_available: bool
    # Date et heure de création enregistrées en base.
    created_at: datetime
    model_config = ConfigDict(
        from_attributes=True
    )