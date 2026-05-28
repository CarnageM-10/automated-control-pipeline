"""
run_all.py — Lance tout le pipeline en une seule commande
Usage : python run_all.py
"""

import subprocess
import sys
import time

scripts = [
    ("scripts/01_load.py",    "Ingestion & aperçu"),
    ("scripts/02_clean.py",   "Nettoyage"),
    ("scripts/03_controls.py","Contrôles qualité"),
    ("scripts/04_report.py",  "Génération rapport"),
]

print("\n" + "█" * 60)
print("   AUTOMATED CONTROL PIPELINE — Fresnel Mbouma")
print("█" * 60 + "\n")

start_total = time.time()

for path, label in scripts:
    print(f"\n{'─'*60}")
    print(f"▶  {label}")
    print(f"{'─'*60}")
    t0  = time.time()
    res = subprocess.run([sys.executable, path], capture_output=False, text=True)
    elapsed = time.time() - t0
    if res.returncode != 0:
        print(f"\n❌ Erreur dans {path} — pipeline arrêté.")
        sys.exit(1)
    print(f"\n⏱  Durée : {elapsed:.1f}s")

total = time.time() - start_total
print(f"\n{'█'*60}")
print(f"   ✅ Pipeline complet en {total:.1f}s")
print(f"   📄 Rapport → reports/rapport_controles.html")
print(f"   📋 Alertes → reports/alertes.csv")
print(f"{'█'*60}\n")
