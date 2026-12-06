"""Fixed factory defaults for the Mesh Mazowsze build form.

Keep the userPrefs values in package data, not browser fields. Only the two owner
names may override this preset; absent keys intentionally use firmware defaults.
"""

import json
from importlib import resources
from typing import Any

MESH_MAZOWSZE = "mesh-mazowsze"


def mesh_mazowsze(config: dict[str, Any]) -> dict[str, str]:
    """Return a fresh preset, optionally with the operator's nonempty owner names."""
    path = resources.files("mtfwbuilder.data").joinpath("mesh_mazowsze.json")
    output = json.loads(path.read_text(encoding="utf-8"))
    for field, key in (
        ("owner_short_name", "USERPREFS_CONFIG_OWNER_SHORT_NAME"),
        ("owner_long_name", "USERPREFS_CONFIG_OWNER_LONG_NAME"),
    ):
        if config.get(field):
            output[key] = config[field]
    return output
