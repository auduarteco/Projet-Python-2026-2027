import datetime
import importlib
import os
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "TP4")))

Corpus = importlib.import_module("Corpus")
Document = importlib.import_module("Document")


class Td6Tests(unittest.TestCase):
	def setUp(self) -> None:
		Corpus.Corpus._instance = None
		Corpus.Corpus._initialized = False
		self.corpus = Corpus.Corpus("Test")

	def ajouter_document(self, texte: str) -> None:
		self.corpus.addDocument(
			Document.Document(
				"Document",
				"Auteur",
				datetime.date(2026, 12, 1),
				"https://example.org",
				texte,
			)
		)

	def test_search_returns_matching_documents_and_refreshes_cache(self) -> None:
		self.ajouter_document("Les loups vivent en meute.")
		self.assertEqual(
			self.corpus.search("LOUPS"),
			["Les loups vivent en meute."],
		)

		self.ajouter_document("La forêt abrite des loups.")
		self.assertEqual(
			self.corpus.search("loups"),
			["Les loups vivent en meute.", "La forêt abrite des loups."],
		)

	def test_concorde_returns_context_columns(self) -> None:
		self.ajouter_document("Les loups vivent en meute.")
		resultat = self.corpus.concorde("loups", 5)

		self.assertEqual(
			list(resultat.columns),
			["contexte gauche", "motif trouvé", "contexte droit"],
		)
		self.assertEqual(resultat.iloc[0].to_dict(), {
			"contexte gauche": "Les ",
			"motif trouvé": "loups",
			"contexte droit": " vive",
		})

	def test_stats_removes_html_and_counts_term_and_document_frequency(self) -> None:
		self.ajouter_document("<a href='https://example.org'>Loups loups</a>")
		self.ajouter_document("<p>Loups et forêt</p>")

		with redirect_stdout(StringIO()):
			freq = self.corpus.stats(10).set_index("mot")

		self.assertEqual(freq.loc["loups", "tf"], 3)
		self.assertEqual(freq.loc["loups", "df"], 2)
		self.assertNotIn("href", freq.index)


if __name__ == "__main__":
	unittest.main()
