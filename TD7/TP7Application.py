import datetime
import os
import sys

_corpus_path = os.path.abspath(
	os.path.join(os.path.dirname(__file__), "..", "TP", "TP_3-4", "TP4")
)
if _corpus_path not in sys.path:
	sys.path.insert(0, _corpus_path)

import Corpus
import Document
from SearchEngine import SearchEngine


def creer_corpus_demo() -> Corpus.Corpus:
	corpus = Corpus.Corpus("Corpus de démonstration du TD7")
	corpus.addDocument(
		Document.Document(
			"Les loups et la forêt",
			"Alice",
			datetime.date(2026, 12, 1),
			"https://example.org/loups",
			"Les loups vivent en meute dans la forêt.",
		)
	)
	corpus.addDocument(
		Document.Document(
			"La vie des renards",
			"Bob",
			datetime.date(2026, 12, 2),
			"https://example.org/renards",
			"Les renards vivent dans la forêt et chassent la nuit.",
		)
	)
	corpus.addDocument(
		Document.Document(
			"Les océans",
			"Carol",
			datetime.date(2026, 12, 3),
			"https://example.org/oceans",
			"Les océans abritent de nombreux animaux marins.",
		)
	)
	return corpus


def main() -> None:
	moteur = SearchEngine(creer_corpus_demo())
	print("Moteur de recherche TD7 (saisir une requête vide pour quitter)")
	while True:
		mots_cles = input("\nMots-clés : ").strip()
		if not mots_cles:
			break
		resultats = moteur.search(mots_cles, 5)
		if resultats.empty:
			print("Aucun document correspondant.")
		else:
			print(resultats.to_string(index=False))


if __name__ == "__main__":
	main()
