#!/usr/bin/env bash
# Pushes this project to a GitHub repo you've already created (empty, no README).
# Usage:  ./push_to_github.sh https://github.com/<username>/<repo>.git
set -euo pipefail

REPO_URL="${1:-}"
if [ -z "$REPO_URL" ]; then
  read -r -p "Paste your GitHub repo URL (https://github.com/<user>/<repo>.git): " REPO_URL
fi

if ! command -v git >/dev/null 2>&1; then
  echo "git is not installed. Get it from https://git-scm.com/downloads" >&2
  exit 1
fi

cd "$(dirname "$0")"

[ -d .git ] || git init
git add .
git commit -m "Country Explorer Streamlit app" || echo "Nothing new to commit."
git branch -M main

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO_URL"
else
  git remote add origin "$REPO_URL"
fi

git push -u origin main

echo
echo "Done. Now go to https://share.streamlit.io -> Create app"
echo "  Repo: $REPO_URL | Branch: main | Main file: app.py"
