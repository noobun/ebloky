#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e
export LC_ALL=C.UTF-8
export LANG=C.UTF-8

# --- Configuration ---
DOCS_DIR="docs"
SOURCE_DIR="docs/source"
BUILD_DIR="docs/_build"

echo "🚀 Starting Doc-as-Code build process..."

# 2. Cleanup old builds
echo "🧹 Cleaning up old build files..."
rm -rf "$BUILD_DIR"

# 3. Ensure dependencies are met
echo "🔍 Checking for Sphinx..."
if ! command -v sphinx-build &> /dev/null; then
    echo "❌ Sphinx not found. Installing doc dependencies..."
    pip install .[docs]
fi

# 4. Sync again the translate templates
# sphinx-build -b gettext "$SOURCE_DIR" "$BUILD_DIR/gettext"
# sphinx-intl update -d "$DOCS_DIR/locale" -p "$BUILD_DIR/gettext" -l ro

# 4. The Sphinx Build Command
# -b html: Generate HTML
# -E: Always read all files (fresh build)
# -W: Turn warnings into errors (keeps docs clean)
echo "🛠️  Rendering HTML..."
# sphinx-build -b html "$SOURCE_DIR" "$BUILD_DIR/html"
# sphinx-build -b html -D language=ro "$SOURCE_DIR" "$BUILD_DIR/html/ro"
sphinx-build -b html  "$SOURCE_DIR" "$BUILD_DIR/html/en"

echo "✅ Build complete!"
echo "📂 Output located at: $BUILD_DIR/html/index.html"
echo "🔗 To view, run: xdg-open $BUILD_DIR/html/index.html"
