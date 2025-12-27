from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from recipe_app.services.images import action_to_static_relpath


@dataclass(frozen=True)
class RenderPrefs:
    servings: int
    saltiness: str  # low|normal|high
    spicy: str  # none|low|medium|high


def _clamp_servings(servings: int) -> int:
    return max(1, min(12, int(servings)))


def _salt_multiplier(saltiness: str) -> float:
    return {"low": 0.75, "normal": 1.0, "high": 1.25}.get(saltiness, 1.0)


def _spicy_multiplier(spicy: str) -> float:
    return {"none": 0.0, "low": 0.7, "medium": 1.0, "high": 1.4}.get(spicy, 1.0)


def _round_g(x: float) -> int:
    # For cooking UX: keep integers; 0 means remove.
    return int(round(x))


def _adjust_ingredient_amount(name: str, amount_g: float, prefs: RenderPrefs) -> float:
    salt_affects = {"盐", "生抽", "老抽", "豆瓣酱", "豆豉"}
    spicy_affects = {"干辣椒", "辣椒粉", "花椒", "花椒粉"}

    if name in salt_affects:
        return amount_g * _salt_multiplier(prefs.saltiness)
    if name in spicy_affects:
        return amount_g * _spicy_multiplier(prefs.spicy)
    return amount_g


def scale_and_apply_prefs_ingredients(
    *,
    ingredients: list[dict[str, Any]],
    ratio: float,
    prefs: RenderPrefs,
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Returns (ingredients, notes).

    - scales by ratio
    - adjusts salt/spicy related ingredients
    - drops items that become 0g
    """
    notes: list[str] = []
    prefs = RenderPrefs(servings=_clamp_servings(prefs.servings), saltiness=prefs.saltiness, spicy=prefs.spicy)

    if prefs.saltiness in ("low", "high"):
        notes.append(f"已按咸淡偏好调整盐/酱油用量（{prefs.saltiness}）。")
    if prefs.spicy in ("none", "low", "high"):
        notes.append(f"已按辣度偏好调整辣椒/花椒用量（{prefs.spicy}）。")

    out: list[dict[str, Any]] = []
    for ing in ingredients:
        name = str(ing.get("name", "")).strip()
        if not name:
            continue

        base_amount = float(ing.get("amount_g", 0) or 0)
        scaled = base_amount * ratio
        adjusted = _adjust_ingredient_amount(name, scaled, prefs)
        amount_i = _round_g(adjusted)

        if amount_i <= 0:
            continue

        out.append(
            {
                "name": name,
                "amount_g": amount_i,
                "optional": bool(ing.get("optional", False)),
                "note": ing.get("note"),
            }
        )
    return out, notes


def render_steps(steps: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    rendered: list[dict[str, Any]] = []
    for s in steps:
        action = str(s.get("action", "prep"))
        rendered.append(
            {
                "title": s.get("title", ""),
                "text": s.get("text", ""),
                "action": action,
                "image_relpath": action_to_static_relpath(action),
                "time_min": int(s.get("time_min", 0) or 0),
                "heat_level": s.get("heat_level", "none"),
            }
        )
    return rendered

"""
Recipe Renderer Service - Render recipes with scaling and preferences
"""
from typing import Dict, List, Optional
from .nutrition import NutritionCalculator
from .images import ImageService

class RecipeRenderer:
    def __init__(self, nutrition_calc: NutritionCalculator, image_service: ImageService):
        self.nutrition_calc = nutrition_calc
        self.image_service = image_service
    
    def render_recipe(
        self,
        recipe: Dict,
        servings: int = None,
        saltiness: str = 'normal',  # 'light', 'normal', 'heavy'
        spiciness: str = 'normal',  # 'mild', 'normal', 'spicy'
        available_ingredients: List[str] = None
    ) -> Dict:
        """
        Render a recipe with user preferences
        
        Args:
            recipe: Recipe dict from JSON
            servings: Number of servings (defaults to recipe default)
            saltiness: Salt preference
            spiciness: Spice preference
            available_ingredients: List of ingredient names user already has
        
        Returns:
            Rendered recipe dict with scaled ingredients, adjusted steps, nutrition
        """
        if available_ingredients is None:
            available_ingredients = []
        
        default_servings = recipe.get('default_servings', 2)
        target_servings = servings if servings else default_servings
        servings_ratio = target_servings / default_servings if default_servings > 0 else 1
        
        # Scale ingredients
        rendered_ingredients = []
        for ing in recipe.get('ingredients', []):
            scaled_amount = ing.get('amount_g', 0) * servings_ratio
            
            # Adjust salt/spice based on preferences
            ingredient_name = ing.get('name', '')
            if '盐' in ingredient_name:
                if saltiness == 'low' or saltiness == 'light':
                    scaled_amount *= 0.7
                elif saltiness == 'high' or saltiness == 'heavy':
                    scaled_amount *= 1.3
            elif '辣椒' in ingredient_name or '花椒' in ingredient_name or '辣' in ingredient_name:
                if spiciness == 'none' or spiciness == 'mild':
                    scaled_amount *= 0.5
                elif spiciness == 'low':
                    scaled_amount *= 0.7
                elif spiciness == 'medium' or spiciness == 'normal':
                    scaled_amount *= 1.0
                elif spiciness == 'high' or spiciness == 'spicy':
                    scaled_amount *= 1.5
            
            rendered_ing = ing.copy()
            rendered_ing['amount_g'] = round(scaled_amount, 1)
            rendered_ing['has_at_home'] = ingredient_name in available_ingredients
            rendered_ingredients.append(rendered_ing)
        
        # Render steps with images
        rendered_steps = []
        total_time = 0
        for step in recipe.get('steps', []):
            action = step.get('action', 'none')
            image_url = self.image_service.get_action_image(action)
            
            rendered_step = step.copy()
            rendered_step['image'] = image_url
            rendered_steps.append(rendered_step)
            
            total_time += step.get('time_min', 0)
        
        # Calculate nutrition
        nutrition = self.nutrition_calc.calculate_nutrition(
            rendered_ingredients,
            target_servings
        )
        
        # Build rendered recipe
        rendered = {
            'id': recipe.get('_id', ''),
            'name': recipe.get('name', ''),
            'servings': target_servings,
            'ingredients': rendered_ingredients,
            'steps': rendered_steps,
            'nutrition': nutrition,
            'total_time_min': total_time,
            'tags': recipe.get('tags', {}),
            'difficulty': recipe.get('tags', {}).get('difficulty', '未知')
        }
        
        return rendered

