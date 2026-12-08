# Source from bash before running reproduction scripts:
#   source scripts/env.sh
project_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
export FORMALGEN_UPSTREAM="${FORMALGEN_UPSTREAM:-$project_dir/.work/upstream}"
if [[ -d "$project_dir/.venv/bin" ]]; then
  export PATH="$project_dir/.venv/bin:$PATH"
fi
if [[ -d "$project_dir/.work/lean-4.12.0-linux/bin" ]]; then
  export PATH="$project_dir/.work/lean-4.12.0-linux/bin:$PATH"
elif [[ -d "$HOME/.elan/bin" ]]; then
  export PATH="$HOME/.elan/bin:$PATH"
fi
if [[ -x "$project_dir/.calculix-env/bin/ccx" ]]; then
  export CCX="${CCX:-$project_dir/.calculix-env/bin/ccx}"
elif [[ -x "$project_dir/.work/CalculiX/ccx_2.23/src/ccx_2.23" ]]; then
  export CCX="${CCX:-$project_dir/.work/CalculiX/ccx_2.23/src/ccx_2.23}"
fi
if [[ -d "$project_dir/.work/fortran/usr/lib/x86_64-linux-gnu" ]]; then
  export LD_LIBRARY_PATH="$project_dir/.work/fortran/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
