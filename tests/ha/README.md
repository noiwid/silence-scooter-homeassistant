# Tests dans un vrai Home Assistant

Ces tests chargent l'intégration dans un Home Assistant de test et rejouent la
télémétrie du serveur : départ, relevés d'odomètre, arrêt, perte de signal,
formulaires et services. `history.sh` est remplacé (il lui faut bash, jq, bc) ;
les tests regardent ce que le moteur lui aurait envoyé.

Aucun test ne touche à une installation réelle ni au scooter.

## Installation (une fois)

Linux / macOS :

    python -m venv .venv-ha
    .venv-ha/bin/pip install -r tests/ha/requirements.txt

Windows (Home Assistant n'y est pas prévu, d'où deux contournements) :

    python -m venv .venv-ha
    .venv-ha\Scripts\python -m pip install uv
    .venv-ha\Scripts\python -m uv pip install --python .venv-ha\Scripts\python.exe --override tests\ha\overrides-windows.txt -r tests\ha\requirements.txt

## Lancement

Linux / macOS :

    .venv-ha/bin/python -m pytest -c tests/ha/pytest.ini tests/ha

Windows (PowerShell) :

    $env:PYTHONPATH = "tests\ha\win_stubs"; .venv-ha\Scripts\python -m pytest -c tests/ha/pytest.ini tests/ha

## Vérifier qu'un test mord

Un test qui passe aussi sur l'ancien code ne prouve rien. Pour le rejouer sur
une autre version :

    git archive <commit> custom_components | tar -x -C /tmp/old
    SILENCE_COMPONENTS=/tmp/old/custom_components python -m pytest -c tests/ha/pytest.ini tests/ha

## Limites

- La version de Home Assistant est celle que le plugin installe pour votre
  Python, pas forcément celle de votre installation.
- L'ordre et le rythme réels des messages du serveur ne se vérifient que sur
  un vrai trajet. Les scénarios reprennent des cas observés (voir les dates
  dans les tests).
