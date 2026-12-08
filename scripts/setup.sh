#!/usr/bin/env bash
# Portable setup for FormalGen-Reproduction (Linux x86-64).
# Clones pinned upstream FormalGen (commit 84c9d2a), installs Lean 4.12.0 + mathlib4,
# CalculiX 2.23, and a Python 3.11 virtual environment under .venv/ and .work/.
set -euo pipefail
cd "$(dirname "$0")/.."

base="$PWD/.work"
upstream="${FORMALGEN_SOURCE:-https://github.com/lamm-mit/FormalGen.git}"
rev="84c9d2a565a9c4be022d13d3ca33522b044030e4"
mkdir -p "$base"

if [[ ! -d "$base/upstream/.git" ]]; then
  git clone "$upstream" "$base/upstream"
fi
git -C "$base/upstream" checkout --detach "$rev"

fetch() {
  local file="$1" url="$2" hash="$3"
  if [[ ! -f "$base/$file" ]]; then
    curl -fsSL --retry 3 "$url" -o "$base/$file.tmp"
    mv "$base/$file.tmp" "$base/$file"
  fi
  echo "$hash  $base/$file" | sha256sum -c -
}

# 1. Lean 4.12.0 (skip if already on PATH at v4.12.0)
if ! command -v lean >/dev/null 2>&1 || ! lean --version | grep -q "4.12.0"; then
  fetch lean.tar.zst \
    https://github.com/leanprover/lean4/releases/download/v4.12.0/lean-4.12.0-linux.tar.zst \
    2659fc3bfb3955c118e727346c4d894799c69cfbbc2238f6d625fd4f5ad2d929
  if [[ ! -x "$base/lean-4.12.0-linux/bin/lean" ]]; then
    tar --zstd -xf "$base/lean.tar.zst" -C "$base"
  fi
fi

# 2. CalculiX 2.23 (skip if CCX or ccx is already installed)
if [[ -z "${CCX:-}" ]] && ! command -v ccx >/dev/null 2>&1; then
  fetch ccx.tar.bz2 \
    https://www.dhondt.de/ccx_2.23.tar.bz2 \
    35d426fed5eb164fbbaaafa20819d13d22e30bc2b9bc9c6c4ed957e9468355dd
  tar -xjf "$base/ccx.tar.bz2" -C "$base"
  echo "Note: if ccx_2.23 reports missing libgfortran.so.4, install CalculiX 2.23 via conda-forge:"
  echo "  conda create -y -p .calculix-env -c conda-forge calculix=2.23"
fi

# 3. Python 3.11 environment
if [[ ! -x .venv/bin/python ]]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv --python 3.11 .venv
  else
    python3.11 -m venv .venv
  fi
fi

if command -v uv >/dev/null 2>&1; then
  uv pip install --python .venv/bin/python -r requirements.txt
  uv pip install --python .venv/bin/python --no-deps -e "$base/upstream"
else
  .venv/bin/pip install -r requirements.txt
  .venv/bin/pip install --no-deps -e "$base/upstream"
fi

# 4. Build upstream Lean 4.12.0 + mathlib4 libraries
# shellcheck disable=SC1091
source scripts/env.sh
cd "$base/upstream/lean"
if [[ ! -e .lake/packages/mathlib/.lake/build/lib/Mathlib.olean ]]; then
  XDG_CACHE_HOME="$base/cache" lake exe cache get
fi
lake build Prelude Dyn Static
echo "Setup completed successfully."
