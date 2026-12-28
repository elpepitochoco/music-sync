# Recette future du socle

Ce guide s’applique après réalisation des [tâches](tasks.md). Utiliser Python 3.11
avec SQLite, depuis une copie neuve du dépôt. Le nom `python` désigne cet
interpréteur. Choisir un volume local privé acceptant les liens physiques, hors
partage et bibliothèque. Aucun secret à configurer.

## Préparer une destination vierge

Sous Debian, dans un nouveau terminal, arrêter si la création échoue.

```sh
export MUSIC_SYNC_STATE_DIR="$(mktemp -d)"
unset MUSIC_SYNC_INTERVAL_SECONDS
```

Sous Windows, dans une nouvelle session PowerShell, utiliser les commandes suivantes.

```powershell
$env:MUSIC_SYNC_STATE_DIR = (New-Item -ItemType Directory -ErrorAction Stop -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))).FullName
Remove-Item Env:MUSIC_SYNC_INTERVAL_SECONDS -ErrorAction SilentlyContinue
```

## Observer les trois parcours

Commencer par la première commande seule et suivre le point 1 avant les deux
initialisations du point 2. Terminer avec les deux contrôles du point 3.

```text
python -B -m music_sync check
python -B -m music_sync init
python -B -m music_sync init
python -B tests/run.py
python -B tests/run.py
```

1. Attendre `checked` avec 1800 et un dossier vide. Refaire `check` avec
   `MUSIC_SYNC_INTERVAL_SECONDS` fixé à `900` puis `0`, attendre respectivement
   `checked` avec 900 et `interval` avec code 2. Rétablir le défaut avant `init`.
2. Attendre `created` puis `ready` et le même contenu et horodatage pour
   `state.sqlite3`. Consulter le [contrat](contracts/cli.md) pour les codes.
   Les essais isolés de `test_recovery` couvrent les interruptions et collisions.
   Si une interruption laisse un alias temporaire, ne jamais ouvrir cet alias.
   Avant les écritures de 002, faire identifier les noms liés au même fichier par
   l’exploitant et retirer uniquement l’alias temporaire confirmé, après sauvegarde.
3. Comparer les noms des cas et verdicts des deux passages aux deux tâches de CI
   de la même révision. Aucun cas ignoré. Dans une copie d’essai, inverser une
   attente en incluant un chemin et un jeton fictifs dans le message d’échec de `tests/test_config.py` et relancer la suite.
   Attendre un statut non nul et le nom du cas, sans valeur privée. Rétablir
   l’attente avant livraison. Dans cette copie isolée, contrôler aussi le refus
   d’une suite vide, d’un cas ignoré et d’une erreur de découverte, sans trace brute.

Conserver les rapports locaux hors partage. Aucun essai sur bibliothèque réelle.
