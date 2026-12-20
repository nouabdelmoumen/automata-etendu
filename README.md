# Automata Extensions

Extension pédagogique en Python de [`automata-lib`](https://github.com/caleb531/automata),
développée dans le cadre de la licence Mathématiques-Informatique à
l'Université Grenoble Alpes, 2026–2027.

Le projet rend accessibles, sous forme de méthodes Python, des constructions et
algorithmes classiques étudiés en théorie des langages et des automates.
Il s'inspire des usages pédagogiques d'[AUDE](https://aude.imag.fr/) :
l'objectif est de manipuler, transformer, comparer et visualiser des automates,
et non de reproduire son interface.

**Version :** 0.1.0 — première version pédagogique.  
**Validation de développement :** 1 500 tests réussis sous Python 3.12.7 (macOS).
Le résultat doit être reproduit après installation dans un nouvel environnement.

## Fonctionnalités

| Domaine | Fonctionnalités principales |
|---|---|
| Graphe et accessibilité | BFS, DFS, prédécesseurs, successeurs, émondage, cycles, CFC |
| AFD | Complétion, complément, produit, union, intersection, différence, inclusion, équivalence, isomorphisme |
| Minimisation | Table de distinguabilité, classes d'équivalence, construction du quotient, Brzozowski |
| AFN et ε-AFN | ε-fermetures, déterminisation, suppression des ε-transitions, miroir |
| Langages | Union d'AFN, concaténation, étoile, quotients par un mot, mots minimaux, produit synchronisé |
| Expressions régulières | AST, analyse syntaxique, simplifications, Thompson, élimination d'états, Arden et recherche d'ordres compacts |
| Visualisation et simulation | DOT, SVG, PNG, PDF, TikZ, LaTeX, traces et animation HTML des AFD |
| Algèbre | Morphismes, projection, quotient par fusion d'états, automate résiduel, monoïde syntaxique |

Les versions pédagogiques sont privilégiées pour rendre les algorithmes
compréhensibles. Des méthodes suffixées `_native` permettent de comparer certaines
opérations à celles d'**automata-lib**.

## Installation

Prérequis : Python 3.10 ou plus (testé sur 3.12.7), accès à un terminal.
À la racine du dépôt :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Sous Windows PowerShell, activer avec `.venv\Scripts\Activate.ps1`.

Dépendances : `automata-lib==9.2.0`, `graphviz==0.21`,
`cached-method==0.1.0` (correctif de mémoïsation), et `pytest` pour les tests.
Le fichier [requirements.txt](requirements.txt) permet aussi d'installer les
dépendances Python.

Pour les rendus SVG, PNG, PDF et l'animation, **Graphviz système** doit être
installé en plus du paquet Python. Sur macOS, selon le gestionnaire disponible :

```bash
sudo port install graphviz
# ou : brew install graphviz
dot -V
```

Le projet a été vérifié sur macOS avec Graphviz 12.2.1 installé par MacPorts.
Les méthodes `dot()`, `tikz()` et `latex()` produisent du texte ;
les exports graphiques utilisent le binaire `dot`.
Taper `deactivate` pour quitter l'environnement virtuel.

## Prise en main

### Créer, analyser et visualiser un AFD

L'automate suivant accepte les mots contenant un nombre pair de `a`.

```python
from automata_extensions.fa import ExtendedDFA

d = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q0", "b": "q1"},
    },
    initial_state="q0",
    final_states={"q0"},
)

print(d.accepts("aba"))       # True
print(d.accepts("ab"))        # False
print(d.bfs())                # ['q0', 'q1']
print(d.is_minimal())         # True
print(d.execution_trace("aba"))
d.svg("automate_pair.svg")    # Graphviz système requis
```

### Construire et convertir un AFN

```python
from automata_extensions.fa import ExtendedNFA

n = ExtendedNFA.from_regex("(a|b)*ab", input_symbols={"a", "b"})
d = n.determinize().minimize()

print(d.accepts("baab"))      # True
print(d.accepts("ba"))        # False
print(d.to_regex_arden())
print(d.shortest_words())     # ['ab']
assert n.determinize().is_equivalent(d)
```

### Vérifier une composition

```python
from automata_extensions.fa import ExtendedNFA

a = ExtendedNFA.from_regex("a*", input_symbols={"a"})
b = ExtendedNFA.from_regex("b*", input_symbols={"b"})
systeme = a.synchronized_product(b)
print(systeme.accepts("abba"))  # True
```

### Animer la reconnaissance

```python
from pathlib import Path
from automata_extensions.fa import ExtendedNFA

d = ExtendedNFA.from_regex("ab*").determinize().minimize()
Path("animation.html").write_text(d.animate("abb"), encoding="utf-8")
```

Ouvrir `animation.html` dans un navigateur. L'animation est autonome et ne
nécessite pas de serveur.

## Architecture

```text
automata_extensions/
├── fa/
│   ├── fa.py               # ExtendedFA : comportement commun
│   ├── dfa.py              # ExtendedDFA
│   ├── nfa.py              # ExtendedNFA
│   ├── gnfa.py             # ExtendedGNFA
│   ├── fa_mixins/          # Algorithmes communs
│   ├── dfa_mixins/         # Algorithmes propres aux AFD
│   └── nfa_mixins/         # Algorithmes propres aux AFN
├── regex/                  # AST, parser et simplification
└── utils/                  # Correctif cached_method
tests/                      # Architecture, tests unitaires et intégration
examples/                   # Exemples et applications aux TD
docs/                       # Documentation LaTeX et bilan technique
```

Les classes étendues héritent des classes correspondantes d'origine. Les mixins
séparent les responsabilités et n'ajoutent pas de constructeur aux automates.
Les méthodes de transformation construisent de nouveaux automates au lieu de
modifier les objets reçus. Le correctif `patch_cached_method()`, appliqué à
l'import du package, est l'exception : il ajuste le descripteur de cache en
mémoire, sans changer les fichiers installés d'automata-lib.

## Tests

```bash
python -m pytest -q
python -m pytest tests/test_fa -v
python -m pytest tests/test_dfa -v
python -m pytest tests/test_nfa -v
python -m pytest tests/test_integration -v
```

Les tests couvrent les structures produites, la conservation du langage,
les cas limites, les types retournés et l'immuabilité. Ils incluent des
vérifications d'intégration entre Thompson, déterminisation, minimisation et
conversion inverse vers une expression régulière. Les tests de nombre de mots
minimaux et de constructions exponentielles peuvent prendre plus de temps.

## Exemples de travaux dirigés

```bash
python examples/td_demonstrations.py
python examples/td_demonstrations.py 21 41 50 70 --render
```

Le script applique les méthodes à des questions sélectionnées du livret
INF302 (UGA), notamment le produit, l'inclusion, la déterminisation,
les quotients, les conversions entre automates et expressions, et une
modélisation simplifiée de la machine à café. Certaines questions de preuve
sont illustrées par des cas concrets plutôt que résolues dans toute leur généralité.

## Documentation

- [Documentation LaTeX](docs/documentation.tex) : référence des API, exemples
  autonomes, principes mathématiques, architecture, complexité et limites.
  Copier son contenu dans `main.tex` sur Overleaf puis compiler avec pdfLaTeX.
- [Bilan et évolutions](docs/EVOLUTIONS.md) : suivi des améliorations techniques.
- [Documentation PDF](docs/documentation.pdf) : version compilée,
  directement consultable.
- `python examples/check_documentation.py` : exécute les exemples autonomes
  du fichier LaTeX (sans comparer automatiquement toutes les sorties).
- Une vidéo de présentation accompagne la version remise lorsque l'enregistrement
  est terminé (voir le dossier ou le lien vidéo ajouté au dépôt).

## Périmètre et perspectives

Cette version se concentre sur les automates finis et les expressions régulières.
Les grammaires, arbres de dérivation et calcul des dérivées syntaxiques de
Brzozowski restent à développer. Le quotient d'un langage par un mot et la
minimisation de Brzozowski sont déjà implémentés, mais constituent des opérations
différentes du calcul récursif des dérivées d'AST. Le module facultatif
`quiet_errors` de la référence reste également à réaliser.

Le support GNFA est limité aux méthodes compatibles avec sa représentation.
Les méthodes demandant plusieurs états finaux ou des transitions étiquetées
par des lettres sont principalement prévues pour AFD/AFN. La syntaxe du parser
pédagogique diffère de celle du parser natif (notamment les opérateurs avancés).
Les algorithmes lisibles ne sont pas tous optimaux en temps ou en mémoire.

## Auteur et encadrement pédagogique

- **Auteur :** Najib OUABDELMOUMEN
- **Encadrant :** François KANY
- **Établissement :** Université Grenoble Alpes

Ce projet dépend de [automata-lib](https://github.com/caleb531/automata),
créé par **Caleb Evans** (Copyright 2016–2026), distribué sous licence MIT
([version 9.2.0 sur PyPI](https://pypi.org/project/automata-lib/9.2.0/)).
L'extension est proposée sous la même licence : voir [LICENSE](LICENSE).
