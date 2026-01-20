VENV_DIR?=backend/.venv

backend-venv:
	python3 -m venv $(VENV_DIR)

backend-install: backend-venv
	$(VENV_DIR)/bin/python -m pip install --upgrade pip
	$(VENV_DIR)/bin/python -m pip install -r backend/requirements.txt

backend-run:
	$(VENV_DIR)/bin/python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

frontend-install:
	cd frontend && npm install

frontend-run:
	cd frontend && npm run dev
