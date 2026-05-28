"""
03_controls.py — Règles de contrôle automatisées ⭐ (coeur du projet)
Applique 6 règles métier sur le dataset propre, logue chaque anomalie
et exporte un rapport CSV des alertes.
"""

import pandas as pd
import sqlite3
import os
import json
from datetime import datetime

# ── Chemins ──────────────────────────────────────────────────────────────────
DB_PATH      = "data/transactions.db"
REPORTS_DIR  = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

ALERTS_CSV   = os.path.join(REPORTS_DIR, "alertes.csv")
SUMMARY_JSON = os.path.join(REPORTS_DIR, "summary.json")

print("=" * 60)
print("ÉTAPE 3 — CONTRÔLES QUALITÉ AUTOMATISÉS")
print("=" * 60)

# ── Chargement ────────────────────────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df   = pd.read_sql("SELECT * FROM transactions_clean", conn)
conn.close()
print(f"\n📥 Dataset propre chargé : {len(df):,} lignes\n")

# ── Détection automatique des colonnes ───────────────────────────────────────
def find_col(df, keywords):
    """Retourne la première colonne dont le nom contient un des mots-clés."""
    for kw in keywords:
        for col in df.columns:
            if kw.lower() in col.lower():
                return col
    return None

col_amount   = find_col(df, ["amount", "montant", "value", "price", "amt"])
col_id       = find_col(df, ["id", "transaction", "ref", "num"])
col_date     = find_col(df, ["date", "time", "timestamp"])
col_fraud    = find_col(df, ["fraud", "fraude", "label", "is_fraud", "target"])
col_category = find_col(df, ["category", "type", "merchant", "categ"])

print(f"   Colonne montant   : {col_amount}")
print(f"   Colonne ID        : {col_id}")
print(f"   Colonne date      : {col_date}")
print(f"   Colonne fraude    : {col_fraud}")
print(f"   Colonne catégorie : {col_category}")
print()

# ── Stockage des alertes ──────────────────────────────────────────────────────
all_alerts = []
summary    = {}

def log_alert(rule_id, rule_name, severity, rows, detail=""):
    """Enregistre les lignes anormales dans la liste d'alertes."""
    if len(rows) == 0:
        return
    alert_df = rows.copy()
    alert_df["rule_id"]    = rule_id
    alert_df["rule_name"]  = rule_name
    alert_df["severity"]   = severity
    alert_df["detail"]     = detail
    alert_df["detected_at"] = datetime.now().isoformat()
    all_alerts.append(alert_df)
    icon = "🔴" if severity == "CRITIQUE" else "🟠" if severity == "ELEVEE" else "🟡"
    print(f"{icon} [{rule_id}] {rule_name}")
    print(f"      Sévérité : {severity} | Anomalies : {len(rows):,} | {detail}")

# ════════════════════════════════════════════════════════
# RÈGLE 1 — Montant invalide (≤ 0)
# ════════════════════════════════════════════════════════
if col_amount:
    mask    = df[col_amount] <= 0
    anomalies = df[mask]
    log_alert(
        "R01", "Montant invalide (≤ 0)", "CRITIQUE",
        anomalies,
        f"Montant min détecté : {df[col_amount].min():.2f}"
    )
    summary["R01_montant_invalide"] = int(mask.sum())

# ════════════════════════════════════════════════════════
# RÈGLE 2 — Doublon sur l'identifiant de transaction
# ════════════════════════════════════════════════════════
if col_id:
    mask      = df.duplicated(subset=[col_id], keep=False)
    anomalies = df[mask]
    log_alert(
        "R02", "Doublon identifiant transaction", "CRITIQUE",
        anomalies,
        f"{mask.sum():,} lignes impliquées dans des doublons"
    )
    summary["R02_doublons_id"] = int(mask.sum())

# ════════════════════════════════════════════════════════
# RÈGLE 3 — Valeur manquante sur colonne clé
# ════════════════════════════════════════════════════════
key_cols = [c for c in [col_amount, col_id, col_date] if c]
for col in key_cols:
    mask      = df[col].isnull()
    anomalies = df[mask]
    log_alert(
        "R03", f"Champ clé manquant : {col}", "ELEVEE",
        anomalies,
        f"{mask.sum():,} valeurs nulles sur '{col}'"
    )
    summary[f"R03_null_{col}"] = int(mask.sum())

# ════════════════════════════════════════════════════════
# RÈGLE 4 — Ratio de fraude anormal par catégorie
# ════════════════════════════════════════════════════════
if col_fraud and col_category:
    fraud_rate = df.groupby(col_category)[col_fraud].mean()
    global_rate = df[col_fraud].mean()
    seuil       = global_rate * 3          # alerte si taux > 3x la moyenne globale
    categories_flagged = fraud_rate[fraud_rate > seuil].index.tolist()
    mask        = df[col_category].isin(categories_flagged)
    anomalies   = df[mask]
    log_alert(
        "R04", "Ratio fraude anormal par catégorie", "ELEVEE",
        anomalies,
        f"Catégories suspectes : {categories_flagged} | Seuil : {seuil:.2%} | Global : {global_rate:.2%}"
    )
    summary["R04_fraude_anormale"] = int(mask.sum())

# ════════════════════════════════════════════════════════
# RÈGLE 5 — Date incohérente (future ou trop ancienne)
# ════════════════════════════════════════════════════════
if col_date:
    try:
        df[col_date] = pd.to_datetime(df[col_date])
        now       = pd.Timestamp.now()
        min_date  = pd.Timestamp("2000-01-01")
        mask_fut  = df[col_date] > now
        mask_old  = df[col_date] < min_date
        mask      = mask_fut | mask_old
        anomalies = df[mask]
        log_alert(
            "R05", "Date incohérente (future ou antérieure à 2000)", "ELEVEE",
            anomalies,
            f"Dates futures : {mask_fut.sum():,} | Dates trop anciennes : {mask_old.sum():,}"
        )
        summary["R05_date_incoherente"] = int(mask.sum())
    except Exception as e:
        print(f"⚠️  R05 ignorée — impossible de parser la colonne date : {e}")

# ════════════════════════════════════════════════════════
# RÈGLE 6 — Outlier statistique (> 3 écarts-types)
# ════════════════════════════════════════════════════════
if col_amount:
    mean_val = df[col_amount].mean()
    std_val  = df[col_amount].std()
    seuil_h  = mean_val + 3 * std_val
    mask     = df[col_amount] > seuil_h
    anomalies = df[mask]
    log_alert(
        "R06", "Montant outlier statistique (> 3σ)", "MOYENNE",
        anomalies,
        f"Seuil : {seuil_h:.2f} | Max détecté : {df[col_amount].max():.2f}"
    )
    summary["R06_outlier_montant"] = int(mask.sum())

# ── Export des alertes ────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("BILAN DES CONTRÔLES")
print("=" * 60)

if all_alerts:
    alerts_df = pd.concat(all_alerts, ignore_index=True)
    alerts_df.to_csv(ALERTS_CSV, index=False)
    total = len(alerts_df)
    print(f"\n📋 Total anomalies détectées : {total:,}")
    print(f"   Taux d'anomalie global    : {total / len(df) * 100:.2f}%")
    print(f"📄 Rapport alertes exporté   → {ALERTS_CSV}")
else:
    print("\n✅ Aucune anomalie détectée — dataset conforme")

# ── Export summary JSON (pour le rapport HTML) ────────────────────────────────
summary["total_lignes"]   = len(df)
summary["total_alertes"]  = sum(summary.get(k, 0) for k in summary if k.startswith("R0"))
summary["run_at"]         = datetime.now().isoformat()

with open(SUMMARY_JSON, "w") as f:
    json.dump(summary, f, indent=2)
print(f"📊 Synthèse JSON exportée    → {SUMMARY_JSON}")

# ── Sauvegarde des alertes en base ────────────────────────────────────────────
if all_alerts:
    conn = sqlite3.connect(DB_PATH)
    alerts_export = alerts_df.copy()
    # Convertir toutes les colonnes non-scalaires en string
    for col in alerts_export.columns:
        if alerts_export[col].dtype == "object":
            alerts_export[col] = alerts_export[col].apply(
                lambda x: x.isoformat() if hasattr(x, "isoformat") else str(x) if x is not None else ""
            )
        elif str(alerts_export[col].dtype).startswith("datetime"):
            alerts_export[col] = alerts_export[col].astype(str)
    alerts_export.to_sql("alertes", conn, if_exists="replace", index=False)
    conn.close()
    print(f"💾 Table 'alertes' sauvegardée dans SQLite")

print("\n✅ Étape 3 terminée — passez à 04_report.py\n")
