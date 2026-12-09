"""Tests de conformité TP6 — Dockerfile, .dockerignore, docker-compose.yml."""
import re
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
DOCKERFILE    = RACINE / "Dockerfile"
DOCKERIGNORE  = RACINE / ".dockerignore"
COMPOSE       = RACINE / "docker-compose.yml"
ENV_EXAMPLE   = RACINE / ".env.example"
API_MAIN      = RACINE / "api" / "main.py"
UI_CLIENT     = RACINE / "ui" / "client.py"


# ── Fichiers présents ─────────────────────────────────────────────────────────

def test_dockerfile_present():
    assert DOCKERFILE.exists(), "Dockerfile absent à la racine"

def test_dockerignore_present():
    assert DOCKERIGNORE.exists(), ".dockerignore absent"

def test_compose_present():
    assert COMPOSE.exists(), "docker-compose.yml absent"

def test_env_example_present():
    assert ENV_EXAMPLE.exists(), ".env.example absent"

def test_env_ignore_par_git():
    gitignore = RACINE / ".gitignore"
    assert gitignore.exists()
    contenu = gitignore.read_text(encoding="utf-8")
    assert ".env" in contenu, ".env doit être dans .gitignore"

def test_smoke_test_present():
    assert (RACINE / "scripts" / "smoke_test.py").exists()


# ── .dockerignore ─────────────────────────────────────────────────────────────

def test_dockerignore_exclut_venv():
    c = DOCKERIGNORE.read_text(encoding="utf-8")
    assert ".venv" in c or "venv" in c

def test_dockerignore_exclut_env():
    c = DOCKERIGNORE.read_text(encoding="utf-8")
    assert ".env" in c

def test_dockerignore_exclut_pycache():
    c = DOCKERIGNORE.read_text(encoding="utf-8")
    assert "__pycache__" in c

def test_dockerignore_exclut_modeles():
    c = DOCKERIGNORE.read_text(encoding="utf-8")
    assert "models" in c or "*.joblib" in c


# ── Dockerfile ────────────────────────────────────────────────────────────────

def test_python_311():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert "python:3.11" in c, "Utiliser python:3.11-slim"

def test_pip_sans_cache():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert "PIP_NO_CACHE_DIR" in c

def test_utilisateur_non_root():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert "useradd" in c or "adduser" in c
    assert "USER" in c

def test_healthcheck_present():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert "HEALTHCHECK" in c

def test_commande_forme_exec():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert 'CMD ["uvicorn"' in c

def test_cache_dependances_avant_code():
    """requirements.txt doit être copié et installé avant le code."""
    c = DOCKERFILE.read_text(encoding="utf-8")
    idx_req  = c.find("COPY requirements.txt")
    idx_pip  = c.find("RUN pip install")
    idx_code = max(c.find("COPY api"), c.find("COPY app"))
    assert idx_req < idx_pip < idx_code, \
        "requirements.txt doit être copié et installé avant le code applicatif"

def test_model_path_env():
    c = DOCKERFILE.read_text(encoding="utf-8")
    assert "MODEL_PATH" in c

def test_pas_de_secret_dans_le_dockerfile():
    c = DOCKERFILE.read_text(encoding="utf-8").lower()
    mots_interdits = ["password", "secret", "token", "api_key"]
    for mot in mots_interdits:
        assert mot not in c, f"Secret potentiel '{mot}' trouvé dans le Dockerfile"


# ── docker-compose.yml ────────────────────────────────────────────────────────

def test_compose_services():
    c = COMPOSE.read_text(encoding="utf-8")
    assert "api:" in c
    assert "ui:" in c

def test_modele_en_volume_lecture_seule():
    c = COMPOSE.read_text(encoding="utf-8")
    assert "models" in c
    assert ":ro" in c

def test_api_port_et_configuration():
    c = COMPOSE.read_text(encoding="utf-8")
    assert "8000" in c
    assert "MODEL_PATH" in c

def test_mlflow_est_facultatif():
    c = COMPOSE.read_text(encoding="utf-8")
    assert "mlflow" in c
    assert "profiles" in c
    assert "tracking" in c

def test_construction_en_deux_etapes():
    """ui/Dockerfile doit exister (service ui séparé)."""
    assert (RACINE / "ui" / "Dockerfile").exists()


# ── Code source ───────────────────────────────────────────────────────────────

def test_chemin_du_modele_lu_dans_l_environnement():
    c = API_MAIN.read_text(encoding="utf-8")
    assert "os.getenv" in c or "os.environ" in c, \
        "MODEL_PATH doit être lu depuis l'environnement dans api/main.py"

def test_api_url_configurable():
    c = UI_CLIENT.read_text(encoding="utf-8")
    assert "os.environ" in c or "os.getenv" in c, \
        "API_URL doit être configurable via variable d'environnement dans ui/client.py"
