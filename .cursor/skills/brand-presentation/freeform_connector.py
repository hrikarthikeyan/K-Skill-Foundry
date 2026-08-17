#!/usr/bin/env python3
"""Connects to the existing, governed BrandPresentationAgent_01 freeform/chart
drawing functions -- never copies, ports, or reimplements them (Brand
Presentation recovery, Slices 4-5).

Provenance: dynamically imports scripts/render_deck.py directly from the
pinned managed checkout at the path documented in
generate_presentation.py's SOURCE_CHECKOUT constant and
prerequisites.json's managed_sources entry (SOURCE_CHECKOUT here matches
that value, not a new/independent path decision). Never modifies that
checkout. Refuses to import anything from it unless preflight.py reports
the checkout is present, at its pinned commit, and clean -- the same
integrity gate generate_presentation.py already relies on (this module
does not change generate_presentation.py itself).

All four freeform types demonstrably used in the pinned checkout's own
example decks (work/deck*.json) are connected here:

- kpi_grid, quadrant (Slice 4): pure shapes/text, no asset dependency.
- hub_spoke (Slice 5): calls the pinned render_deck.py's own
  _resolve_asset()/_icon_path() against the checkout's existing
  assets/icons/ library -- reused as-is, not copied, not reimplemented.
  Icons are optional per hub/spoke in the upstream schema; when a real
  icon id is requested, _resolve_asset() already fails loudly (DeckError)
  if the file is missing -- re-raised here as FreeformConnectorError,
  never silently omitted.
- chart_frame (Slice 5): invokes the pinned checkout's own
  scripts/make_chart.py as a subprocess (matplotlib/numpy, unmodified,
  unreimplemented) to render a chart spec to a PNG, then calls the pinned
  _chart_frame() to embed it. A failed/missing chart never produces an
  empty chart frame -- generation failure raises before _chart_frame is
  ever called.

Verified: render_deck.py's own top-level imports are stdlib + PIL +
python-pptx only; make_chart.py's are matplotlib + numpy + stdlib only.
Nothing reused here imports pymupdf/fitz, svglib, or reportlab (those are
isolated to the separate, unconnected make_graphic.py -- never imported by
this module).
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent

# Matches generate_presentation.py's own SOURCE_CHECKOUT constant -- not an
# independent path decision.
SOURCE_CHECKOUT = Path.home() / ".ai-native-lc" / "managed-sources" / "brand-presentation-agent"

# Proven used in the pinned checkout's own example decks (work/deck*.json).
SUPPORTED_FREEFORM_TYPES = frozenset({"kpi_grid", "quadrant", "hub_spoke", "chart_frame"})


class FreeformConnectorError(Exception):
    """The pinned checkout could not be verified/used, or an unsupported
    freeform type was requested."""


def _verify_checkout_integrity():
    """Read-only: run preflight.py and refuse to proceed unless it reports
    the pinned checkout is present, at its pinned commit, and clean."""
    preflight = SKILL_DIR / "preflight.py"
    result = subprocess.run([sys.executable, str(preflight)], capture_output=True, text=True)
    if result.returncode != 0:
        raise FreeformConnectorError(
            "Refusing to use the managed BrandPresentationAgent checkout: preflight.py did not "
            "report READY.\n%s" % ((result.stdout or "") + (result.stderr or ""))
        )


def load_render_deck_module():
    """Dynamically import the pinned checkout's own render_deck.py, only
    after verifying its integrity. Returns the live module object -- the
    caller uses its functions directly, nothing is copied out of it."""
    _verify_checkout_integrity()
    render_deck_path = SOURCE_CHECKOUT / "scripts" / "render_deck.py"
    if not render_deck_path.is_file():
        raise FreeformConnectorError("render_deck.py not found in the managed checkout: %s" % render_deck_path)
    spec = importlib.util.spec_from_file_location("_pinned_render_deck", render_deck_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def make_brand(rd_module, brand_json_path=None):
    """Load the pinned checkout's own Brand class against its own
    brand.json -- both governed, neither modified."""
    path = brand_json_path or (SOURCE_CHECKOUT / "brand.json")
    return rd_module.Brand(str(path))


def generate_chart_png(rd_module, chart_spec, out_png_path, brand_json_path=None):
    """Invoke the pinned checkout's own scripts/make_chart.py, unmodified
    and unreimplemented, as a subprocess to render `chart_spec` (the same
    JSON shape make_chart.py already accepts) to a real PNG at
    `out_png_path`. Raises FreeformConnectorError -- and writes nothing
    usable -- if generation fails for any reason (missing matplotlib/numpy,
    a bad spec, a non-zero exit, or no file produced). Never returns a
    path to a missing or empty image."""
    make_chart = SOURCE_CHECKOUT / "scripts" / "make_chart.py"
    brand_path = Path(brand_json_path or (SOURCE_CHECKOUT / "brand.json"))

    spec_fd, spec_name = tempfile.mkstemp(suffix=".json")
    try:
        with open(spec_fd, "w", encoding="utf-8") as fh:
            json.dump(chart_spec, fh)
        result = subprocess.run(
            [sys.executable, str(make_chart), spec_name, "-o", str(out_png_path), "--brand", str(brand_path)],
            capture_output=True,
            text=True,
            cwd=str(SOURCE_CHECKOUT),
        )
    finally:
        Path(spec_name).unlink(missing_ok=True)

    out_path = Path(out_png_path)
    if result.returncode != 0 or not out_path.is_file():
        raise FreeformConnectorError(
            "Chart generation failed (scripts/make_chart.py, unmodified upstream tool): %s"
            % (((result.stdout or "") + (result.stderr or "")).strip() or "no output file was produced")
        )
    return out_path


def draw_freeform_element(slide, el, rd_module, brand, asset_root=None):
    """Draw one demonstrated freeform element onto an already-created
    real-layout slide, calling the pinned checkout's own drawing function
    directly. Raises FreeformConnectorError for any other type -- this
    connector supports only the types listed in SUPPORTED_FREEFORM_TYPES,
    never a silent approximation. Also re-raises the pinned module's own
    DeckError/ChartError (e.g. a missing hub_spoke icon asset) as
    FreeformConnectorError, so callers only need to catch one type."""
    el_type = el.get("type")
    if el_type not in SUPPORTED_FREEFORM_TYPES:
        raise FreeformConnectorError(
            "Unsupported freeform type for this connector: %r (connected: %s)"
            % (el_type, sorted(SUPPORTED_FREEFORM_TYPES))
        )
    root = asset_root or str(SOURCE_CHECKOUT)
    try:
        if el_type == "kpi_grid":
            rd_module._kpi_grid(slide, brand, el, root)
        elif el_type == "quadrant":
            rd_module._quadrant(slide, brand, el, root)
        elif el_type == "hub_spoke":
            rd_module._hub_spoke(slide, brand, el, root)
        elif el_type == "chart_frame":
            chart_spec = el.get("chart_spec")
            if not chart_spec:
                raise FreeformConnectorError("chart_frame element is missing required 'chart_spec'")
            with tempfile.TemporaryDirectory() as tmp:
                png_path = generate_chart_png(rd_module, chart_spec, Path(tmp) / "chart.png")
                el_with_image = dict(el)
                el_with_image["image"] = str(png_path)
                rd_module._chart_frame(slide, brand, el_with_image, root)
    except rd_module.DeckError as exc:
        raise FreeformConnectorError(str(exc)) from exc
