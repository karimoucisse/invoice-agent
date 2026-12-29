from typing import Literal

Sex = Literal["male", "female"]
ActivityLevel = Literal["sedentary", "moderate", "active", "very_active"]
Goal = Literal["lose_weight", "maintain", "gain_muscle"]

# Coefficients EFSA (2013). Ils décrivent la journée entière, sport compris.
ACTIVITY_FACTORS: dict[ActivityLevel, float] = {
    "sedentary": 1.4,  # travail assis, presque pas de sport
    "moderate": 1.6,  # travail assis et sport régulier, ou travail debout
    "active": 1.8,  # travail debout et sport régulier
    "very_active": 2.0,  # travail physique ou entraînement quotidien
}

# Ajustements en pourcentage : ils s'adaptent au gabarit de la personne.
GOAL_FACTORS: dict[Goal, float] = {
    "lose_weight": 0.85,
    "maintain": 1.0,
    "gain_muscle": 1.10,
}

MIN_BMI_FOR_WEIGHT_LOSS = 18.5  # seuil de maigreur de l'OMS


def bmr(poids_kg: float, taille_cm: float, age: int, sex: Sex) -> float:
    """Métabolisme de base en kcal/jour (équation de Mifflin-St Jeor, 1990)."""
    constante = 5 if sex == "male" else -161
    return 10 * poids_kg + 6.25 * taille_cm - 5 * age + constante


def bmi(poids_kg: float, taille_cm: float) -> float:
    """Indice de masse corporelle (IMC)."""
    return poids_kg / (taille_cm / 100) ** 2


def calories_needed(
    poids_kg: float,
    taille_cm: float,
    age: int,
    sex: Sex,
    activity_level: ActivityLevel,
    goal: Goal,
) -> float:
    """Calories cibles par jour : BMR × activité × objectif.

    Lève ValueError si une perte de poids est demandée avec un IMC trop bas.
    À n'appeler qu'après avoir vérifié `has_medical_restriction`.
    """
    if goal == "lose_weight" and bmi(poids_kg, taille_cm) < MIN_BMI_FOR_WEIGHT_LOSS:
        raise ValueError("Perte de poids refusée : IMC inférieur à 18,5")

    maintenance = bmr(poids_kg, taille_cm, age, sex) * ACTIVITY_FACTORS[activity_level]
    return maintenance * GOAL_FACTORS[goal]
