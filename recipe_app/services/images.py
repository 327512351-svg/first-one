from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class ActionSpec:
    action: str
    label: str
    bg: tuple[int, int, int]
    fg: tuple[int, int, int] = (235, 245, 255)


ACTION_SPECS: dict[str, ActionSpec] = {
    "prep": ActionSpec("prep", "备料", (28, 46, 74)),
    "wash": ActionSpec("wash", "清洗", (26, 70, 80)),
    "cut": ActionSpec("cut", "切配", (64, 44, 88)),
    "mix": ActionSpec("mix", "搅拌", (52, 72, 40)),
    "marinate": ActionSpec("marinate", "腌制", (73, 57, 36)),
    "stir_fry": ActionSpec("stir_fry", "翻炒", (88, 46, 36)),
    "fry": ActionSpec("fry", "油炸/煎", (92, 52, 28)),
    "boil": ActionSpec("boil", "煮/焯", (35, 62, 98)),
    "simmer": ActionSpec("simmer", "炖/焖", (62, 54, 34)),
    "braise": ActionSpec("braise", "红烧", (70, 46, 30)),
    "steam": ActionSpec("steam", "蒸", (34, 76, 92)),
    "thicken": ActionSpec("thicken", "勾芡", (30, 68, 60)),
    "caramelize": ActionSpec("caramelize", "炒糖色", (92, 56, 22)),
    "pour": ActionSpec("pour", "淋入", (36, 60, 78)),
    "finish": ActionSpec("finish", "收尾", (34, 58, 54)),
    "plate": ActionSpec("plate", "装盘", (54, 54, 54)),
    "default": ActionSpec("default", "步骤", (28, 46, 74)),
}


def action_to_static_relpath(action: str) -> str:
    """Map action keyword to a static file relative path under recipe_app/static/."""
    if action not in ACTION_SPECS:
        action = "prep"
    return f"images/actions/{action}.png"


def ensure_action_images(static_dir: Path, use_ai: bool = False, api_key: Optional[str] = None) -> None:
    """
    Ensure PNG images exist for every known action.
    
    If use_ai=True and api_key is provided, attempts to generate AI images.
    Otherwise, generates placeholder images.

    We generate them at runtime to avoid committing binary files.
    """
    actions_dir = static_dir / "images" / "actions"
    actions_dir.mkdir(parents=True, exist_ok=True)

    # Try AI generation first if enabled
    if use_ai and api_key:
        try:
            from recipe_app.services.ai_image_generator import generate_action_image
            
            for action, spec in ACTION_SPECS.items():
                ai_image = generate_action_image(
                    action=action,
                    label=spec.label,
                    cache_dir=actions_dir,
                    api_key=api_key,
                    use_cache=True,
                    use_ai=True,
                )
                
                if ai_image:
                    # Copy AI-generated image to the standard location
                    target_path = actions_dir / f"{action}.png"
                    if not target_path.exists():
                        import shutil
                        shutil.copy2(ai_image, target_path)
                        print(f"Generated AI image for {action}")
                    continue
        except Exception as e:
            print(f"AI image generation failed, falling back to placeholders: {e}")

    # Generate placeholder images for missing actions
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
    except Exception:
        return

    size = (640, 360)
    font = ImageFont.load_default()

    for action, spec in ACTION_SPECS.items():
        out_path = actions_dir / f"{action}.png"
        if out_path.exists():
            continue

        img = Image.new("RGB", size, spec.bg)
        draw = ImageDraw.Draw(img)

        # Card
        pad = 26
        draw.rounded_rectangle(
            (pad, pad, size[0] - pad, size[1] - pad),
            radius=28,
            outline=(255, 255, 255),
            width=3,
        )

        # Title text (default bitmap font; keep simple)
        title = spec.label
        subtitle = action
        draw.text((size[0] // 2, size[1] // 2 - 10), title, fill=spec.fg, anchor="mm", font=font)
        draw.text((size[0] // 2, size[1] // 2 + 18), subtitle, fill=spec.fg, anchor="mm", font=font)

        img.save(out_path)

"""
Image Service - Map cooking actions to image files
"""
import os
from typing import Optional

class ImageService:
    def __init__(self, images_dir: str):
        self.images_dir = images_dir
        self.action_map = {
            'cut': 'cut.png',
            'mix': 'mix.png',
            'fry': 'fry.png',
            'stir_fry': 'stir_fry.png',
            'boil': 'boil.png',
            'braise': 'braise.png',
            'steam': 'steam.png',
            'none': 'default.png'
        }
    
    def get_action_image(self, action: str) -> str:
        """
        Get image filename for a cooking action
        
        Args:
            action: Action name (cut, mix, fry, stir_fry, boil, braise, steam, etc.)
        
        Returns:
            Image filename (relative path from static/images/actions/)
        """
        filename = self.action_map.get(action.lower(), 'default.png')
        return f'images/actions/{filename}'
    
    def get_action_image_path(self, action: str) -> str:
        """Get full path to action image file"""
        filename = self.action_map.get(action.lower(), 'default.png')
        return os.path.join(self.images_dir, filename)
    
    def image_exists(self, action: str) -> bool:
        """Check if action image file exists"""
        image_path = self.get_action_image_path(action)
        return os.path.exists(image_path)

