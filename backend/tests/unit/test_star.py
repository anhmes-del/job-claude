from __future__ import annotations

from app.services.interview.star import THEMES


def test_all_themes_have_full_star():
    required = {"title", "situation", "task", "action", "result", "keywords"}
    for theme, base in THEMES.items():
        assert required.issubset(set(base.keys())), theme
        assert all(isinstance(base[k], str) and base[k].strip() for k in ["situation", "task", "action", "result"])
        assert isinstance(base["keywords"], list) and base["keywords"]
