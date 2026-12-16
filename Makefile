.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src bin/ara166
	@echo "build ok (Python, só stdlib)"

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara166 demo

grafico:
	./bin/ara166 grafico assets/grafico.svg

serve:
	./bin/ara166 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara166 demo > /dev/null
	./bin/ara166 analisar exemplo/afirmacoes.json > /dev/null
	./bin/ara166 grafico /tmp/grafico-166.svg
	diff assets/grafico.svg /tmp/grafico-166.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
