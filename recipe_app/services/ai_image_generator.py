"""
AI Image Generator Service - Generate cooking action images using Google Generative AI
Supports both Gemini API (for prompt enhancement) and Imagen API (for image generation)
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Optional

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


def generate_action_image(
    action: str,
    label: str,
    cache_dir: Path,
    api_key: Optional[str] = None,
    use_cache: bool = True,
    use_ai: bool = True,
) -> Optional[Path]:
    """
    Generate an image for a cooking action using AI.
    
    Args:
        action: Action keyword (e.g., "cut", "stir_fry")
        label: Chinese label for the action (e.g., "切配", "翻炒")
        cache_dir: Directory to cache generated images
        api_key: Google AI API key (Gemini API key)
        use_cache: Whether to use cached images if available
        use_ai: Whether to use AI generation (if False, returns None to use placeholder)
    
    Returns:
        Path to the generated/cached image file, or None if generation failed/unavailable
    """
    if not use_ai:
        return None
    
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_AI_API_KEY")
    
    if not api_key:
        return None
    
    # Create cache directory
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    # Check cache first
    cache_key = hashlib.md5(f"{action}_{label}_{api_key[:8]}".encode()).hexdigest()
    cached_path = cache_dir / f"ai_{action}_{cache_key[:8]}.png"
    
    if use_cache and cached_path.exists():
        return cached_path
    
    # Try to generate using available methods
    # Method 1: Try Imagen API (Vertex AI)
    image_data = _try_imagen_api(action, label, api_key)
    
    # Method 2: Try alternative API if Imagen fails
    if not image_data:
        image_data = _try_alternative_api(action, label, api_key)
    
    if image_data:
        try:
            cached_path.write_bytes(image_data)
            return cached_path
        except Exception as e:
            print(f"Failed to save generated image: {e}")
            return None
    
    return None


def _try_imagen_api(action: str, label: str, api_key: str) -> Optional[bytes]:
    """
    Try to generate image using Google's Imagen API via Vertex AI.
    Requires Google Cloud setup and Vertex AI API enabled.
    """
    try:
        # This requires google-cloud-aiplatform
        from google.cloud import aiplatform
        from google.cloud.aiplatform.gapic.schema import predict
        
        # Note: This is a simplified example - actual implementation requires:
        # 1. GCP project setup
        # 2. Vertex AI API enabled
        # 3. Proper authentication (service account or user credentials)
        # 4. Imagen API access
        
        prompt = f"A simple, clean illustration of cooking action: {label} ({action}). "
        prompt += "Style: minimalist, modern, professional cooking illustration. "
        prompt += "Clean background, warm colors, no text."
        
        # Placeholder - actual Imagen API call would go here
        # Example structure:
        # client = aiplatform.gapic.PredictionServiceClient()
        # response = client.predict(...)
        # return response.bytes
        
        print(f"Imagen API integration requires GCP setup. Skipping for now.")
        return None
        
    except ImportError:
        print("google-cloud-aiplatform not installed. Install with: pip install google-cloud-aiplatform")
        return None
    except Exception as e:
        print(f"Imagen API error: {e}")
        return None


def _try_alternative_api(action: str, label: str, api_key: str) -> Optional[bytes]:
    """
    Try alternative image generation APIs.
    Options: DALL-E, Stable Diffusion API, etc.
    """
    # Option 1: Use a third-party service that wraps Imagen
    # Option 2: Use OpenAI DALL-E (requires different API key)
    # Option 3: Use Stable Diffusion API
    
    # For now, we'll use a simple HTTP-based approach if available
    # This is a placeholder - implement based on your chosen service
    
    prompt = f"A simple, clean illustration of cooking action: {label} ({action}). "
    prompt += "Style: minimalist, modern, professional cooking illustration. "
    prompt += "Clean background, warm colors, no text."
    
    # Example: If using a service like Replicate, Stability AI, etc.
    # response = requests.post(api_url, json={"prompt": prompt, ...})
    # return response.content
    
    return None


def enhance_prompt_with_gemini(action: str, label: str, api_key: str) -> str:
    """
    Use Gemini to enhance the image generation prompt.
    """
    if not GEMINI_AVAILABLE:
        return f"A simple, clean illustration of cooking action: {label} ({action})"
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        
        prompt_request = (
            f"Create a detailed, visual description for an AI image generator "
            f"to illustrate the cooking action: {label} ({action}). "
            f"Focus on: visual composition, style, colors, and key elements. "
            f"Output only the description in English, no explanations."
        )
        
        response = model.generate_content(prompt_request)
        enhanced = response.text.strip()
        
        if enhanced:
            return enhanced
        
    except Exception as e:
        print(f"Failed to enhance prompt with Gemini: {e}")
    
    # Fallback to basic prompt
    return (
        f"A simple, clean illustration of cooking action: {label} ({action}). "
        f"Style: minimalist, modern, professional cooking illustration. "
        f"Clean background, warm colors, no text."
    )
