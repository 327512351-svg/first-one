"""
Offline Recipe Application - Flask Entry Point
Completely offline, no API keys required.
"""
import os
from pathlib import Path

from flask import Flask

from recipe_app.services.images import ensure_action_images

app = Flask(__name__)
app.config['SECRET_KEY'] = 'recipe-app-secret-key-offline'
app.config['RECIPE_DATA_DIR'] = os.path.join(os.path.dirname(__file__), 'data', 'recipes')
app.config['NUTRITION_DATA_FILE'] = os.path.join(os.path.dirname(__file__), 'data', 'nutrition.csv')
app.config['STATIC_IMAGES_DIR'] = os.path.join(os.path.dirname(__file__), 'static', 'images', 'actions')

# AI Image Generation Settings (optional)
app.config['USE_AI_IMAGES'] = os.environ.get('USE_AI_IMAGES', 'false').lower() == 'true'
app.config['GEMINI_API_KEY'] = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_AI_API_KEY')

from recipe_app.routes import main

app.register_blueprint(main.main_bp)

# Generate step illustrations (AI-generated if enabled, otherwise placeholders)
ensure_action_images(
    static_dir=(Path(__file__).resolve().parent / "static"),
    use_ai=app.config['USE_AI_IMAGES'],
    api_key=app.config['GEMINI_API_KEY'],
)

if __name__ == '__main__':
    import warnings
    warnings.filterwarnings("ignore", message=".*development server.*")
    debug = os.environ.get("RECIPE_APP_DEBUG", "0") == "1"
    app.run(debug=debug, port=int(os.environ.get("RECIPE_APP_PORT", "5001")))
