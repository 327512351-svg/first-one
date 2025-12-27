from __future__ import annotations

from flask import Blueprint, render_template, request

from recipe_app.services.nutrition import compute_nutrition, default_nutrition_db
from recipe_app.services.recipe_renderer import RenderPrefs, render_steps, scale_and_apply_prefs_ingredients
from recipe_app.services.recipe_store import default_recipe_store

main_bp = Blueprint("recipe_main", __name__)


@main_bp.get("/")
def index():
    store = default_recipe_store()
    recipes = store.list_recipe_metas()
    return render_template("index.html", recipes=recipes)


@main_bp.post("/generate")
def generate():
    store = default_recipe_store()
    recipes = store.list_recipe_metas()
    selected_ids = request.form.getlist("recipe_ids")

    servings = int(request.form.get("servings", "2") or "2")
    saltiness = request.form.get("saltiness", "normal")
    spicy = request.form.get("spicy", "none")

    prefs = RenderPrefs(servings=servings, saltiness=saltiness, spicy=spicy)
    selected_set = set(selected_ids)
    selected_metas = [r for r in recipes if r["id"] in selected_set]

    db = default_nutrition_db()
    rendered_recipes = []

    for meta in selected_metas:
        tpl = store.load(meta["id"])
        ratio = max(0.1, prefs.servings / max(1, tpl.default_servings))
        ingredients, notes = scale_and_apply_prefs_ingredients(ingredients=tpl.ingredients, ratio=ratio, prefs=prefs)
        steps = render_steps(tpl.steps)
        nutrition = compute_nutrition(ingredients=ingredients, servings=prefs.servings, db=db)

        total_time_min = int((tpl.tags or {}).get("total_time_min") or sum(s["time_min"] for s in steps))

        rendered_recipes.append(
            {
                "id": tpl.recipe_id,
                "name": tpl.name,
                "tags": tpl.tags,
                "servings": prefs.servings,
                "ingredients": ingredients,
                "steps": steps,
                "notes": notes,
                "nutrition": nutrition,
                "total_time_min": total_time_min,
            }
        )

    return render_template(
        "result.html",
        rendered_recipes=rendered_recipes,
        servings=prefs.servings,
        saltiness=saltiness,
        spicy=spicy,
    )


@main_bp.get("/recipe/<recipe_id>")
def recipe_detail(recipe_id: str):
    store = default_recipe_store()

    servings = int(request.args.get("servings", "2") or "2")
    saltiness = request.args.get("saltiness", "normal")
    spicy = request.args.get("spicy", "none")
    prefs = RenderPrefs(servings=servings, saltiness=saltiness, spicy=spicy)

    tpl = store.load(recipe_id)
    ratio = max(0.1, prefs.servings / max(1, tpl.default_servings))

    ingredients, notes = scale_and_apply_prefs_ingredients(ingredients=tpl.ingredients, ratio=ratio, prefs=prefs)
    steps = render_steps(tpl.steps)
    nutrition = compute_nutrition(ingredients=ingredients, servings=prefs.servings, db=default_nutrition_db())
    total_time_min = int((tpl.tags or {}).get("total_time_min") or sum(s["time_min"] for s in steps))

    recipe = {
        "id": tpl.recipe_id,
        "name": tpl.name,
        "tags": tpl.tags,
        "servings": prefs.servings,
        "ingredients": ingredients,
        "steps": steps,
        "notes": notes,
        "nutrition": nutrition,
        "total_time_min": total_time_min,
    }
    return render_template("recipe_detail.html", recipe=recipe, saltiness=saltiness, spicy=spicy)
