#!/usr/bin/env bash
# Optional SHA-256 verified downloader for external paper/source PDFs (not vendored in git).
# Consult each document's license before redistribution (arXiv:2611.41809 is CC BY-NC-ND 4.0).
set -euo pipefail
dest="${FORMALGEN_DATA:-.work/sources}"
mkdir -p "$dest"

get() {
  local name="$1" digest="$2" url="$3"
  if [[ ! -f "$dest/$name" ]]; then
    echo "Fetching $name ..."
    curl -fsSL --retry 3 "$url" -o "$dest/$name.tmp"
    mv "$dest/$name.tmp" "$dest/$name"
  fi
  echo "$digest  $dest/$name" | sha256sum -c -
}

get 2611.41809.pdf \
  dd2c9b316df7535c65541bea7dc37bd2ed91b80ad0b477b7f60553cfd8ff174f \
  https://arxiv.org/pdf/2611.41809

get moulton_2020_pnas.pdf \
  19faeeffa945edf45357de446a9f07666cc98a0739d3f0dc3a598cdda652f6ac \
  https://ora.ox.ac.uk/objects/uuid:cdb036b7-a4bd-4ea5-8b71-24a6d7e2896f/files/sx346d4595

get her_lin_2010_sensors.pdf \
  bc49e61aa57a0e355e709c00bca497da7e0b2bb9c53cbeb4722b11e66d1fc095 \
  https://mdpi-res.com/d_attachment/sensors/sensors-10-00719/article_deploy/sensors-10-00719.pdf

echo "All open-access source PDFs downloaded and verified in $dest."
echo "Note: Wegst (2011) DOI 10.1016/j.jmbbm.2011.02.013 is paywalled and must be obtained separately."
