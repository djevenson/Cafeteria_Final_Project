# Déclare les éléments Python de ce module.
from pydantic import BaseModel, ConfigDict, Field


# Schéma pour créer une catégorie
# Décrit les champs reçus pour une catégorie.
class CategoryCreation(BaseModel):
    # Nom de la catégorie du catalogue.
    category_name: str = Field(
        ...,
        min_length=1,
        max_length=100
    )
    # Description facultative de cet élément.
    description: str | None = None


# Schéma pour retourner une catégorie
# Décrit une catégorie renvoyée par l'API.
class CategoryResponse(BaseModel):
    # Identifiant de la catégorie ou référence vers celle-ci.
    category_id: int
    # Nom de la catégorie du catalogue.
    category_name: str
    # Description facultative de cet élément.
    description: str | None = None
    model_config = ConfigDict(
        from_attributes=True
    )