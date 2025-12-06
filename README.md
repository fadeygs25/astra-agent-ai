# Quick Start Guide

## Setup

1. **Install Python 3.9+**
   ```bash
   python3 --version
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Setup Vector Database (RAG)**

# Initialize database (create tables)
make init-db


6. **Run the standalone demo**
   ```bash
   python3 -m app.main_standalone
   ```

7. **Run the FastAPI server**
   ```bash
   python3 -m app.main
   ```

## Code Formatting & Quality

This project uses automated code formatting and linting tools to maintain code quality.

### Tools Used

- **Black**: Code formatter
- **isort**: Import statement sorter
- **flake8**: Linter for style guide enforcement
- **mypy**: Static type checker

### Quick Commands (using Makefile)

```bash
# Format all code
make format

# Check formatting without making changes
make format-check

# Lint code
make lint

# Type checking
make type-check

# Run all checks
make check

# Clean Python cache files
make clean
```

### Manual Commands

```bash
# Format code
black app tests
isort app tests

# Check formatting
black --check app tests
isort --check-only app tests

# Lint
flake8 app tests

# Type check
mypy app
```

### Pre-commit Hooks (Optional)

Install pre-commit hooks to automatically format and check code before each commit:

```bash
pip install pre-commit
pre-commit install
```

