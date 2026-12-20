# automata_extensions

**Une extension de `automata-lib` pour enrichir la manipulation et l’analyse des automates finis, des automates à pile, des machines de Turing et des expressions régulières.**

## Présentation

`automata_extensions` est un projet Python qui étend les fonctionnalités de la bibliothèque [`automata-lib`](https://github.com/caleb531/automata), développée à l'origine par **Caleb Evans**.

Le projet ajoute des fonctionnalités d'analyse, de conversion, de manipulation et de visualisation des objets automates, tout en s'appuyant sur les classes et les mécanismes de la bibliothèque originale.

L'objectif est de proposer une interface complémentaire pour travailler plus facilement avec les formalismes classiques de la théorie des automates et des langages formels.

## Fonctionnalités

### Automates finis

Le projet propose des extensions pour les principaux types d'automates finis :

- **DFA** : automates finis déterministes.
- **NFA** : automates finis non déterministes.
- **GNFA** : automates finis généralisés.

Les extensions apportent notamment des outils d'analyse, de conversion et de manipulation.

### Grammaires régulières

Les fonctionnalités liées aux grammaires comprennent notamment :

- La conversion d'un automate en grammaire régulière.
- La construction d'un automate à partir d'une grammaire régulière.
- La génération de dérivations.
- La représentation des arbres de dérivation.

### Expressions régulières

Le module consacré aux expressions régulières propose des outils supplémentaires, notamment :

- La dérivation d'un mot.
- La résolution d'équations rationnelles.
- L'utilisation du lemme d'Arden.


### Visualisation

Les fonctionnalités de visualisation permettent notamment :

- La représentation SVG d'un automate.
- L'exportation au format DOT.
- La génération de fichiers SVG, PDF et PNG.
- L'exportation au format TikZ.

La visualisation repose sur Graphviz.

## Organisation du projet

```text
automata_extensions/
├── automata_extensions/
│   ├── fa/
│   │   ├── dfa.py
│   │   ├── nfa.py
│   │   ├── gnfa.py
│   │   └── mixins/
│   │       ├── analyse.py
│   │       ├── conversions.py
│   │       ├── grammaire.py
│   │       └── visualisation.py
│   ├── regex/
│   │   ├── regex.py
│   │   └── mixins/
│   │       └── libs.py
├── tests/
├── automata/
├── README.md
├── requirements.txt
└── LICENSE
```

*Cette arborescence présente les principaux éléments du projet ; elle peut évoluer avec son développement.*

## Installation

### Prérequis

- Python 3.10 ou supérieur recommandé.
- `automata-lib` pour les classes et fonctionnalités de base.
- `graphviz` pour les fonctionnalités de visualisation.
- Le programme système Graphviz doit être installé pour générer les rendus graphiques.

### Installation des dépendances

Depuis la racine du projet :

```bash
python -m pip install -r requirements.txt
```

Si Graphviz n'est pas encore installé sur le système, il faut également installer le programme correspondant à son système d'exploitation.

### Utilisation depuis le projet

Pour utiliser les extensions pendant le développement, place-toi dans le répertoire racine du projet et importe les classes depuis `automata_extensions`.

## Exemples d'utilisation

Les exemples suivants illustrent le principe d'utilisation des extensions. Les noms exacts des méthodes disponibles dépendent de leur implémentation dans les modules correspondants.

### Utiliser un automate déterministe

```python
from automata_extensions.fa.dfa import ExtendedDFA

# Exemple de construction d'un automate déterministe
automate = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "q0"},
    },
    initial_state="q0",
    final_states={"q1"},
)

print(automate)
```

### Visualiser un automate

```python
from automata_extensions.fa.dfa import ExtendedDFA

automate = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "q0"},
    },
    initial_state="q0",
    final_states={"q1"},
)

print(automate.to_dot())
```

### Travailler avec les expressions régulières

```python
from automata_extensions.regex.regex import ExtendedRegex

# La construction et les méthodes disponibles dépendent
# de l'interface définie dans regex.py.
```

## Tests

Les tests sont regroupés dans le répertoire `tests/`.

Pour exécuter la suite de tests avec pytest :

```bash
python -m pytest
```

## Dépendances

Les dépendances Python sont indiquées dans `requirements.txt`.

Graphviz nécessite également l'installation de son exécutable système pour les fonctionnalités de rendu.

## Projet d'origine

Ce projet s'appuie sur [`automata-lib`](https://github.com/caleb531/automata), une bibliothèque Python développée par **Caleb Evans**.

- Dépôt original : https://github.com/caleb531/automata
- Documentation : https://caleb531.github.io/automata/
- Licence du projet original : MIT

Les extensions de ce dépôt sont complémentaires à la bibliothèque originale et ne doivent pas être confondues avec le projet amont.

## Licence

Ce projet est distribué sous licence MIT. Voir le fichier `LICENSE` pour les conditions de réutilisation et de distribution.