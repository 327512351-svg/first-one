from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RecipeTemplate:
    recipe_id: str
    name: str
    default_servings: int
    ingredients: list[dict[str, Any]]
    steps: list[dict[str, Any]]
    tags: dict[str, Any]


class RecipeStore:
    def __init__(self, recipes_dir: Path) -> None:
        self._recipes_dir = recipes_dir

    def list_recipe_metas(self) -> list[dict[str, Any]]:
        metas: list[dict[str, Any]] = []
        for p in sorted(self._recipes_dir.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                metas.append(
                    {
                        "id": data.get("id") or p.stem,
                        "name": data.get("name", p.stem),
                        "difficulty": (data.get("tags") or {}).get("difficulty", "unknown"),
                        "cuisine": (data.get("tags") or {}).get("cuisine", "unknown"),
                    }
                )
            except Exception:
                # Skip broken template files to keep the UI usable.
                continue
        return metas

    def load(self, recipe_id: str) -> RecipeTemplate:
        path = self._recipes_dir / f"{recipe_id}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        return RecipeTemplate(
            recipe_id=data.get("id") or recipe_id,
            name=data["name"],
            default_servings=int(data.get("default_servings", 1)),
            ingredients=list(data.get("ingredients", [])),
            steps=list(data.get("steps", [])),
            tags=dict(data.get("tags", {})),
        )


def default_recipe_store() -> RecipeStore:
    base_dir = Path(__file__).resolve().parents[1]
    return RecipeStore(recipes_dir=base_dir / "data" / "recipes")
