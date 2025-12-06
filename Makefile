.PHONY: format format-check lint lint-check type-check check install-dev setup-hooks clean init-db check-db

# Format code with black and isort
format:
	@echo "Formatting code with black..."
	black app tests
	@echo "Sorting imports with isort..."
	isort app tests
	@echo "✓ Code formatted successfully!"

# Check formatting without making changes
format-check:
	@echo "Checking code formatting..."
	black --check app tests
	isort --check-only app tests
	@echo "✓ Code formatting is correct!"

# Lint code with flake8
lint:
	@echo "Linting code with flake8..."
	flake8 app tests
	@echo "✓ Linting passed!"

# Type checking with mypy
type-check:
	@echo "Running type checks with mypy..."
	mypy app
	@echo "✓ Type checking passed!"

# Run all checks (format, lint, type-check)
check: format-check lint type-check
	@echo "✓ All checks passed!"

# Install development dependencies
install-dev:
	pip install -r requirements.txt
	pre-commit install

# Setup pre-commit hooks (run after cloning repo)
setup-hooks:
	pre-commit install
	pre-commit install --hook-type commit-msg

# Initialize database (create tables)
init-db:
	@echo "Initializing database..."
	python3 -m app.db.init_db
	@echo "✓ Database initialized!"

# Clean Python cache files
clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	@echo "✓ Cleaned Python cache files!"

