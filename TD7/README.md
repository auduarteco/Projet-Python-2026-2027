# TD 7 — Moteur de recherche

`SearchEngine` reçoit un objet `Corpus`, puis construit son vocabulaire
alphabétique, sa matrice de fréquences `mat_TF` et sa matrice `mat_TFxIDF`.
Le vocabulaire conserve pour chaque terme son identifiant, sa fréquence totale
(`tf`), sa fréquence documentaire (`df`) et son poids `idf`.

Le poids utilisé est l'IDF lissé :

`idf(t) = log((1 + nombre_documents) / (1 + nombre_documents_contenant_t)) + 1`

La méthode `search(mots_cles, n)` accepte une chaîne ou une liste de mots et
renvoie les `n` documents correspondants, triés par similarité cosinus dans un
DataFrame pandas. Les termes inconnus et les documents sans terme en commun ne
produisent pas de résultat.

Depuis la racine du dépôt, lancer la démonstration interactive avec :

```powershell
python TD7\TP7Application.py
```

Lancer les tests avec :

```powershell
python -m unittest discover -s TD7 -p "test_*.py" -v
```
