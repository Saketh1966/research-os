.PHONY: test bench dev-backend build-frontend

test:
	pytest -v

bench:
	python benchmarks/run_benchmarks.py

dev-backend:
	uvicorn research_os.main:app --reload --port 8005

build-frontend:
	cd frontend && npm run build
