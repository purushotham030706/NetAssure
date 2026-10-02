# NetAssure - Developer Workflow Makefile
.PHONY: setup dev test backend frontend clean

# Python executable (auto-detects virtualenv on Windows/Unix)
ifeq ($(OS),Windows_NT)
	PYTHON = .\venv\Scripts\python.exe
	UVICORN = .\venv\Scripts\uvicorn.exe
	PYTEST = .\venv\Scripts\pytest.exe
else
	PYTHON = ./venv/bin/python
	UVICORN = ./venv/bin/uvicorn
	PYTEST = ./venv/bin/pytest
endif

setup:
	@echo "Installing backend dependencies..."
	$(PYTHON) -m pip install -r backend/requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

test:
	@echo "Running test suite..."
	$(PYTEST) -v

dev:
	@echo "Starting backend and frontend in development mode..."
	@echo "Run backend: cd backend && $(UVICORN) app.main:app --reload"
	@echo "Run frontend: cd frontend && npm run dev"

backend:
	cd backend && $(UVICORN) app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

clean:
	@echo "Cleaning cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
