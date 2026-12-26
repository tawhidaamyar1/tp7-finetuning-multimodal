# TP7 : Fine-tuning multimodal et distillation

Extraction de données JSON à partir d'images de factures, avec **Qwen2.5-VL-3B-Instruct** spécialisé par **LoRA**.

Tawhida Amyar, 5ᵉ année IA & Data, EMSI Casablanca. D'après l'activité pratique N°7 du Pr. Mohamed YOUSSFI.

## Aperçu

Le modèle reçoit l'image d'une facture et doit produire le JSON correspondant :

![Image d'une facture et JSON attendu](captures/facture_vers_json.png)

## Démarche

```mermaid
flowchart LR
    A[300 factures] --> B[Évaluation du<br/>modèle de base]
    B --> C[Fine-tuning LoRA<br/>120 steps]
    C --> D[Évaluation après<br/>fine-tuning]
    D --> E[Test sur 6<br/>factures inédites]
```

## Dataset

240 factures d'entraînement, 30 de validation et 30 de test, sans facture commune.

![Répartition du nombre d'articles par facture](captures/dataset.png)

Pour tester la généralisation, 6 factures inédites ont été générées, dont 3 avec une autre mise en page :

![Exemples de nouvelles factures, styles A et B](captures/nouvelles_factures.png)

## Résultats

_À venir après l'entraînement complet._

<!-- Après exécution avec RAPIDE = False : enregistrer les graphiques du notebook dans captures/,
     supprimer la ligne « À venir » et sortir ces deux lignes du commentaire :
![Courbes d'apprentissage](captures/historique.png)
![Comparaison avant et après](captures/comparaison.png)
-->

## Contenu du dépôt

| Fichier | Contenu |
|---|---|
| `TP7_fine_tuning_multimodal.ipynb` | Notebook complet : données, évaluation, LoRA, courbes, comparaison, nouvelles factures, distillation |
| `compte_rendu.md` | Compte rendu |
| `factures/` | Dataset du cours : 300 factures fictives (240 train, 30 validation, 30 test) |
| `nouvelles_factures/` | 6 factures inédites et leur vérité terrain |
| `generer_nouvelles_factures.py` | Script qui les a produites |
| `captures/` | Images de ce README |

## Exécuter dans VS Code avec un GPU Colab

1. Installer l'extension **Colab** (éditeur : Google) dans VS Code.
2. Ouvrir le notebook, puis **Select Kernel → Colab → New Colab Server → GPU → T4**, et se connecter à son compte Google.
3. Dans la première cellule de code, vérifier que `REPO_URL` pointe vers ce dépôt (il doit être public pour être cloné).
4. Mettre `RAPIDE = True`, faire **Run All** : c'est un essai sur quelques factures.
5. Remettre `RAPIDE = False`, **redémarrer le noyau**, puis **Run All** pour les vrais résultats.

Les résultats sont enregistrés dans le notebook lui-même. Les fichiers du serveur Colab disparaissent à la fin de la session.

## Exécuter sur son propre GPU

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
```

Sous Windows, `pip` installe par défaut une version de PyTorch sans CUDA : suivre https://pytorch.org/get-started/locally/ avant la dernière commande. Choisir ensuite `.venv` comme noyau.
