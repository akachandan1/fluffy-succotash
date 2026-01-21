# Makefile for AEO App

.PHONY: install run test lint clean help

help:
	@echo "AEO App - Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make run        - Run the API server"
	@echo "  make test       - Run tests"
	@echo "  make lint       - Run linting"
	@echo "  make clean      - Clean up generated files"
	@echo "  make dev        - Run in development mode"

install:
	pip install -r requirements.txt

run:
	python -m src.main

dev:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v --cov=src --cov-report=term-missing

lint:
	flake8 src/ --max-line-length=100
	black src/ --check

format:
	black src/ tests/ cli.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .coverage htmlcov/ .pytest_cache/
	rm -rf chroma_db/ *.db

setup:
	cp .env.example .env
	@echo "Edit .env file and add your API keys"
