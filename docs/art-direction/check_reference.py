"""Read-only preflight for the MathMine art brief. Requires Pillow."""
from itertools import combinations
import json
from pathlib import Path
import re

from PIL import Image

HERE = Path(__file__).resolve().parent


def check():
    spec = json.loads((HERE / "crossing-spec.json").read_text(encoding="utf-8"))
    for name in ("arrival", "craft", "crossing", "poses", "biomes"):
        with Image.open(HERE / (name + ".png")) as picture:
            assert picture.format == "PNG" and picture.width >= 800, name
            print(name, picture.size)
            picture.verify()

    docs = [*HERE.glob("*.md"), HERE.parents[1] / "README.md",
            HERE.parent / "audit-2026-12-16" / "Implementation-Plan.md"]
    for doc in docs:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if not link.startswith(("http:", "https:", "#")):
                assert (doc.parent / link.split("#")[0]).is_file(), (doc, link)

    width, height = spec["logical_px"]
    tile = spec["tile_px"]
    for key in ("quest_px", "workshop_px", "tray_px"):
        x, y, w, h = spec[key]
        assert 0 <= x < x + w <= width and 0 <= y < y + h <= height, key
    assert spec["quest_px"][1] + spec["quest_px"][3] <= spec["workshop_px"][1]
    left, right = spec["river_columns_inclusive"]
    near, far = spec["landing_columns_inclusive"]
    assert near[1] + 1 == left and right + 1 == far[0]
    assert (spec["bridge_rows_inclusive"][1] + 1) * tile <= spec["tray_px"][1]
    for col, row in spec["build_trigger_tiles"]:
        assert col < left and (row + 1) * tile <= spec["tray_px"][1]
    assert spec["hero_tile"][0] < left and spec["beetle_tile"][0] > right
    deck, rail, posts = spec["parts"]
    for piece, start, end in ((deck, left, right), (rail, near[0], far[1])):
        assert piece["start_x"] == start * tile
        assert piece["units"] * piece["unit_width"] == (end - start + 1) * tile
        solutions = {tuple(sorted(p)) for p in combinations(piece["inventory"], 2)
                     if sum(p) == piece["target"]}
        assert solutions == ({(1, 2)} if piece is deck else {(1, 4), (2, 3)})
    assert posts["given"] == len(posts["existing_xy"])
    assert posts["given"] + len(posts["new_xy"]) == posts["target"]
    assert posts["target"] - posts["given"] in posts["choices"]
    for part in spec["parts"]:
        events = part["place_ms"]
        assert part["units"] == part["target"]
        assert len(events) == part["units"] - part.get("given", 0)
        assert events == sorted(events) and events[-1] < spec["timing_ms"]["settle_end"]
    print("PASS: reference images, local links, layout and tutorial fixtures")


if __name__ == "__main__":
    check()
