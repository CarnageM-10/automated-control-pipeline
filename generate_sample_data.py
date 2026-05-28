"""
generate_sample_data.py — Génère un dataset de test réaliste
À utiliser si tu veux tester le pipeline sans télécharger Kaggle.
Lance : python generate_sample_data.py
"""

import pandas as pd
import numpy as np
import os

os.makedirs("data/raw", exist_ok=True)

np.random.seed(42)
N = 50_000

categories  = ["grocery", "entertainment", "travel", "shopping", "healthcare", "gas_transport"]
merchants   = [f"Merchant_{i}" for i in range(1, 200)]

df = pd.DataFrame({
    "transaction_id" : range(1, N + 1),
    "date"           : pd.date_range("2022-01-01", periods=N, freq="2min"),
    "amount"         : np.random.exponential(scale=80, size=N).round(2),
    "category"       : np.random.choice(categories, N),
    "merchant"       : np.random.choice(merchants, N),
    "customer_id"    : np.random.randint(1000, 9999, N),
    "is_fraud"       : np.random.choice([0, 1], N, p=[0.94, 0.06]),
})

# ── Injection d'anomalies volontaires pour les tests ──────────────────────────

# R01 — montants négatifs (50 lignes)
neg_idx = np.random.choice(N, 50, replace=False)
df.loc[neg_idx, "amount"] = -np.random.uniform(1, 500, 50).round(2)

# R02 — doublons sur transaction_id (30 lignes : 15 paires)
dup_src = np.random.choice(N, 15, replace=False)
dup_dst = np.random.choice(N, 15, replace=False)
df.loc[dup_dst, "transaction_id"] = df.loc[dup_src, "transaction_id"].values

# R03 — valeurs manquantes (40 lignes)
null_idx = np.random.choice(N, 40, replace=False)
df.loc[null_idx[:20], "amount"]   = np.nan
df.loc[null_idx[20:], "customer_id"] = np.nan

# R04 — catégorie avec fraude très élevée (entertainment → 60% fraude)
ent_idx = df[df["category"] == "entertainment"].index[:200]
df.loc[ent_idx, "is_fraud"] = 1

# R05 — dates futures (20 lignes)
fut_idx = np.random.choice(N, 20, replace=False)
df.loc[fut_idx, "date"] = pd.Timestamp("2030-06-01")

# R06 — outliers montant (15 lignes avec montants énormes)
out_idx = np.random.choice(N, 15, replace=False)
df.loc[out_idx, "amount"] = np.random.uniform(50_000, 200_000, 15).round(2)

# ── Export ────────────────────────────────────────────────────────────────────
df.to_csv("data/raw/transactions.csv", index=False)

print(f"✅ Dataset généré : {len(df):,} lignes → data/raw/transactions.csv")
print(f"   Anomalies injectées :")
print(f"   • R01 Montants négatifs     : 50")
print(f"   • R02 Doublons ID           : 30")
print(f"   • R03 Valeurs manquantes    : 40")
print(f"   • R04 Fraude élevée catég.  : 200")
print(f"   • R05 Dates futures         : 20")
print(f"   • R06 Outliers montant      : 15")
print(f"\n👉 Lance maintenant : python run_all.py")
