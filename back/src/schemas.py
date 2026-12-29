from pydantic import BaseModel, Field
from typing import List, Optional, Annotated
from datetime import date


class Seller(BaseModel):
	"""Seller schema."""
	nom: Annotated[
		str,
		Field(
			description="Nom du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None
	adresse: Annotated[
		str,
		Field(
			description="Adresse complète du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None
	siren: Annotated[
		str,
		Field(
			description="Numéro SIREN du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None
	forme_juridique: Annotated[
		str,
		Field(
			description="Forme juridique du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None
	capital_social: Annotated[
		str,
		Field(
			description="Capital social du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None
	numero_tva: Annotated[
		str,
		Field(
			description="Numéro de TVA intracommunautaire du vendeur ou de l'entreprise émettrice de la facture.",
		)
	] = None


class Invoice(BaseModel):
	"""Invoice schema."""

	numero: Annotated[
		str,
		Field(
			description="Numéro unique à chaque facture, basé sur une séquence chronologique et continue.",
		)
	] = None
	date_emission: Annotated[
		date,
		Field(
			description="Date à laquelle la facture est émise.",
		)
	] = None
	date_prestation: Annotated[
		date,
		Field(
			description="Date à laquelle le service ou la prestation est réalisée.",
		)
	] = None
	numero_bon_commande: Annotated[
		str,
		Field(
			description="Numéro du bon de commande associé à la facture.",
		)
	] = None

class Buyer(BaseModel):
	"""Buyer schema."""
	nom: Annotated[
		str,
		Field(
			description="Nom de l'acheteur ou de l'entreprise destinataire de la facture.",
		)
	] = None
	adresse: Annotated[
		str,
		Field(
			description="Adresse complète de l'acheteur ou de l'entreprise destinataire de la facture.",
		)
	] = None
	numero_tva: Annotated[
		str,
		Field(
			description="Numéro de TVA intracommunautaire de l'acheteur ou de l'entreprise destinataire de la facture.",
		)
	] = None
