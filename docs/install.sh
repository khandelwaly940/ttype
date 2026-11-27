#!/bin/sh
set -eu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -fsSL https://raw.githubusercontent.com/khandelwaly940/ttype/main/ttype -o "$work/ttype"
python3 "$work/ttype" --install
