"""
01_load.py — Ingestion & aperçu du dataset
Charge le CSV brut, affiche les stats de base et sauvegarde un aperçu.
"""

import pandas as pd
import sqlite3
import os

# ── Chemins ──────────────────────────────────────────────────────────────────
RAW_PATH   = "data/raw/transactions.csv"
DB_PATH    = "data/transactions.db"
CLEAN_DIR  = "data/clean"
os.makedirs(CLEAN_DIR, exist_ok=True)

# ── 1. Chargement ─────────────────────────────────────────────────────────────
print("=" * 60)
print("ÉTAPE 1 — INGESTION DU DATASET")
print("=" * 60)

df = pd.read_csv(RAW_PATH)

print(f"\n✅ Dataset chargé : {len(df):,} lignes · {len(df.columns)} colonnes")
print(f"\n📋 Colonnes détectées :")
for col in df.columns:
    print(f"   • {col} ({df[col].dtype})")

# ── 2. Typage automatique ─────────────────────────────────────────────────────
# Colonnes de date → datetime
date_cols = [c for c in df.columns if "date" in c.lower() or "time" in c.lower()]
for col in date_cols:
    try:
        df[col] = pd.to_datetime(df[col])
        print(f"\n📅 Colonne '{col}' convertie en datetime")
    except Exception:
        pass

# ── 3. Aperçu statistique ─────────────────────────────────────────────────────
print("\n📊 Statistiques descriptives :")
print(df.describe(include="all").to_string())

print(f"\n❓ Valeurs manquantes par colonne :")
missing = df.isnull().sum()
print(missing[missing > 0].to_string() if missing.sum() > 0 else "   Aucune valeur manquante détectée")

# ── 4. Sauvegarde en base SQLite ──────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df.to_sql("transactions_raw", conn, if_exists="replace", index=False)
conn.close()
print(f"\n💾 Table 'transactions_raw' sauvegardée dans {DB_PATH}")

# ── 5. Export aperçu CSV ──────────────────────────────────────────────────────
apercu_path = os.path.join(CLEAN_DIR, "apercu_raw.csv")
df.head(500).to_csv(apercu_path, index=False)
print(f"📄 Aperçu 500 lignes exporté → {apercu_path}")

print("\n✅ Étape 1 terminée — passez à 02_clean.py\n")
