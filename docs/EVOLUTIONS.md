# Bilan technique et feuille de route

Version de référence : 0.1.0, archive du 20 décembre 2026.
Ce document conserve les pistes relevées au cours du développement, sous forme
d'un regroupement thématique des identifiants AM-001 à AM-196. Il s'agit d'une
reconstitution synthétique de leur contenu, et non d'une transcription
mot à mot du journal de conversation. Les idées ne sont pas toutes des bugs :
certaines sont des optimisations, des compléments de validation ou des extensions.

**Principe :** garder la version remise stable ; créer une branche dédiée pour
les évolutions, comparer les résultats à la suite de 1 500 tests, puis ajouter
des tests spécifiques avant chaque fusion.

## Priorités

- **P0, avant la remise :** valider les dépendances, relancer la suite et les exemples du TD, compiler la documentation, déposer la vidéo et vérifier le dépôt public.
- **P1, robustesse et conformité :** préconditions, types, GNFA, contrats d'API, caractères réservés, vérification des algorithmes par cas limites.
- **P2, performance :** indexation des transitions, caches, versions itératives, réduction des calculs redondants, comparaison systématique aux algorithmes natifs.
- **P3, pédagogie et extension :** traces détaillées, témoins, rendu graphique, dérivées syntaxiques, grammaires, outils algébriques supplémentaires.

## Pistes par domaine

| Identifiants | Domaine | Pistes à reprendre |
|---|---|---|
| AM-001 à AM-006 | Graphes et parcours | 001 indexer successeurs/prédécesseurs ; 002 préciser complexités ; 003 gérer le coût du tri ; 004 DFS itératif pour grands graphes ; 005 validation des états ; 006 étendre tests NFA/GNFA. |
| AM-007 à AM-015 | Accessibilité et émondage | 007 parcours inverse factorisé ; 008 éviter recalculs ; 009 gérer final_state des GNFA ; 010 cas epsilon ; 011 sous-automates GNFA ; 012 convention du langage vide ; 013 annoter retours ; 014 tester trim epsilon ; 015 préserver complétude quand possible. |
| AM-016 à AM-025 | Cycles et CFC | 016 DFS cycle itératif ; 017 finitude par CFC ; 018 éviter parcours répétés ; 019 délimiter sémantique GNFA ; 020 constantes de couleurs ; 021 Kosaraju linéaire par index ; 022 version itérative ; 023 factoriser DFS ; 024 optimiser connexité forte ; 025 grands graphes et GNFA. |
| AM-026 à AM-032 | Complétion / complément | 026 comparer to_complete ; 027 éviter complétion redondante ; 028 tester alphabet vide et types d'états ; 029 comparer complément natif ; 030 universalité directe ; 031 complément NFA par déterminisation ; 032 vérifier options de minimisation et type. |
| AM-033 à AM-041 | Produit, union, différence | 033 mesurer face au natif ; 034 complétion implicite ; 035 alphabets différents (produit synchronisé déjà réalisé, produit simple volontairement restreint) ; 036 tester minification ; 037 compatibilité retain_names/minify ; 038 factoriser minimisation optionnelle ; 039 fixtures communes ; 040 opérateurs ; 041 comparaisons natives. |
| AM-042 à AM-046 | Inclusion et équivalence | 042 arrêt anticipé sur produit ; 043 un produit XOR ; 044 mot témoin ; 045 inclusion pour AFN ; 046 comparer issubset et égalité native. |
| AM-047 à AM-051 | Isomorphisme | 047 élaguer retour arrière ; 048 renvoyer bijection ; 049 isomorphisme NFA ; 050 limites récursion ; 051 mesurer performance. |
| AM-052 à AM-056 | Préfixes | 052 parcours restreint aux finaux ; 053 témoin de violation ; 054 variante AFN ; 055 plus petit sur-langage préfixe-clos ; 056 tester maximalité. |
| AM-057 à AM-066 | Table et classes | 057 file de propagation ; 058 mots distinguants ; 059 gérer directement DFA partiels ; 060 affichage de table (réalisé) ; 061 benchmark Hopcroft ; 062 éviter recalcul table ; 063 union-find ; 064 accès direct classe d'état ; 065 comparer partitions ; 066 optimiser is_minimal. |
| AM-067 à AM-071 | Minimisation | 067 conservation des noms (réalisé : keep_original_names) ; 068 réduire noms imbriqués ; 069 benchmark Hopcroft ; 070 tests aléatoires ; 071 comparaison au minify natif (accessible par héritage). |
| AM-072 à AM-078 | Déterminisme et epsilon | 072 diagnostic du non-déterminisme ; 073 is_epsilon_free ; 074 NFA aléatoires ; 075 cache fermetures ; 076 comparaison native ; 077 grands NFA ; 078 visualiser epsilon-fermetures. |
| AM-079 à AM-084 | Déterminisation | 079 précalcul fermetures ; 080 DFA partiel optionnel ; 081 renommage des ensembles ; 082 comparer from_nfa ; 083 visualiser étapes ; 084 cas exponentiels. |
| AM-085 à AM-090 | Miroir | 085 éviter auxiliaire si final unique ; 086 factoriser nom frais ; 087 benchmark natif ; 088 lois algébriques ; 089 miroir GNFA ; 090 dépendances circulaires. |
| AM-091 à AM-097 | Brzozowski | 091 mesurer les trois minimisations ; 092 mémoire ; 093 noms imbriqués ; 094 visualiser les étapes ; 095 multi-initial interne ; 096 tests différentiels aléatoires ; 097 éviter la création de sous-ensembles auxiliaires. |
| AM-098 à AM-102 | Élimination epsilon | 098 comparer variante fermeture avant lecture ; 099 compter transitions ; 100 utiliser CFC epsilon ; 101 benchmark natif ; 102 limiter densification. |
| AM-103 à AM-110 | Reconnaissance et traces | 103 préciser coûts natifs ; 104 longs mots ; 105 reconnaissance GNFA directe ; 106 trace générateur ; 107 détailler epsilon ; 108 chemin acceptant ; 109 expliquer blocage ; 110 préciser coûts générateur natif. |
| AM-111 à AM-115 | Synchronisation | 111 calculer alphabets privés/communs une fois ; 112 éviter dictionnaires intermédiaires ; 113 typer les opérandes ; 114 cas epsilon et alphabet vide ; 115 composition multi-automates. |
| AM-116 à AM-120 | Mots minimaux | 116 cache de fermetures ; 117 optimiser DAG ; 118 comparer solutions natives ; 119 mots très longs ; 120 documenter coût sensible au nombre de résultats. |
| AM-121 à AM-125 | Opérations AFN | 121 typer composants intermédiaires ; 122 factoriser conversions natives ; 123 réduire epsilon ; 124 benchmark ; 125 tests imbriqués et alphabets vides. |
| AM-126 à AM-130 | Quotients | 126 partager index inverse ; 127 cache fermeture inverse ; 128 éviter initial frais si configuration singleton ; 129 performance ; 130 cas vide. |
| AM-131 à AM-136 | AST | 131 optimiser rendu ; 132 limite récursion ; 133 caractères réservés ; 134 valider types d'enfants ; 135 simplifications approfondies ; 136 compatibilité de syntaxe native. |
| AM-137 à AM-142 | Élimination d'états | 137 indexer coefficients entrants/sortants ; 138 reproductibilité des unions ; 139 émonder en amont ; 140 grands automates ; 141 comparer taille AST et natif ; 142 exposer trace. |
| AM-143 à AM-147 | Arden | 143 factoriser coefficients communs ; 144 matrice creuse ; 145 ordres configurables (interne déjà réalisé) ; 146 afficher les équations et substitutions ; 147 comparer performances. |
| AM-148 à AM-155 | Regex optimum | 148 optimiser coût heuristique ; 149 mémoïser simplification ; 150 aplatir AST ; 151 pondérer taille des étiquettes ; 152 éviter recalcul des ordres ; 153 seuil paramétrable ; 154 vérifier permutation d'élimination ; 155 départager clés de tri identiques. |
| AM-156 à AM-161 | Parser | 156 opérateurs avancés ; 157 échappements ; 158 récursion ; 159 messages d'erreurs ; 160 expressions longues ; 161 validations des types. |
| AM-162 à AM-166 | Thompson | 162 version itérative ; 163 réduire états de concaténation ; 164 benchmark natif ; 165 harmoniser syntaxe ; 166 validation alphabet. |
| AM-167 à AM-178 | Visualisation | 167 placement TikZ ; 168 styles ; 169 ordre stable ; 170 Unicode LaTeX ; 171 étiquettes GNFA ; 172 typer rendu ; 173 grands graphes ; 174 rendu Graphviz réel (effectué sur Mac) ; 175 compilation LaTeX ; 176 vérifier graphe au-delà des signatures ; 177 diagnostic PATH dot ; 178 grands rendus. |
| AM-179 à AM-183 | Animation | 179 séparer template HTML ; 180 vitesse ; 181 AFN ; 182 optimisation DOM ; 183 tests navigateur. |
| AM-184 à AM-187 | Morphismes | 184 recherche automatique de morphismes ; 185 projection vers plusieurs lettres ; 186 fusion déterministe ; 187 congruences efficientes. |
| AM-188 à AM-190 | Résiduels | 188 optimiser minimisation ; 189 mots représentants minimaux ; 190 objets résiduels explicites. |
| AM-191 à AM-196 | Monoïde syntaxique | 191 table de multiplication ; 192 mots témoins ; 193 graphe de Cayley ; 194 idempotents ; 195 apériodicité ; 196 limites de ressources. |

## Évolutions non enregistrées dans la série AM

- Dérivées syntaxiques et automate de dérivées.
- Module `quiet_errors` : présentation simplifiée des exceptions.
- Conversion automate ↔ grammaire régulière, grammaires algébriques, arbres de dérivation et transformations : dernière partie reportée.
- Revoir le patch de cached_method si la dépendance évolue ; comparer une alternative sans monkey patch global.
- Comparer chaque exigence de la version 20261123 avec un test ciblé et ajouter les exemples de référence encore absents.
- Automatiser les tests en intégration continue et vérifier l'installation depuis un environnement propre.

## Critères d'acceptation d'une amélioration

1. Spécification française et préconditions explicites.
2. Tests nouveaux et suite de régression réussis.
3. Égalité des langages préservée lorsque c'est une transformation.
4. Si optimisation : mesure avant/après, même jeu de données et mêmes versions.
5. Documentation et exemple de démonstration mis à jour.
