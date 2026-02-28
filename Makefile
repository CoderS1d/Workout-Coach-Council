.PHONY: venv install run seed test clean

venv:
	python -m venv .venv

install:
	pip install -r requirements.txt

run:
	streamlit run app/ui.py

seed:
	python app/demo_seed.py

test:
	pytest tests/test_store.py -v

clean:
	rm -rf __pycache__ */__pycache__ */*/__pycache__
	rm -rf .pytest_cache
	rm -rf *.egg-info
