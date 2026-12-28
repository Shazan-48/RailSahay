
#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "       RailSahay - Setup Wizard"
echo "========================================"
echo

# Step 1: Check Python
echo "[1/5] Checking Python..."

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python 3 was not found."
    echo "Please install Python 3 and try again."
    exit 1
fi

python3 --version

# Step 2: Check required files
echo
echo "[2/5] Checking project files..."

for file in requirements.txt db_setup.py app.py; do
    if [ ! -f "$file" ]; then
        echo "ERROR: Required file '$file' was not found."
        exit 1
    fi
done

# Step 3: Create virtual environment
echo
echo "[3/5] Setting up virtual environment..."

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "Virtual environment created."
else
    echo "Existing virtual environment found. Reusing it."
fi

PYTHON=".venv/bin/python"

# Step 4: Install dependencies
echo
echo "[4/5] Installing dependencies..."

"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install -r requirements.txt

# Step 5: Database setup
echo
echo "[5/5] Setting up database..."

"$PYTHON" db_setup.py

echo
echo "========================================"
echo "       Setup completed successfully!"
echo "========================================"
echo

# Ask whether to launch RailSahay
read -r -p "Do you want to run RailSahay now? (y/n): " choice

case "$choice" in
    [Yy]|[Yy][Ee][Ss])
        echo
        echo "Starting RailSahay..."
        echo "========================================"
        exec "$PYTHON" app.py
        ;;
    [Nn]|[Nn][Oo])
        echo
        echo "Setup complete!"
        echo "To start RailSahay later, run:"
        echo "bash start.sh"
        ;;
    *)
        echo
        echo "Invalid choice. Setup completed, but RailSahay was not started."
        ;;
esac
