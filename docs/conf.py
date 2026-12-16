"""Sphinx configuration for the CentrifugalPump documentation.

API reference is generated from the NumPy-style docstrings via autodoc + napoleon;
the hand-written guides are Markdown, rendered through myst-parser. PySide6 is
mocked so the ``pumpflow`` package documents without a Qt install on Read the Docs.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.abspath(".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ext"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# -- Project information -----------------------------------------------------
project = "CentrifugalPump"
author = "Cristofer Antoni Souza Costa"
copyright = "2026, Cristofer Antoni Souza Costa"
release = "0.1.0"
version = "0.1"

# -- General configuration ---------------------------------------------------
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_autodoc_typehints",
    "myst_parser",
    "sphinxcontrib.mermaid",
    "notfound.extension",
    "pumpflow_theme",
    "pump_type_gallery",
]

templates_path = ["_templates"]
# docs/README.md is the human doc hub; index.rst is the Sphinx landing page, so
# keep the hub out of the rendered site to avoid a duplicate, orphaned page.
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "README.md", "archive/2026-12-16_002_web/*", "archive/2026-12-16_003_public-split/*", "archive/2026-12-16_005_documentation-refresh/*",
    "archive/2026-12-16_006_pump-type-visual-guide/*", "archive/2026-12-16_007_api610-pump-type-schematics/*",
    # Project history stays in the repository, not on the site.
    "changes/NEXT_STEPS.md", "archive/2026-12-16_001_masterpiece/*", "adr/*", "sprints/*",
    "reviews/*", "DEV_JOURNEY.md", "REMOVAL_MAP.md", "product/audience.md"]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# -- autodoc / napoleon ------------------------------------------------------
autosummary_generate = True
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}
autodoc_member_order = "bysource"
# Qt is a heavy GUI dependency and is not installed on the docs builder.
autodoc_mock_imports = ["PySide6"]

napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_use_rtype = False
# Docstrings write Pint quantities as ``Q_``; a bare word ending in "_" is an
# RST reference, so map the alias to the real type.
napoleon_preprocess_types = True
# Render "Attributes" sections as :ivar: fields of the class: dataclass fields
# are also documented by autodoc (undoc-members), and separate attribute
# directives would describe them twice.
napoleon_use_ivar = True
napoleon_type_aliases = {"Q_": "pint.Quantity"}

always_document_param_types = False

# -- MyST (Markdown) ---------------------------------------------------------
# dollarmath: the concept pages (docs/concepts/) write formulas as $...$ / $$...$$.
myst_enable_extensions = ["colon_fence", "deflist", "dollarmath"]
myst_heading_anchors = 3
# Render the existing ```mermaid fenced blocks via sphinxcontrib-mermaid.
myst_fence_as_directive = ["mermaid"]
# Links to source files or to pages kept off the site use GitHub URLs, so a
# missing cross-reference is a real broken link: not suppressed (fails -W).

# -- intersphinx -------------------------------------------------------------
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "pint": ("https://pint.readthedocs.io/en/stable/", None),
}

# -- HTML output -------------------------------------------------------------
html_theme = "furo"
html_title = "PumpFlow"
html_static_path = ["_static"]
html_theme_options = {
    # "Edit this page" / "View source" icons link to the repository.
    "source_repository": "https://github.com/eu-cristofer/CentrifugalPump/",
    "source_branch": "main",
    "source_directory": "docs/",
    # PumpFlow's identity: every value is a --pf-* property generated from
    # pump/design/tokens.json by docs/_ext/pumpflow_theme.py.
    "light_css_variables": {
        "color-brand-primary": "var(--pf-accent)",
        "color-brand-content": "var(--pf-accent)",
        "color-brand-visited": "var(--pf-accent)",
        "color-link--hover": "var(--pf-accent-hover)",
        "color-foreground-primary": "var(--pf-body-text)",
        "color-foreground-secondary": "var(--pf-subtle-text)",
        "color-background-primary": "var(--pf-surface)",
        "color-background-secondary": "var(--pf-surface-sunken)",
        "color-code-background": "var(--pf-mono-bg)",
        # Fonts are not colours: set once here, they apply in dark mode too.
        "font-stack": "var(--pf-font-sans)",
        "font-stack--monospace": "var(--pf-font-mono)",
        "pf-heading": "var(--pf-title-bg)",
        "pf-table-head": "var(--pf-surface-muted)",
    },
    # Dark mode keeps Furo's palette: the brand accent reaches only 3.5:1 on
    # Furo's dark background, below the 4.5:1 text floor.  Only the two pf-*
    # helpers used by _static/pumpflow.css are set.
    "dark_css_variables": {
        "pf-heading": "var(--color-foreground-primary)",
        "pf-table-head": "var(--color-background-secondary)",
    },
}

# Favicon: the impeller icon generated by `node web/scripts/tokens.mjs`
# (git-ignored), as in the web app.  Run it first; without it the site builds
# without a favicon.  The sidebar brand is the welcome-screen header instead
# of a logo (docs/_templates/sidebar/brand.html).
_ICON = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "web", "public", "icon.svg"
)
if os.path.exists(_ICON):
    html_favicon = _ICON

# -- 404 page (sphinx-notfound-page) -----------------------------------------
# GitHub Pages serves the site under /<repo>/; the 404 page's links must be
# absolute to work at any depth.
notfound_urls_prefix = "/CentrifugalPump/"

# -- linkcheck ---------------------------------------------------------------
# app/ is the web app, deployed beside the docs only on GitHub Pages.
linkcheck_ignore = [r"^app/$"]
# GitHub builds heading anchors in the browser; linkcheck cannot see them.
linkcheck_anchors_ignore_for_url = [r"https://github\.com/"]
