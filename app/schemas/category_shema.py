from pydantic import BaseModel, ConfigDict, Field


# Schéma pour créer une catégorie
class CategoryCreation(BaseModel):
    category_name: str = Field(
        ...,
        min_length=1,
        max_length=100
    )
    description: str | None = None


# Schéma pour retourner une catégorie
class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    description: str | None = None
    model_config = ConfigDict(
        from_attributes=True
    )