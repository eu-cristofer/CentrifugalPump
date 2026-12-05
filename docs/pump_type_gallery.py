"""Sphinx gallery derived from packaged catalog; writes no source assets."""

import base64
from html import escape
from pathlib import Path

from pump.pump_types import catalog, guide_labels


def render_gallery(lang="en"):
    labels = guide_labels(lang)
    language = "pt" if labels == guide_labels("pt") else "en"
    parts = [f'<div class="pump-type-gallery" lang="{language}">']
    family = None
    for entry in catalog(lang):
        if entry["family"] != family:
            if family is not None:
                parts.append("</section>")
            family = entry["family"]
            parts.append(
                f'<section data-family="{escape(family)}"><h2>{escape(family)} — {escape(entry["family_label"])}</h2>'
            )
        parts.append(
            f'<article id="pump-type-{entry["code"]}" data-code="{entry["code"]}"><h3>{entry["code"]} — {escape(entry["description"])}</h3>'
        )
        parts.extend(
            f"<p>{escape(note)}</p>" for note in entry.get("presentation_notes", [])
        )
        parts.append(
            "<ul>"
            + "".join(f"<li>{escape(d)}</li>" for d in entry["distinctions"])
            + "</ul>"
        )
        for layer, key in (
            ("construction", "construction_svg"),
            ("measurements", "measurement_svg"),
        ):
            parts.append(
                f'<figure data-layer="{layer}"><h4>{escape(labels[layer])}</h4>'
            )
            svg = entry[key]
            if svg:
                data = base64.b64encode(svg.encode()).decode()
                alt = escape(f'{entry["alt"]} {labels[layer]}', quote=True)
                parts.append(
                    f'<img src="data:image/svg+xml;base64,{data}" alt="{alt}" style="max-width:100%;height:auto" />'
                )
            else:
                parts.append(f'<p>{escape(labels["unavailable"])}</p>')
            parts.append(
                f'<figcaption>{escape(entry["generic_note"])}</figcaption></figure>'
            )
        parts.append(
            "<dl>"
            + "".join(
                f'<div data-location="{loc["key"]}"><dt>{loc["key"].upper()}</dt><dd>{escape(loc["label"])}</dd></div>'
                for loc in entry["locations"]
            )
            + "</dl>"
        )
        parts.append(f'<p>{escape(labels["location_note"])}</p>')
        parts.append(f'<p>{escape(entry["source"]["artwork"]["asset"]["omitted"])}</p>')
        parts.append(
            f'<p><code>{escape(entry["source"]["status"])}</code></p></article>'
        )
    if family is not None:
        parts.append("</section>")
    parts.append("</div>")
    return "\n".join(parts)


def setup(app):
    from docutils import nodes
    from docutils.parsers.rst import Directive, directives

    class PumpTypeGallery(Directive):
        has_content = False
        option_spec = {"language": lambda v: directives.choice(v, ("en", "pt"))}

        def run(self):
            lang = self.options.get("language", "en")
            root = Path(__file__).resolve().parents[1]
            env = getattr(self.state.document.settings, "env", None)
            if env is not None:
                paths = {
                    "pump/pump_types.py",
                    "pump/vibration.py",
                    "pump/design/tokens.json",
                    "pump/design/pump_types/provenance.json",
                    "docs/pump_type_gallery.py",
                }
                paths.update(
                    e["construction_asset"].split("#", 1)[0] for e in catalog(lang)
                )
                for path in sorted(paths):
                    env.note_dependency(str(root / path))
            return [nodes.raw("", render_gallery(lang), format="html")]

    app.add_directive("pump-type-gallery", PumpTypeGallery)
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}
