"""
02_clean.py — Nettoyage des données
Supprime les doublons, gère les valeurs manquantes, filtre les outliers
et sauvegarde le dataset propre.
"""

import pandas as pd
import sqlite3
import os

# ── Chemins ──────────────────────────────────────────────────────────────────
DB_PATH   = "data/transactions.db"
CLEAN_DIR = "data/clean"
os.makedirs(CLEAN_DIR, exist_ok=True)

print("=" * 60)
print("ÉTAPE 2 — NETTOYAGE DES DONNÉES")
print("=" * 60)

# ── 1. Chargement depuis SQLite ───────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df   = pd.read_sql("SELECT * FROM transactions_raw", conn)
conn.close()

initial_count = len(df)
print(f"\n📥 Dataset chargé : {initial_count:,} lignes")

# ── 2. Doublons ───────────────────────────────────────────────────────────────
dupes = df.duplicated().sum()
df    = df.drop_duplicates()
print(f"\n🔁 Doublons supprimés    : {dupes:,}")

# ── 3. Valeurs manquantes ─────────────────────────────────────────────────────
# Colonnes numériques → remplissage par la médiane
num_cols  = df.select_dtypes(include="number").columns
for col in num_cols:
    missing_n = df[col].isnull().sum()
    if missing_n > 0:
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)
        print(f"   ⚠️  '{col}' : {missing_n} NaN remplacés par médiane ({median_val:.2f})")

# Colonnes texte → remplissage par "UNKNOWN"
cat_cols = df.select_dtypes(include=["object", "str"]).columns
for col in cat_cols:
    missing_n = df[col].isnull().sum()
    if missing_n > 0:
        df[col] = df[col].fillna("UNKNOWN")
        print(f"   ⚠️  '{col}' : {missing_n} NaN remplacés par 'UNKNOWN'")

# ── 4. Détection et suppression des outliers (méthode IQR) ───────────────────
# On applique uniquement sur les colonnes qui ressemblent à des montants
amount_cols = [c for c in num_cols if any(k in c.lower() for k in ["amount", "montant", "value", "price"])]

rows_removed_outlier = 0
for col in amount_cols:
    Q1   = df[col].quantile(0.25)
    Q3   = df[col].quantile(0.75)
    IQR  = Q3 - Q1
    lower = Q1 - 3 * IQR
    upper = Q3 + 3 * IQR
    mask  = (df[col] >= lower) & (df[col] <= upper)
    removed = (~mask).sum()
    rows_removed_outlier += removed
    df   = df[mask]
    if removed > 0:
        print(f"   📉 '{col}' : {removed:,} outliers supprimés (< {lower:.2f} ou > {upper:.2f})")

print(f"\n📊 Résumé nettoyage :")
print(f"   Lignes initiales  : {initial_count:,}")
print(f"   Doublons          : {dupes:,}")
print(f"   Outliers          : {rows_removed_outlier:,}")
print(f"   Lignes finales    : {len(df):,}")
print(f"   Taux conservation : {len(df)/initial_count*100:.1f}%")

# ── 5. Sauvegarde ─────────────────────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df.to_sql("transactions_clean", conn, if_exists="replace", index=False)
conn.close()

clean_csv = os.path.join(CLEAN_DIR, "transactions_clean.csv")
df.to_csv(clean_csv, index=False)

print(f"\n💾 Table 'transactions_clean' sauvegardée dans SQLite")
print(f"📄 Export CSV → {clean_csv}")
print("\n✅ Étape 2 terminée — passez à 03_controls.py\n")
