.PHONY: run install clean help venv

# Virtual environment directory
VENV := .venv
PYTHON := $(VENV)/bin/python
UV := uv

# Main script
SCRIPT := main.py

help:
	@echo "Available targets:"
	@echo "  make venv     - Create virtual environment using uv"
	@echo "  make install - Install Python dependencies using uv"
	@echo "  make run     - Run the intimate activity detection script"
	@echo "  make clean   - Remove virtual environment and Python cache files"

venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "Creating virtual environment with uv..."; \
		$(UV) venv; \
	else \
		echo "Virtual environment already exists"; \
	fi

install: venv
	@echo "Installing dependencies with uv..."
	$(UV) pip install --python $(VENV)/bin/python -r requirements.txt

run: install
	$(PYTHON) $(SCRIPT)

clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	@echo "Cleaned virtual environment and Python cache files"
