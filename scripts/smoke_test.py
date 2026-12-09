#!/usr/bin/env python
"""Test de réception TP6 — vérifie la pile Docker Compose complète.

Usage :
    python scripts/smoke_test.py           # build + test + down
    python scripts/smoke_test.py --keep    # laisse la pile démarrée
    python scripts/smoke_test.py --no-build  # réutilise les images existantes
"""
import argparse
import subprocess
import sys
import time
import urllib.request
import urllib.error
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
API_URL = "http://localhost:8000"
UI_URL  = "http://localhost:8501"

OK   = "[OK    ]"
FAIL = "[FAIL  ]"
resultats = []


def verifier(nom: str, condition: bool, detail: str = "") -> bool:
    statut = OK if condition else FAIL
    msg = f"  {statut} {nom}"
    if detail:
        msg += f" ({detail})"
    print(msg)
    resultats.append(condition)
    return condition


def get(url: str, timeout: int = 5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode()
    except Exception as e:
        return None, str(e)


def post(url: str, data: dict, timeout: int = 5):
    body = json.dumps(data).encode()
    req  = urllib.request.Request(url, data=body,
                                   headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, {}
    except Exception as e:
        return None, str(e)


def compose(*args):
    return subprocess.run(
        ["docker", "compose"] + list(args),
        cwd=str(RACINE), capture_output=True, text=True
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep",     action="store_true")
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args()

    print("\n== Test de réception TP6 — Usine Autonome ==\n")

    # 1. Démarrage
    print("1) Démarrage : docker compose up -d --wait --build")
    up_args = ["up", "-d", "--wait", "--wait-timeout", "120"]
    if not args.no_build:
        up_args.append("--build")
    r = compose(*up_args)
    ok = r.returncode == 0
    verifier("docker compose up --wait (services healthy)", ok,
             "" if ok else r.stderr[-200:])

    if not ok:
        print("\nImpossible de démarrer. Logs :")
        subprocess.run(["docker", "compose", "logs", "--tail", "20"],
                       cwd=str(RACINE))
        return 1

    time.sleep(3)

    # 2. API
    print("\n2) API")
    code, body = get(f"{API_URL}/health")
    verifier("GET /health répond 200", code == 200, f"code {code}")

    try:
        data = json.loads(body) if body else {}
        verifier("le système est actif", data.get("statut") == "OK",
                 str(data)[:80])
    except Exception:
        verifier("le système est actif", False, "JSON invalide")

    code2, resp2 = post(f"{API_URL}/usine/analyser", {})
    verifier("POST /usine/analyser répond", code2 in (200, 405),
             f"code {code2}")

    code3, _ = post(f"{API_URL}/machines/commande",
                    {"machine_id": "M001", "action": "DEMARRER",
                     "raison": "Test smoke"})
    verifier("POST /machines/commande valide accepté", code3 == 200,
             f"code {code3}")

    code4, _ = post(f"{API_URL}/machines/commande",
                    {"machine_id": "INVALIDE", "action": "DEMARRER",
                     "raison": "x"})
    verifier("POST /machines/commande invalide refusé (422)", code4 == 422,
             f"code {code4}")

    # 3. Interface
    print("\n3) Interface")
    code5, _ = get(f"{UI_URL}/_stcore/health")
    verifier("Streamlit répond (/_stcore/health)", code5 == 200,
             f"code {code5}")

    # 4. Hygiène de l'image
    print("\n4) Hygiène de l'image")
    r_id = subprocess.run(
        ["docker", "compose", "exec", "api", "id"],
        cwd=str(RACINE), capture_output=True, text=True
    )
    verifier("l'API ne tourne pas en root",
             "10001" in r_id.stdout, r_id.stdout.strip())

    r_env = subprocess.run(
        ["docker", "compose", "exec", "api", "sh", "-c",
         "find /app -name '.env' 2>/dev/null | head -5"],
        cwd=str(RACINE), capture_output=True, text=True
    )
    verifier("aucun .env dans l'image",
             ".env" not in r_env.stdout, r_env.stdout.strip() or "OK")

    # 5. Arrêt
    if not args.keep:
        print("\n5) Arrêt : docker compose down")
        compose("down")

    # Résultat
    nb_ok    = sum(resultats)
    nb_total = len(resultats)
    print(f"\nRésultat : {nb_ok}/{nb_total} vérifications réussies\n")
    return 0 if nb_ok == nb_total else 1


if __name__ == "__main__":
    sys.exit(main())
