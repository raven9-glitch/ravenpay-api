#!/usr/bin/env fish
# Release helper for ravenpay-api
# Usage: fish scripts/release.fish 0.2.0 "Add Airtel support"

set -l version $argv[1]
set -l summary $argv[2]
if test -z "$version"
    echo "Usage: fish scripts/release.fish <version> <summary>"
    exit 1
end
if test -z "$summary"
    set summary "Release v$version"
end

echo "▶ Running checks..."
ruff check app tests; or exit 1
mypy app; or exit 1
pytest -q; or exit 1

echo "▶ Bumping versions to $version..."
python -c "import pathlib, re; p = pathlib.Path(\"pyproject.toml\"); p.write_text(re.sub(r'version\s*=\s*\\"[^\\"]+\\"', 'version = \\"4.9.3\\"', p.read_text(), count=1))"
python -c "import pathlib, re; p = pathlib.Path(\"app/config.py\"); p.write_text(re.sub(r'version: str = \\"[^\\"]+\\"', 'version: str = \\"4.9.3\\"', p.read_text(), count=1))"

echo "▶ Committing + tagging..."
git add -A
git commit -m "chore: release v$version"
git push
git tag -a "v$version" -m "$summary"
git push origin "v$version"
gh release create "v$version" --title "v$version — $summary" --notes "$summary"

echo ""
echo "✅ Released v$version"
echo "   CI:    gh run list --limit 3"
echo "   Notes: https://github.com/raven9-glitch/ravenpay-api/releases/tag/v$version"
