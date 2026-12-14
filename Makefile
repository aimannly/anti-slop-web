.PHONY: test lint contrast demo deploy-check translate-check eval-corpus eval-realworld tui tui-snapshot fetch-missing cleanroom mcp-cleanroom opencode-config check-all clean

test:
	python3 -m unittest discover -s tests -v

lint:
	python3 scripts/slop_lint.py examples/clean-landing.html --min-score 95 --check-contrast
	python3 scripts/slop_lint.py examples/clean-landing-id.html --min-score 95 --check-contrast
	python3 scripts/slop_lint.py examples/clean-devtool.html --min-score 95 --check-contrast
	@python3 -c "import subprocess, sys; [sys.exit(1) if subprocess.run([sys.executable, 'scripts/slop_lint.py', p, '--quiet']).returncode != 1 else None for p in ('examples/slop-landing.html', 'examples/slop-landing-id.html', 'examples/slop-tailwind.html')]"

contrast:
	python3 scripts/token_contrast.py examples/clean-landing.html examples/clean-landing-id.html examples/clean-devtool.html --suggest

demo:
	python3 scripts/slop_lint.py examples/slop-landing.html --no-color || true
	@echo ""
	python3 scripts/slop_lint.py examples/slop-tailwind.html --no-color || true

deploy-check:
	@python3 -c "import shutil, subprocess, sys, tempfile, pathlib; d=pathlib.Path(tempfile.mkdtemp()); (d/'index.html').write_text(pathlib.Path('examples/clean-landing.html').read_text(encoding='utf-8'), encoding='utf-8'); rc=subprocess.run([sys.executable,'scripts/deploy_vercel.py',str(d),'--dry-run','--prod','--json'], stdout=subprocess.DEVNULL).returncode; shutil.rmtree(d); sys.exit(rc)"

translate-check:
	python3 scripts/translate_readme_deepl.py --dry-run

eval-corpus:
	python3 scripts/eval_corpus.py

eval-realworld:
	python3 scripts/eval_corpus.py --corpus tests/corpus_realworld

tui:
	python3 scripts/slop_tui.py

tui-snapshot:
	python3 scripts/slop_tui.py --tab snapshot

fetch-missing:
	python3 scripts/fetch_realworld.py --only-missing --workers 4

cleanroom:
	python3 scripts/cleanroom_study.py $(URL)

mcp-cleanroom:
	python3 scripts/cleanroom_mcp.py

opencode-config:
	python3 scripts/cleanroom_mcp.py --print-opencode-config

check-all: test lint contrast deploy-check translate-check eval-corpus

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -f slop-report.json slop.sarif
