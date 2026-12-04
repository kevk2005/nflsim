"""Minimal TOML writer for the engine config (stdlib tomllib only reads)."""
from __future__ import annotations

import json
import math


def _val(v) -> str:
    if hasattr(v, "item") and not isinstance(v, (list, tuple, str)) and getattr(v, "ndim", 0) == 0:
        v = v.item()
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return "0.0"
        r = repr(float(round(v, 6)))
        return r if ("." in r or "e" in r) else r + ".0"
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_val(x) for x in v) + "]"
    if hasattr(v, "item"):
        return _val(v.item())
    raise TypeError(type(v))


def dumps(d: dict, prefix: str = "") -> str:
    out = []
    scalars = {k: v for k, v in d.items() if not isinstance(v, dict)}
    tables = {k: v for k, v in d.items() if isinstance(v, dict)}
    for k, v in scalars.items():
        out.append(f"{k} = {_val(v)}")
    for k, v in tables.items():
        name = f"{prefix}.{k}" if prefix else k
        out.append(f"\n[{name}]")
        out.append(dumps(v, name))
    return "\n".join(x for x in out if x != "")
