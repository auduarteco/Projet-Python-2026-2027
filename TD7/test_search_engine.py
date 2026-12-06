import datetime
import os
import sys
import unittest

_corpus_path = os.path.abspath(
	os.path.join(os.path.dirname(__file__), "..", "TP", "TP_3-4", "TP4")
)
if _corpus_path not in sys.path:
	sys.path.insert(0, _corpus_path)

import Corpus
import Document
from SearchEngine import SearchEngine


class SearchEngineTests(unittest.TestCase):
	def setUp(self) -> None:
		Corpus.Corpus._instance = None
		Corpus.Corpus._initialized = False
		self.corpus = Corpus.Corpus("Test")
		self.corpus.addDocument(
			Document.Document(
				"Document loups",
				"Alice",
				datetime.date(2026, 12, 1),
				"https://example.org/loups",
				"<p>Loups loups forêt</p>",
			)
		)
		self.corpus.addDocument(
			Document.Document(
				"Document forêt",
				"Bob",
				datetime.date(2026, 12, 2),
				"https://example.org/foret",
				"<p>Forêt renards</p>",
			)
		)
		self.moteur = SearchEngine(self.corpus)

	def test_builds_alphabetical_vocabulary_and_term_matrices(self) -> None:
		self.assertEqual(list(self.moteur.vocab), ["forêt", "loups", "renards"])
		self.assertEqual(
			[(info["id"], info["tf"], info["df"]) for info in self.moteur.vocab.values()],
			[(0, 2, 2), (1, 2, 1), (2, 1, 1)],
		)
		self.assertEqual(self.moteur.mat_TF, [[1, 2, 0], [1, 0, 1]])
		self.assertEqual(len(self.moteur.mat_TFxIDF), 2)

	def test_search_ranks_matching_documents_and_returns_dataframe(self) -> None:
		resultats = self.moteur.search("LOUPS", 5)

		self.assertEqual(list(resultats.columns), SearchEngine.RESULT_COLUMNS)
		self.assertEqual(resultats["titre"].tolist(), ["Document loups"])
		self.assertGreater(resultats.iloc[0]["score"], 0)

	def test_search_accepts_multiple_keywords_and_limits_results(self) -> None:
		resultats = self.moteur.search(["loups", "renards"], 1)

		self.assertEqual(len(resultats), 1)
		self.assertEqual(resultats.iloc[0]["titre"], "Document loups")

	def test_unknown_terms_return_no_results_and_negative_limit_is_rejected(self) -> None:
		self.assertTrue(self.moteur.search("inconnu", 5).empty)
		with self.assertRaises(ValueError):
			self.moteur.search("loups", -1)


if __name__ == "__main__":
	unittest.main()
