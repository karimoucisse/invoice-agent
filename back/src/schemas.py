from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field, field_validator


class Allergen(StrEnum):
    """Les 12 valeurs acceptées par le paramètre `intolerances` de Spoonacular."""

    DAIRY = "dairy"
    EGG = "egg"
    GLUTEN = "gluten"
    GRAIN = "grain"
    PEANUT = "peanut"
    SEAFOOD = "seafood"
    SESAME = "sesame"
    SHELLFISH = "shellfish"
    SOY = "soy"
    SULFITE = "sulfite"
    TREE_NUT = "tree nut"
    WHEAT = "wheat"


# Absents des listes de Spoonacular : à envoyer dans `excludeIngredients`.
ExcludedIngredient = Literal["celery", "mustard", "lupin", "pork", "alcohol"]


def compute_age(birth_date: date) -> int:
    today = date.today()
    birthday_not_reached = (today.month, today.day) < (birth_date.month, birth_date.day)
    return today.year - birth_date.year - birthday_not_reached


class Sport(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=50)]
    sessions_per_week: Annotated[int, Field(ge=1, le=14)]
    minutes_per_session: Annotated[int, Field(ge=10, le=300)]


class UserProfile(BaseModel):
    """Contraintes fixes : l'agent n'a jamais le droit de les assouplir."""

    # Calcul des besoins
    birth_date: date  # format ISO : AAAA-MM-JJ
    sex: Literal["male", "female"]  # sert uniquement à la formule de calcul
    height_cm: Annotated[float, Field(ge=120, le=230)]
    weight_kg: Annotated[float, Field(ge=35, le=250)]
    goal: Literal["lose_weight", "maintain", "gain_muscle"]
    activity_level: Literal["sedentary", "moderate", "active", "very_active"]
    daily_activity: Literal["sedentary", "standing", "physical"]  # hors sport
    # sports: list[Sport]  # liste vide = ne pratique aucun sport

    # Filtrage des recettes (sans valeur par défaut : la réponse est obligatoire)
    allergies: set[Allergen]
    intolerances: set[Allergen]
    excluded_ingredients: set[ExcludedIngredient]
    diet: Literal["none", "vegetarian", "vegan", "pescetarian"]

    # Sécurité : si True, aucun calcul, orientation vers un professionnel de santé
    has_medical_restriction: bool

    @field_validator("birth_date")
    @classmethod
    def must_be_adult(cls, value: date) -> date:
        if not 18 <= compute_age(value) <= 100:
            raise ValueError("L'utilisateur doit avoir entre 18 et 100 ans")
        return value

    @computed_field
    @property
    def age(self) -> int:
        return compute_age(self.birth_date)


class MealPreferences(BaseModel):
    """Préférences : l'agent peut les assouplir, avec l'accord de l'utilisateur."""

    meals_per_day: Annotated[int, Field(ge=1, le=6)] = 3
    max_cook_time_min: Annotated[int, Field(ge=5, le=240)] = 30
    disliked_foods: list[str] = []
