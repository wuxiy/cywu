#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "$0")/.." && pwd)"
base_url="${1:-https://wuxiy.github.io/cywu/}"
output_dir="${2:-$root_dir/public}"
owner="${BLOG_OWNER:-wuxiy}"
repo="${BLOG_REPO:-cywu}"
python="${PYTHON:-python3}"

if [[ ! -f "$root_dir/themes/PaperMod/theme.toml" ]]; then
  echo "PaperMod is missing. Run: git submodule update --init --recursive" >&2
  exit 1
fi
site_dir="$(mktemp -d "${TMPDIR:-/tmp}/cywu-blog.XXXXXXXX")"
trap 'rm -rf "$site_dir"' EXIT
mkdir -p "$site_dir/themes" "$output_dir"
output_dir="$(cd "$output_dir" && pwd)"
cp -R "$root_dir/themes/PaperMod" "$site_dir/themes/PaperMod"
isite generate --user "$owner" --repo "$repo" --label published \
  --engine hugo --output "$site_dir" --base-url "$base_url"
cp "$root_dir/hugo.toml" "$site_dir/hugo.toml"
cp -R "$root_dir/content/." "$site_dir/content/"
cp -R "$root_dir/layouts/." "$site_dir/layouts/"
cp -R "$root_dir/assets/." "$site_dir/assets/"
cp -R "$root_dir/static/." "$site_dir/static/"
"$python" "$root_dir/scripts/prepare_generated.py" --site "$site_dir" --owner "$owner" --repo "$repo"
hugo --source "$site_dir" --destination "$output_dir" --baseURL "$base_url" --minify --cleanDestinationDir
