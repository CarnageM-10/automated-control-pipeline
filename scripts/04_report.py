"""
04_report.py — Rapport HTML auto-généré
Lit le summary JSON et le CSV d'alertes puis génère un rapport HTML
propre, prêt à capturer pour le portfolio.
"""

import pandas as pd
import json
import os
from datetime import datetime

# ── Chemins ──────────────────────────────────────────────────────────────────
REPORTS_DIR  = "reports"
ALERTS_CSV   = os.path.join(REPORTS_DIR, "alertes.csv")
SUMMARY_JSON = os.path.join(REPORTS_DIR, "summary.json")
REPORT_HTML  = os.path.join(REPORTS_DIR, "rapport_controles.html")

print("=" * 60)
print("ÉTAPE 4 — GÉNÉRATION DU RAPPORT HTML")
print("=" * 60)

# ── Chargement ────────────────────────────────────────────────────────────────
with open(SUMMARY_JSON) as f:
    summary = json.load(f)

alerts_df = pd.read_csv(ALERTS_CSV) if os.path.exists(ALERTS_CSV) else pd.DataFrame()

total_lignes  = summary.get("total_lignes", 0)
total_alertes = summary.get("total_alertes", 0)
taux          = round(total_alertes / total_lignes * 100, 2) if total_lignes else 0
run_at        = summary.get("run_at", datetime.now().isoformat())[:19].replace("T", " ")

# ── Tableau des règles ────────────────────────────────────────────────────────
regles = {
    "R01_montant_invalide"  : ("R01", "Montant invalide (≤ 0)",              "CRITIQUE"),
    "R02_doublons_id"       : ("R02", "Doublon identifiant transaction",      "CRITIQUE"),
    "R04_fraude_anormale"   : ("R04", "Ratio fraude anormal par catégorie",   "ÉLEVÉE"),
    "R05_date_incoherente"  : ("R05", "Date incohérente",                     "ÉLEVÉE"),
    "R06_outlier_montant"   : ("R06", "Montant outlier statistique (> 3σ)",   "MOYENNE"),
}

rows_regles = ""
for key, (rid, label, sev) in regles.items():
    count   = summary.get(key, 0)
    color   = "#e74c3c" if sev == "CRITIQUE" else "#e67e22" if sev == "ÉLEVÉE" else "#f1c40f"
    bg      = "#fdf0ef" if sev == "CRITIQUE" else "#fef5ec" if sev == "ÉLEVÉE" else "#fefde7"
    status  = "⚠️ Anomalie" if count > 0 else "✅ OK"
    rows_regles += f"""
        <tr style="background:{bg if count > 0 else '#f9f9f9'}">
          <td><strong>{rid}</strong></td>
          <td>{label}</td>
          <td><span style="background:{color};color:#fff;padding:2px 10px;border-radius:12px;font-size:12px">{sev}</span></td>
          <td style="font-weight:600;color:{'#e74c3c' if count > 0 else '#27ae60'}">{count:,}</td>
          <td>{status}</td>
        </tr>"""

# ── Tableau des alertes (top 20) ──────────────────────────────────────────────
rows_alertes = ""
if not alerts_df.empty:
    top = alerts_df.head(20)
    for _, row in top.iterrows():
        sev   = row.get("severity", "")
        color = "#e74c3c" if sev == "CRITIQUE" else "#e67e22" if sev == "ELEVEE" else "#f1c40f"
        rows_alertes += f"<tr>"
        rows_alertes += f"<td><span style='background:{color};color:#fff;padding:2px 8px;border-radius:10px;font-size:11px'>{row.get('rule_id','')}</span></td>"
        rows_alertes += f"<td>{row.get('rule_name','')}</td>"
        rows_alertes += f"<td>{sev}</td>"
        rows_alertes += f"<td style='font-size:11px;color:#666'>{str(row.get('detail',''))[:80]}</td>"
        rows_alertes += "</tr>\n"

# ── Génération HTML ───────────────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Rapport Contrôles Qualité — {run_at}</title>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    body {{ font-family: 'Segoe UI', sans-serif; background:#f4f6f9; color:#2c3e50; padding:40px; }}
    h1   {{ font-size:24px; font-weight:700; margin-bottom:4px; }}
    .meta {{ font-size:13px; color:#7f8c8d; margin-bottom:32px; }}
    .kpi-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:20px; margin-bottom:36px; }}
    .kpi {{ background:#fff; border-radius:12px; padding:24px; border-left:5px solid var(--c);
             box-shadow:0 2px 8px rgba(0,0,0,.06); }}
    .kpi .val {{ font-size:36px; font-weight:700; color:var(--c); }}
    .kpi .label {{ font-size:13px; color:#7f8c8d; margin-top:4px; }}
    section {{ background:#fff; border-radius:12px; padding:28px; margin-bottom:28px;
               box-shadow:0 2px 8px rgba(0,0,0,.06); }}
    section h2 {{ font-size:16px; font-weight:600; margin-bottom:18px; padding-bottom:10px;
                  border-bottom:1px solid #eee; }}
    table {{ width:100%; border-collapse:collapse; font-size:14px; }}
    th    {{ background:#f8f9fa; text-align:left; padding:10px 14px; font-size:12px;
             text-transform:uppercase; letter-spacing:.5px; color:#7f8c8d; }}
    td    {{ padding:10px 14px; border-bottom:1px solid #f0f0f0; }}
    tr:last-child td {{ border-bottom:none; }}
    .footer {{ text-align:center; font-size:12px; color:#bdc3c7; margin-top:40px; }}
  </style>
</head>
<body>

  <h1>📊 Rapport de Contrôles Qualité</h1>
  <p class="meta">Généré automatiquement le {run_at} · Automated Control Pipeline</p>

  <!-- KPIs -->
  <div class="kpi-grid">
    <div class="kpi" style="--c:#2ecc71">
      <div class="val">{total_lignes:,}</div>
      <div class="label">Lignes analysées</div>
    </div>
    <div class="kpi" style="--c:#e74c3c">
      <div class="val">{total_alertes:,}</div>
      <div class="label">Anomalies détectées</div>
    </div>
    <div class="kpi" style="--c:{'#e74c3c' if taux > 5 else '#e67e22' if taux > 1 else '#2ecc71'}">
      <div class="val">{taux}%</div>
      <div class="label">Taux d'anomalie global</div>
    </div>
  </div>

  <!-- Tableau des règles -->
  <section>
    <h2>Résultats par règle de contrôle</h2>
    <table>
      <thead>
        <tr>
          <th>ID</th><th>Règle</th><th>Sévérité</th><th>Anomalies</th><th>Statut</th>
        </tr>
      </thead>
      <tbody>{rows_regles}</tbody>
    </table>
  </section>

  <!-- Top alertes -->
  {'<section><h2>Détail des alertes (top 20)</h2><table><thead><tr><th>Règle</th><th>Description</th><th>Sévérité</th><th>Détail</th></tr></thead><tbody>' + rows_alertes + '</tbody></table></section>' if rows_alertes else ''}

  <!-- Interprétation -->
  <section>
    <h2>Recommandations</h2>
    <ul style="padding-left:20px;line-height:2">
      {'<li style="color:#e74c3c">🔴 Des montants invalides ont été détectés — vérifier les règles de saisie en amont.</li>' if summary.get("R01_montant_invalide",0) > 0 else ''}
      {'<li style="color:#e74c3c">🔴 Des doublons existent sur les identifiants — corriger le processus d\'intégration.</li>' if summary.get("R02_doublons_id",0) > 0 else ''}
      {'<li style="color:#e67e22">🟠 Certaines catégories présentent un ratio de fraude anormalement élevé.</li>' if summary.get("R04_fraude_anormale",0) > 0 else ''}
      {'<li style="color:#e67e22">🟠 Des dates incohérentes ont été trouvées — auditer la source de données.</li>' if summary.get("R05_date_incoherente",0) > 0 else ''}
      {'<li style="color:#27ae60">✅ Aucune anomalie critique détectée — dataset conforme.</li>' if total_alertes == 0 else ''}
    </ul>
  </section>

  <div class="footer">Fresnel Mbouma · Automated Control Pipeline · {run_at}</div>

</body>
</html>"""

with open(REPORT_HTML, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n✅ Rapport HTML généré → {REPORT_HTML}")
print("   👉 Ouvre ce fichier dans ton navigateur et fais une capture d'écran pour le portfolio.")
print("\n✅ Projet terminé — n'oublie pas de pousser sur GitHub !\n")
