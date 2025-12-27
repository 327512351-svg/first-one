from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class NutritionPer100g:
    kcal: float
    protein_g: float
    fat_g: float
    carbs_g: float


@dataclass(frozen=True)
class NutritionTotals:
    total: NutritionPer100g
    per_serving: NutritionPer100g
    missing_ingredients: list[str]


def _norm_name(name: str) -> str:
    return (name or "").strip()


class NutritionDB:
    def __init__(self, nutrition_csv: Path) -> None:
        self._path = nutrition_csv
        self._map = self._load(nutrition_csv)

    @staticmethod
    def _load(path: Path) -> dict[str, NutritionPer100g]:
        m: dict[str, NutritionPer100g] = {}
        if not path.exists():
            return m

        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = _norm_name(row.get("name", ""))
                if not name:
                    continue
                try:
                    m[name] = NutritionPer100g(
                        kcal=float(row.get("kcal_per_100g", 0) or 0),
                        protein_g=float(row.get("protein_g_per_100g", 0) or 0),
                        fat_g=float(row.get("fat_g_per_100g", 0) or 0),
                        carbs_g=float(row.get("carbs_g_per_100g", 0) or 0),
                    )
                except Exception:
                    continue
        return m

    def lookup(self, ingredient_name: str) -> NutritionPer100g | None:
        return self._map.get(_norm_name(ingredient_name))


def compute_nutrition(
    *,
    ingredients: list[dict[str, Any]],
    servings: int,
    db: NutritionDB,
) -> NutritionTotals:
    servings = max(1, int(servings))
    missing: list[str] = []

    kcal = protein = fat = carbs = 0.0
    for ing in ingredients:
        name = _norm_name(str(ing.get("name", "")))
        if not name:
            continue
        amount_g = float(ing.get("amount_g", 0) or 0)
        if amount_g <= 0:
            continue

        per100 = db.lookup(name)
        if per100 is None:
            if name not in missing:
                missing.append(name)
            continue

        factor = amount_g / 100.0
        kcal += per100.kcal * factor
        protein += per100.protein_g * factor
        fat += per100.fat_g * factor
        carbs += per100.carbs_g * factor

    total = NutritionPer100g(kcal=kcal, protein_g=protein, fat_g=fat, carbs_g=carbs)
    per = NutritionPer100g(
        kcal=kcal / servings,
        protein_g=protein / servings,
        fat_g=fat / servings,
        carbs_g=carbs / servings,
    )
    return NutritionTotals(total=total, per_serving=per, missing_ingredients=missing)


def default_nutrition_db() -> NutritionDB:
    base_dir = Path(__file__).resolve().parents[1]
    return NutritionDB(nutrition_csv=base_dir / "data" / "nutrition.csv")

"""
Nutrition Service - Calculate nutrition information from ingredients
"""
import csv
import os
from typing import Dict, List, Optional

class NutritionCalculator:
    def __init__(self, nutrition_file: str):
        self.nutrition_file = nutrition_file
        self._nutrition_data = None
    
    def load_nutrition_data(self) -> Dict[str, Dict]:
        """Load nutrition data from CSV file"""
        if self._nutrition_data is not None:
            return self._nutrition_data
        
        nutrition_data = {}
        
        if not os.path.exists(self.nutrition_file):
            return nutrition_data
        
        try:
            with open(self.nutrition_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    ingredient_name = row['食材名'].strip()
                    nutrition_data[ingredient_name] = {
                        'kcal_per_100g': float(row['每100g热量(kcal)']),
                        'protein_per_100g': float(row['每100g蛋白质(g)']),
                        'fat_per_100g': float(row['每100g脂肪(g)']),
                        'carbs_per_100g': float(row['每100g碳水(g)'])
                    }
        except Exception as e:
            print(f"Error loading nutrition data: {e}")
        
        self._nutrition_data = nutrition_data
        return nutrition_data
    
    def calculate_nutrition(self, ingredients: List[Dict], servings: int = 1) -> Dict:
        """
        Calculate total nutrition for a list of ingredients
        
        Args:
            ingredients: List of ingredient dicts with 'name' and 'amount_g'
            servings: Number of servings to divide by
        
        Returns:
            Dict with total and per-serving nutrition
        """
        nutrition_data = self.load_nutrition_data()
        
        total_kcal = 0
        total_protein = 0
        total_fat = 0
        total_carbs = 0
        
        for ingredient in ingredients:
            name = ingredient.get('name', '').strip()
            amount_g = ingredient.get('amount_g', 0)
            
            # Try to find nutrition data
            nutrition = nutrition_data.get(name)
            if nutrition:
                ratio = amount_g / 100.0
                total_kcal += nutrition['kcal_per_100g'] * ratio
                total_protein += nutrition['protein_per_100g'] * ratio
                total_fat += nutrition['fat_per_100g'] * ratio
                total_carbs += nutrition['carbs_per_100g'] * ratio
        
        # Calculate per serving
        if servings > 0:
            per_serving = {
                'kcal': round(total_kcal / servings, 1),
                'protein': round(total_protein / servings, 1),
                'fat': round(total_fat / servings, 1),
                'carbs': round(total_carbs / servings, 1)
            }
        else:
            per_serving = {'kcal': 0, 'protein': 0, 'fat': 0, 'carbs': 0}
        
        return {
            'total': {
                'kcal': round(total_kcal, 1),
                'protein': round(total_protein, 1),
                'fat': round(total_fat, 1),
                'carbs': round(total_carbs, 1)
            },
            'per_serving': per_serving,
            'servings': servings
        }
    
    def get_ingredient_nutrition(self, ingredient_name: str) -> Optional[Dict]:
        """Get nutrition data for a specific ingredient"""
        nutrition_data = self.load_nutrition_data()
        return nutrition_data.get(ingredient_name.strip())

