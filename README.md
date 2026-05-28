# Automated Control Pipeline

**Fresnel Mbouma** · Master Big Data & IA · EPITECH

Pipeline Python automatisé de contrôle qualité sur des données financières transactionnelles.
Détecte les anomalies métier, logue les alertes et génère un rapport HTML complet.

---

## Structure du projet

```
automated-control-pipeline/
├── data/
│   ├── raw/                  ← Dataset brut (CSV)
│   └── clean/                ← Données nettoyées
├── scripts/
│   ├── 01_load.py            ← Ingestion & typage
│   ├── 02_clean.py           ← Nettoyage (doublons, NaN, outliers)
│   ├── 03_controls.py        ← Règles de contrôle qualité ⭐
│   └── 04_report.py          ← Rapport HTML auto-généré
├── reports/
│   ├── alertes.csv           ← Toutes les anomalies loguées
│   ├── summary.json          ← Synthèse JSON par règle
│   └── rapport_controles.html ← Rapport final
├── dashboard/                ← Fichier Power BI (.pbix)
├── generate_sample_data.py   ← Génère un dataset de test
├── run_all.py                ← Lance tout le pipeline
├── requirements.txt
└── README.md
```

---

## Lancement rapide

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Générer un dataset de test (ou placer le tien dans data/raw/transactions.csv)
python generate_sample_data.py

# 3. Lancer tout le pipeline en une commande
python run_all.py

# 4. Ouvrir le rapport
open reports/rapport_controles.html
```

---

## Règles de contrôle implémentées

| ID  | Règle                              | Sévérité |
|-----|------------------------------------|----------|
| R01 | Montant invalide (≤ 0)             | CRITIQUE |
| R02 | Doublon sur identifiant transaction| CRITIQUE |
| R03 | Champ clé manquant (NaN)           | ÉLEVÉE   |
| R04 | Ratio fraude anormal par catégorie | ÉLEVÉE   |
| R05 | Date incohérente (future / < 2000) | ÉLEVÉE   |
| R06 | Outlier statistique (> 3σ)         | MOYENNE  |

---

## Stack technique

`Python` · `Pandas` · `SQLite` · `DBeaver` · `Power BI` · `Git`

---

## Dataset

- **Option A** : Générer un dataset synthétique avec `generate_sample_data.py` (50 000 lignes, anomalies injectées)
- **Option B** : [Bank Transaction Fraud Detection — Kaggle](https://www.kaggle.com/datasets/marusagar/bank-transaction-fraud-detection) (~6M lignes)

---

## Outputs

- `reports/alertes.csv` — Toutes les anomalies avec leur règle et sévérité
- `reports/summary.json` — Synthèse chiffrée par règle
- `reports/rapport_controles.html` — Rapport visuel complet, auto-généré

---

*Projet réalisé dans le cadre du Master Big Data & IA — EPITECH*
