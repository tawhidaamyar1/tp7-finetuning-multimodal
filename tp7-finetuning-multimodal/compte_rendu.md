# Compte rendu : TP7, fine-tuning multimodal et distillation

Tawhida Amyar, 5ᵉ année IA & Data, EMSI Casablanca

## 1. Objectif

Spécialiser Qwen2.5-VL-3B-Instruct pour qu'il transforme l'image d'une facture en un JSON structuré, puis mesurer ce que le fine-tuning apporte par rapport au prompt seul.

## 2. Démarche

| Étape | Choix |
|---|---|
| Données | 240 factures d'entraînement, 30 de validation, 30 de test, sans facture commune |
| Format | image + prompt + completion (JSON compact) ; loss calculée sur la completion seulement |
| Référence | modèle de base guidé par le prompt |
| Adaptation | LoRA : r = 8, α = 16, dropout 0,05, sur `q_proj` et `v_proj` |
| Entraînement | 2 époques, batch effectif 4, learning rate 1e-4, 120 steps |
| Sélection | checkpoint de plus faible validation loss |

### Corrections apportées au notebook du cours

1. **Doublons.** `facture_00184` figure 3 fois dans `train.jsonl` (242 lignes pour 240 images). Les doublons sont supprimés.
2. **Fuite de données.** La facture utilisée comme « nouvelle » dans la démonstration (`FAC-2026-00001`) fait partie du train. J'utilise 6 factures inédites, dont 3 avec une autre mise en page.
3. **Échecs ignorés.** Une réponse sans JSON était écartée du calcul. Elle compte maintenant pour 0.
4. **Dates.** La normalisation convertit JJ/MM/AAAA en AAAA-MM-JJ avant la comparaison, ce qui cache le non-respect de la consigne. La métrique « Dates ISO » le mesure.

### Rôle des principaux hyperparamètres

| Hyperparamètre | Si on l'augmente |
|---|---|
| `r` | plus de capacité, mais plus de mémoire et de risque de surapprentissage |
| `lora_alpha` | correction LoRA plus forte (facteur α/r) |
| `learning_rate` | apprentissage plus rapide, puis instable s'il est trop élevé |
| `num_train_epochs` | meilleure convergence, puis surapprentissage |
| `gradient_accumulation_steps` | gradients moins bruités, mais moins de mises à jour par époque |
| `lora_dropout` | plus de régularisation, apprentissage plus lent |

## 3. Mes résultats

> **À COMPLÉTER après exécution** avec `RAPIDE = False` : coller ici le bloc affiché par la dernière cellule du notebook, puis répondre aux questions.

- Quelles erreurs ont disparu, lesquelles restent ?
- La validation loss remonte-t-elle à la fin ?
- Les scores sont-ils différents entre le style A et le style B ? Qu'est-ce que cela dit de la généralisation ?
- Mes résultats diffèrent-ils de la référence ci-dessous ? Pourquoi (matériel, précision, doublons retirés) ?

## 4. Référence : résultats du notebook du professeur

Ces chiffres ne sont pas les miens. Ils proviennent des sorties enregistrées dans le notebook du cours.

| Métrique | Avant (%) | Après (%) | Gain (points) |
|---|---:|---:|---:|
| JSON récupérable (« JSON strict » du cours) | 100,00 | 100,00 | 0,00 |
| Champs exacts | 98,47 | 99,75 | +1,29 |
| Facture exacte | 63,33 | 93,33 | +30,00 |
| Numéro exact | 100,00 | 100,00 | 0,00 |
| TTC exact | 100,00 | 100,00 | 0,00 |
| Lignes exactes | 73,33 | 93,33 | +20,00 |

La validation loss passe de 0,0041 (époque 1) à 0,0024 (époque 2). Elle ne remonte pas : aucun surapprentissage visible sur ces deux époques.

### Que corrige réellement le fine-tuning ?

J'ai réanalysé les 30 prédictions « avant » du notebook du cours. Sur 17 champs faux, répartis sur 11 factures :

| Type d'erreur | Champs | Exemple |
|---|---:|---|
| Apostrophe droite au lieu de typographique | 7 | `Station d'accueil` / `Station d’accueil` |
| Nom recopié en majuscules | 6 | `NORALI SERVICES SARL` |
| Accent | 3 | `Cédres` / `Cèdres` |
| **Montant mal lu** | **1** | 489,80 au lieu de 469,80 |

Trois conclusions :

- **Le modèle de base sait déjà lire ces factures.** 16 erreurs sur 17 sont typographiques. Le gain de 30 points sur « Facture exacte » vient surtout de l'apprentissage des conventions du dataset, car une seule apostrophe rend toute la facture fausse.
- **Les dates sont un défaut caché.** Le modèle de base ne respecte le format AAAA-MM-JJ que sur 1 facture sur 30, malgré la consigne.
- **La seule erreur de montant est détectable sans vérité terrain** : quantité × prix unitaire ne correspond plus au montant de la ligne.

**Limite.** Toutes les factures partagent la même mise en page, et les articles et sociétés du test sont tous dans le train. Ces scores mesurent une spécialisation, pas une généralisation.

## 5. Fine-tuning, LoRA, QLoRA, quantification, distillation

| Technique | Ce qu'elle fait | Poids de base | But |
|---|---|---|---|
| Full fine-tuning | réentraîne tous les poids | modifiés | spécialiser, au prix d'une forte mémoire |
| LoRA | apprend A et B : W' = W + (α/r)·BA | gelés | réduire les paramètres entraînés |
| QLoRA | LoRA sur un modèle de base en 4 bits (NF4) | gelés et quantifiés | réduire la mémoire du fine-tuning |
| Quantification | réduit la précision des poids, sans apprentissage de tâche | convertis (8 ou 4 bits) | réduire la mémoire à l'inférence |
| Distillation | entraîne un élève à imiter un professeur | ceux de l'élève sont entraînés | obtenir un modèle plus petit |

Ces techniques se combinent : on peut distiller un modèle 72B vers un 3B en entraînant l'élève avec LoRA, puis le quantifier pour le déployer. Dans ce TP, LoRA n'entraîne que 1 843 200 paramètres sur 3,76 milliards, soit 0,049 %.

**Méthodes d'entraînement.** Le pré-entraînement continu expose le modèle à des textes bruts d'un domaine. Le SFT, utilisé ici, apprend à partir de couples entrée/réponse. RLHF (souvent avec PPO) et DPO apprennent à partir de préférences entre réponses.

## 6. Distillation

| Type | L'élève apprend | Accès nécessaire au professeur |
|---|---|---|
| Hard | les réponses générées | sorties texte seulement |
| Soft | la distribution de probabilités (divergence KL avec température) | logits, et un vocabulaire compatible |
| Feature | les représentations internes, via une projection | couches internes |

Pour ce cas d'usage, la hard distillation est la plus simple : Qwen2.5-VL-72B annoterait des factures réelles, et le 3B serait entraîné avec le même code. Le contrôle arithmétique servirait à écarter les annotations incohérentes.

## 7. Difficultés et améliorations

**Difficultés**
- Mémoire GPU : images plafonnées à environ 768 tokens visuels, batch de 1 avec accumulation, activation checkpointing, libération du modèle avant rechargement.
- Évaluation : une comparaison stricte sanctionne autant une apostrophe qu'un montant faux.
- _À compléter avec les difficultés rencontrées pendant l'exécution._

**Améliorations**
- Diversifier les données : plusieurs mises en page, scans, photos, taux de TVA et devises.
- Séparer dans l'évaluation les erreurs typographiques et les erreurs de montant.
- Tester sur des sociétés absentes de l'entraînement.
- Comparer plusieurs valeurs de `r`, puis QLoRA à la place de LoRA.

## 8. Intégration dans une IA agentique

Le modèle est exposé comme un outil, `outil_extraire_facture`, qui renvoie les données et un indicateur `a_relire`. Un agent peut l'appeler, enregistrer les factures cohérentes et envoyer les autres à un humain. Associé à un RAG multimodal, il pourrait rapprocher chaque facture du bon de commande correspondant. La même démarche s'applique au diagnostic d'équipements à partir de photos ou de captures d'écran.
