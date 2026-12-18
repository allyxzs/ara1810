.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1810 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1810 demo
grafico:
	./bin/ara1810 grafico assets/grafico.svg
serve:
	./bin/ara1810 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1810 grafico /tmp/ara1810-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1810-grafico-check.svg
	./bin/ara1810 demo > /dev/null
	./bin/ara1810 check exemplo/conexoes.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
