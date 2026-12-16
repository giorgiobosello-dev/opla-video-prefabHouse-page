#!/usr/bin/env bash
# Pubblica il sito Oplà su GitHub Pages (www.oplacasa.it).
#
#   scripts/pubblica.sh anteprima   -> build "noindex" in /anteprima/ (per far vedere le modifiche a Giorgio)
#   scripts/pubblica.sh sito        -> build definitiva nella radice del sito (solo se Giorgio lo ha chiesto)
#
# Il sito pubblicato vive nei branch `main` e `gh-pages` (GitHub Pages pubblica da gh-pages; main ne è la copia).
# Questo script NON tocca CNAME, la cartella /video/ con gli mp4, /poster/ né la brochure PDF.
set -euo pipefail
MODE="${1:-}"
[[ "$MODE" == "anteprima" || "$MODE" == "sito" ]] || { echo "uso: $0 anteprima|sito"; exit 1; }

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT/sito"
[[ -d node_modules ]] || npm ci
if [[ "$MODE" == "anteprima" ]]; then OPLA_STAGING=1 npx vite build; else npx vite build; fi

WT="$(mktemp -d)"
git -C "$ROOT" fetch -q origin main
git -C "$ROOT" worktree add -q --detach "$WT" origin/main
trap 'git -C "$ROOT" worktree remove --force "$WT" >/dev/null 2>&1 || true' EXIT

[[ -f "$WT/CNAME" ]] || { echo "ERRORE: CNAME mancante su main – mi fermo"; exit 1; }

if [[ "$MODE" == "anteprima" ]]; then
  rm -rf "$WT/anteprima"
  cp -a dist/. "$WT/anteprima/"
  rm -f "$WT/anteprima/robots.txt" "$WT/anteprima/sitemap.xml" "$WT/anteprima/CNAME"
  MSG="Anteprima aggiornata"
else
  # rimuove i bundle JS/CSS vecchi (hash diversi) che non servono più
  for f in "$WT"/assets/*.js "$WT"/assets/*.css; do
    [[ -e "$f" ]] || continue
    [[ -e "dist/assets/$(basename "$f")" ]] || git -C "$WT" rm -q "assets/$(basename "$f")"
  done
  cp -a dist/. "$WT/"
  MSG="Sito aggiornato"
fi

cd "$WT"
grep -qx "www.oplacasa.it" CNAME || { echo "ERRORE: CNAME diverso da www.oplacasa.it – mi fermo"; exit 1; }
git add -A
if git diff --cached --quiet; then echo "Nessuna modifica da pubblicare."; exit 0; fi
git commit -qm "${2:-$MSG}"
git push -q origin HEAD:main
git push -q origin HEAD:gh-pages
echo "Pubblicato ($MODE). GitHub Pages aggiorna in ~1 minuto: https://www.oplacasa.it/$([[ $MODE == anteprima ]] && echo anteprima/)"
