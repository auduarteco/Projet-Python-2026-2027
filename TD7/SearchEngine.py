import os
import re
import sys
from collections import Counter
from math import log, sqrt
from typing import Iterable

import pandas as pd
from tqdm import tqdm

_corpus_path = os.path.abspath(
	os.path.join(os.path.dirname(__file__), "..", "TP", "TP_3-4", "TP4")
)
if _corpus_path not in sys.path:
	sys.path.insert(0, _corpus_path)

from Corpus import Corpus


def _tokeniser(texte: str) -> list[str]:
	texte = re.sub(r"<[^>]*>", " ", texte).lower()
	texte = re.sub(r"[\r\n]+", " ", texte)
	texte = re.sub(r"\d+", " ", texte)
	return re.sub(r"[^\w']+", " ", texte).strip().split()


class SearchEngine:
	"""Moteur de recherche TF-IDF construit à partir d'un objet Corpus."""

	RESULT_COLUMNS = ["id", "titre", "auteur", "url", "score", "texte"]

	def __init__(self, corpus: Corpus) -> None:
		self.corpus = corpus
		self.documents = list(corpus.id2doc.values())

		frequences: Counter[str] = Counter()
		frequence_documents: Counter[str] = Counter()
		comptages_documents: list[Counter[str]] = []

		for document in tqdm(self.documents, desc="Construction TF-IDF", unit="document"):
			comptages = Counter(_tokeniser(document.texte))
			comptages_documents.append(comptages)
			frequences.update(comptages)
			frequence_documents.update(comptages.keys())

		nombre_documents = len(self.documents)
		self.vocab: dict[str, dict[str, int | float]] = {}
		for identifiant, mot in enumerate(sorted(frequences)):
			df = frequence_documents[mot]
			idf = log((1 + nombre_documents) / (1 + df)) + 1
			self.vocab[mot] = {
				"id": identifiant,
				"tf": frequences[mot],
				"df": df,
				"idf": idf,
			}

		self.mat_TF: list[list[int]] = [
			[comptages.get(mot, 0) for mot in self.vocab]
			for comptages in comptages_documents
		]
		self.mat_TFxIDF: list[list[float]] = [
			[
				frequence * float(self.vocab[mot]["idf"])
				for mot, frequence in zip(self.vocab, ligne)
			]
			for ligne in self.mat_TF
		]

	def search(self, mots_cles: str | Iterable[str], n: int) -> pd.DataFrame:
		"""Retourne les n documents les plus proches de la requête par cosinus."""
		if n < 0:
			raise ValueError("Le nombre de résultats doit être positif ou nul.")
		if n == 0 or not self.documents:
			return pd.DataFrame(columns=self.RESULT_COLUMNS)

		if isinstance(mots_cles, str):
			requete = mots_cles
		else:
			requete = " ".join(mots_cles)
		comptages_requete = Counter(_tokeniser(requete))
		vecteur_requete = [
			comptages_requete.get(mot, 0) * float(informations["idf"])
			for mot, informations in self.vocab.items()
		]
		norme_requete = sqrt(sum(valeur * valeur for valeur in vecteur_requete))
		if norme_requete == 0:
			return pd.DataFrame(columns=self.RESULT_COLUMNS)

		resultats: list[dict[str, object]] = []
		for identifiant, (document, vecteur_document) in enumerate(
			zip(self.documents, self.mat_TFxIDF)
		):
			norme_document = sqrt(
				sum(valeur * valeur for valeur in vecteur_document)
			)
			if norme_document == 0:
				continue
			produit = sum(
				a * b for a, b in zip(vecteur_requete, vecteur_document)
			)
			score = produit / (norme_requete * norme_document)
			if score > 0:
				resultats.append({
					"id": identifiant,
					"titre": document.titre,
					"auteur": document.auteur,
					"url": document.url,
					"score": score,
					"texte": document.texte,
				})

		resultats.sort(key=lambda resultat: (-float(resultat["score"]), int(resultat["id"])))
		return pd.DataFrame(resultats[:n], columns=self.RESULT_COLUMNS)
