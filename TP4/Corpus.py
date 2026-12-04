import re
import json
from bisect import bisect_right
from collections import Counter

import pandas as pd

import Author
import Document


def supprimer_balises(texte: str) -> str:
	return re.sub(r"<[^>]*>", " ", texte)


def nettoyer_texte(texte: str) -> str:
	texte = supprimer_balises(texte).lower()
	texte = re.sub(r"[\r\n]+", " ", texte)
	texte = re.sub(r"\d+", " ", texte)
	return re.sub(r"[^\w']+", " ", texte).strip()


class Corpus:
	_instance = None
	_initialized = False

	def __new__(cls, nom: str) -> "Corpus":
		if cls._instance is None:
			cls._instance = super().__new__(cls)
		return cls._instance

	def __init__(self, nom: str) -> None:
		if not Corpus._initialized:
			self.nom: str = nom
			self.authors: dict = dict()
			self.id2doc: dict = dict()
			self.ndoc: int = 0
			self.naut: int = 0
			self._texte_corpus: str | None = None
			self._bornes_documents: list[tuple[int, int]] = []
			Corpus._initialized = True


	def addDocument(self, document: Document.Document) -> None:
		"""
		Ajoute un document au corpus et met à jour les informations sur l'auteur.

		@param document: Le document à ajouter au corpus.
		"""

		# Ajout du document au corpus
		self.id2doc[self.ndoc] = document
		self.ndoc += 1

		# Gestion de l'auteur
		author: str = document.auteur
		if author not in self.authors:
			self.authors[author] = Author.Author(author, 0, dict())
			self.naut += 1
		self.authors[author].add(document)
		self._texte_corpus = None
		self._bornes_documents = []


	def _construire_index_texte(self) -> None:
		textes: list[str] = []
		bornes: list[tuple[int, int]] = []
		position = 0

		for document in self.id2doc.values():
			texte = document.texte
			debut = position
			fin = debut + len(texte)
			textes.append(texte)
			bornes.append((debut, fin))
			position = fin + 1

		self._texte_corpus = "\n".join(textes)
		self._bornes_documents = bornes


	def search(self, mot_clef: str) -> list[str]:
		"""Renvoie une fois chaque document contenant le mot-clef."""
		if not mot_clef:
			raise ValueError("Le mot-clef ne peut pas être vide.")

		if self._texte_corpus is None:
			self._construire_index_texte()

		assert self._texte_corpus is not None
		motif = re.compile(re.escape(mot_clef), re.IGNORECASE)
		documents_trouves: list[str] = []
		indices_trouves: set[int] = set()
		debuts = [debut for debut, _ in self._bornes_documents]

		for correspondance in motif.finditer(self._texte_corpus):
			index = bisect_right(debuts, correspondance.start()) - 1
			if index < 0 or index in indices_trouves:
				continue
			_, fin = self._bornes_documents[index]
			if correspondance.start() < fin:
				indices_trouves.add(index)
				documents_trouves.append(self.id2doc[index].texte)

		return documents_trouves


	def concorde(self, expression: str, taille_contexte: int) -> pd.DataFrame:
		"""Construit un concordancier avec le contexte demandé autour des motifs."""
		if taille_contexte < 0:
			raise ValueError("La taille du contexte doit être positive ou nulle.")
		if self._texte_corpus is None:
			self._construire_index_texte()

		assert self._texte_corpus is not None
		motif = re.compile(expression, re.IGNORECASE)
		resultats: list[dict[str, str]] = []

		for correspondance in motif.finditer(self._texte_corpus):
			debut, fin = correspondance.span()
			resultats.append({
				"contexte gauche": self._texte_corpus[max(0, debut - taille_contexte):debut],
				"motif trouvé": correspondance.group(),
				"contexte droit": self._texte_corpus[fin:fin + taille_contexte],
			})

		return pd.DataFrame(
			resultats,
			columns=["contexte gauche", "motif trouvé", "contexte droit"],
		)


	def stats(self, n: int) -> pd.DataFrame:
		"""Affiche le vocabulaire distinct et les n mots les plus fréquents."""
		if n < 0:
			raise ValueError("n doit être positif ou nul.")

		frequences: Counter[str] = Counter()
		frequence_documents: Counter[str] = Counter()

		for document in self.id2doc.values():
			mots = nettoyer_texte(document.texte).split()
			frequences.update(mots)
			frequence_documents.update(set(mots))

		freq = pd.DataFrame(
			[
				{"mot": mot, "tf": nombre, "df": frequence_documents[mot]}
				for mot, nombre in frequences.items()
			],
			columns=["mot", "tf", "df"],
		)
		if not freq.empty:
			freq = freq.sort_values(
				["tf", "mot"],
				ascending=[False, True],
				ignore_index=True,
			)

		print("Nombre de mots différents dans le corpus :", len(freq))
		print("Mots les plus fréquents :")
		print(freq.head(n).to_string(index=False))
		return freq


	def showByTitle(self, n: int) -> None:
		"""
		Affiche les n premiers documents du corpus triés par titre.

		@param n: Le nombre de documents à afficher.
		"""

		documents: list[Document.Document] = sorted(
			self.id2doc.values(),
			key=lambda document: document.titre.lower()
		)

		for i in range(min(n, len(documents))):
			document: Document.Document = documents[i]
			print(document)


	def showByDate(self, n: int) -> None:
		"""
		Affiche les n premiers documents du corpus triés par date.

		@param n: Le nombre de documents à afficher.
		"""

		documents: list[Document.Document] = sorted(
			self.id2doc.values(),
			key=lambda document: document.date
		)

		for i in range(min(n, len(documents))):
			document: Document.Document = documents[i]
			print(document)


	def showBySource(self, n: int) -> None:
		"""
		Affiche les n premiers documents avec leur source.
		"""

		documents: list[Document.Document] = list(self.id2doc.values())
		for i in range(min(n, len(documents))):
			document: Document.Document = documents[i]
			print("%s - %s" % (document.getType(), document))


	def __repr__(self) -> str:
		"""
		Renvoie une représentation textuelle du corpus, incluant son nom, le nombre de documents et le nombre d'auteurs.
		
		@return: Une chaîne de caractères représentant le corpus.
		"""
		return(
			"Corpus : %s\n" % self.nom +
			"Nombre de documents : %d\n" % self.ndoc +
			"Nombre d'auteurs : %d\n" % self.naut
		)


	def save(self, fileName: str) -> None:
		"""
		Sauvegarde le corpus dans un fichier CSV.

		@param fileName: Le nom du fichier dans lequel sauvegarder le corpus.
		"""

		data: list = list()

		for i in range(self.ndoc):
			document: Document.Document = self.id2doc[i]
			row = {
				"titre": document.titre,
				"auteur": document.auteur,
				"date": document.date,
				"url": document.url,
				"texte": document.texte,
				"type": document.getType(),
			}
			if isinstance(document, Document.HackerNewsDocument):
				row["nb_comments"] = document.getNbComments()
				row["co_auteurs"] = ""
			elif isinstance(document, Document.ArxivDocument):
				row["nb_comments"] = 0
				row["co_auteurs"] = json.dumps(document.getCoAuteurs(), ensure_ascii=False)
			else:
				row["nb_comments"] = 0
				row["co_auteurs"] = ""
			data.append(row)

		dataFrame: pd.DataFrame = pd.DataFrame(data)
		dataFrame.to_csv(fileName, index=False)


	def load(self, fileName: str):
		"""
		Charge le corpus à partir d'un fichier CSV.

		@param fileName: Le nom du fichier à partir duquel charger le corpus.
		"""

		dataFrame: pd.DataFrame = pd.read_csv(fileName)

		self.id2doc.clear()
		self.authors.clear()
		self.ndoc = self.naut = 0

		for i in range(len(dataFrame)):

			row: pd.Series = dataFrame.iloc[i]
			document_type = str(row.get("type", "Document"))
			if document_type.lower().replace(" ", "") == "hackernews":
				nb_comments = row.get("nb_comments", 0)
				if pd.isna(nb_comments):
					nb_comments = 0
				document = Document.HackerNewsDocument(
					row["titre"], row["auteur"], row["date"], row["url"], row["texte"],
					int(nb_comments),
				)
			elif document_type.lower().replace(" ", "") == "arxiv":
				co_auteurs = row.get("co_auteurs", "")
				if pd.isna(co_auteurs):
					co_auteurs = []
				document = Document.DocumentFactory.create(
					"arxiv", row["titre"], row["auteur"], row["date"], row["url"], row["texte"],
					co_auteurs=co_auteurs,
				)
			else:
				document = Document.Document(
					row["titre"], row["auteur"], row["date"], row["url"], row["texte"],
				)

			self.addDocument(document)
