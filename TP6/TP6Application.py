import datetime
import importlib
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "TP4")))

Corpus = importlib.import_module("Corpus")
Document = importlib.import_module("Document")


def main() -> None:
	corpus = Corpus.Corpus("Corpus de démonstration du TD6")
	corpus.addDocument(
		Document.Document(
			"Les loups",
			"Alice",
			datetime.date(2026, 12, 1),
			"https://example.org/loups",
			"<p>Les loups vivent en meute.</p>",
		)
	)
	corpus.addDocument(
		Document.Document(
			"La forêt",
			"Bob",
			datetime.date(2026, 12, 1),
			"https://example.org/foret",
			"<p>La forêt abrite les loups et d'autres animaux.</p>",
		)
	)

	print("Résultats de la recherche :")
	for passage in corpus.search("loups"):
		print("-", passage)

	print("\nConcordancier :")
	print(corpus.concorde(r"\bloups?\b", 12).to_string(index=False))

	print("\nStatistiques :")
	corpus.stats(10)


if __name__ == "__main__":
	main()
