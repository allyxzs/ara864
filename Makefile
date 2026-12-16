.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara864 demo

grafico:
	./bin/ara864 grafico assets/grafico.svg

serve:
	./bin/ara864 serve

assets:
	python3 tools/make_assets.py

check: test
	TMP=$$(mktemp); ./bin/ara864 grafico $$TMP; diff assets/grafico.svg $$TMP; rm -f $$TMP
	./bin/ara864 demo > /dev/null
	./bin/ara864 jingle exemplo/jingle.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
