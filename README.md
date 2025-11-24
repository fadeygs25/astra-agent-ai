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

5. **Run the standalone demo**
   ```bash
   python3 -m app.main_standalone
   ```

6. **Run the FastAPI server**
   ```bash
   python3 -m app.main
   ```

