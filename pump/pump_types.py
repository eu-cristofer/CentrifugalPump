"""Qt-free, bilingual visual guidance; engineering mappings stay in vibration.

All illustrations are generic original project schematics, not exact cutaways
or official standard figures. Unknown types are never inferred from defaults.
"""

from __future__ import annotations

import json
from html import escape
from importlib.resources import files
from typing import Any

from . import design
from .vibration import PUMP_TYPES, locations_for, pump_family

_PT = {
    "OH1": "Em balanço, acoplamento flexível, horizontal, apoio pelos pés",
    "OH2": "Em balanço, acoplamento flexível, horizontal, apoio na linha de centro",
    "OH3": "Em balanço, acoplamento flexível, vertical em linha, suporte de mancais",
    "OH4": "Em balanço, acoplamento rígido, vertical em linha",
    "OH5": "Em balanço, diretamente acoplada, vertical em linha",
    "OH6": "Em balanço, alta rotação, engrenagens integradas",
    "BB1": "Entre mancais, 1–2 estágios, bipartida axialmente",
    "BB2": "Entre mancais, 1–2 estágios, bipartida radialmente",
    "BB3": "Entre mancais, multiestágio, bipartida axialmente",
    "BB4": "Entre mancais, multiestágio, carcaça simples, bipartida radialmente",
    "BB5": "Entre mancais, multiestágio, carcaça dupla, bipartida radialmente",
    "VS1": "Suspensa verticalmente, carcaça simples, difusor, descarga pela coluna",
    "VS2": "Suspensa verticalmente, carcaça simples, voluta, descarga pela coluna",
    "VS3": "Suspensa verticalmente, carcaça simples, fluxo axial, descarga pela coluna",
    "VS4": "Suspensa verticalmente, carcaça simples, voluta, eixo longo, descarga separada",
    "VS5": "Suspensa verticalmente, carcaça simples, eixo em balanço, descarga separada",
    "VS6": "Suspensa verticalmente, carcaça dupla, difusor",
    "VS7": "Suspensa verticalmente, carcaça dupla, voluta",
}
_FAMILIES = {
    "en": {"OH": "Overhung", "BB": "Between bearings", "VS": "Vertically suspended"},
    "pt": {"OH": "Em balanço", "BB": "Entre mancais", "VS": "Suspensa verticalmente"},
}
_LOC_PT = {
    "de": "Carcaça do mancal do lado do acionamento",
    "nde": "Carcaça do mancal do lado oposto ao acionamento",
    "drv": "Superfície de montagem do acionador",
    "pbh": "Carcaça do mancal da bomba",
    "gb": "Carcaça da caixa de engrenagens",
    "tbh": "Carcaça do mancal de escora / flange do motor",
}
_LABELS = {
    "en": {
        "title": "Pump-type visual guide",
        "compare": "Compare pump types",
        "construction": "Construction",
        "measurements": "Measurement locations",
        "language": "Guide language",
        "confirm": "Confirm",
        "cancel": "Cancel",
        "close": "Close",
        "none": "No pump type selected",
        "unknown": "Unknown pump type",
        "unavailable": "Illustration unavailable",
        "generic": "General configuration; not an exact cutaway",
        "readonly": "Read-only: supplied by Rated Point",
        "documentation": "Open documentation",
        "documentation_offline": "External documentation may be unavailable offline.",
        "family_all": "All construction families",
        "select": "Select pump type",
        "clear": "Clear pump type",
        "origin": "Value origin",
        "check_datasheet": "Check the manufacturer datasheet; the drawing alone does not identify the subtype.",
        "location_note": "Existing application mapping, not sensor coordinates or independently verified standard figures. OH3 locations are also used for OH4/OH5.",
    },
    "pt": {
        "title": "Guia visual dos tipos de bomba",
        "compare": "Comparar tipos de bomba",
        "construction": "Construção",
        "measurements": "Locais de medição",
        "language": "Idioma do guia",
        "confirm": "Confirmar",
        "cancel": "Cancelar",
        "close": "Fechar",
        "none": "Nenhum tipo de bomba selecionado",
        "unknown": "Tipo de bomba desconhecido",
        "unavailable": "Ilustração indisponível",
        "generic": "Configuração geral; não é um corte construtivo exato",
        "readonly": "Somente leitura: fornecido pelo Ponto nominal",
        "documentation": "Abrir documentação",
        "documentation_offline": "A documentação externa pode estar indisponível sem conexão.",
        "family_all": "Todas as famílias construtivas",
        "select": "Selecionar tipo de bomba",
        "clear": "Limpar tipo de bomba",
        "origin": "Origem do valor",
        "check_datasheet": "Consulte a folha de dados do fabricante; o desenho isolado não identifica o subtipo.",
        "location_note": "Mapeamento existente do aplicativo, não coordenadas de sensores nem figuras normativas verificadas. Os locais de OH3 também são usados para OH4/OH5.",
    },
}
# Presentation anchors only; membership and order come from locations_for().
_ANCHORS = {
    "OH": {"de": (190, 120, 166, 72), "nde": (240, 120, 236, 190)},
    "OH_VIL": {"drv": (220, 90, 280, 84), "pbh": (220, 128, 280, 132)},
    "OH6": {"gb": (220, 120, 196, 68)},
    "BB": {"de": (140, 120, 114, 72), "nde": (300, 120, 294, 72)},
    "VS": {"tbh": (220, 96, 280, 92)},
}


def _language(lang: str | None) -> str:
    value = (lang or "").strip().lower().replace("_", "-")
    return "pt" if value == "pt" or value.startswith("pt-") else "en"


def guide_labels(lang: str = "en") -> dict[str, str]:
    """Fresh shared labels; guide-local language never changes project settings."""
    return dict(_LABELS[_language(lang)])


def _resource_text(name: str) -> str:
    return files("pump.design").joinpath("pump_types", name).read_text(encoding="utf-8")


def _render_svg(code: str, lang: str, measurements: bool) -> str | None:
    if not measurements:
        from .design.pump_types.renderer import render_construction

        try:
            _resource_text("renderer.py")
        except FileNotFoundError:
            return None
        template = render_construction(code, lang)
        title = escape(
            f"{code}: {_PT[code] if lang == 'pt' else PUMP_TYPES[code]}. {guide_labels(lang)['generic']}."
        )
        template = template.replace(
            template[template.index("<title>") + 7 : template.index("</title>")],
            title,
            1,
        )
        return design.render(template).replace("<!-- MEASUREMENTS -->", "")
    group = pump_family(code)
    if group is None:
        return None
    try:
        template = _resource_text(f"{group.lower()}.svg")
    except FileNotFoundError:
        return None
    labels = guide_labels(lang)
    desc = _PT[code] if lang == "pt" else PUMP_TYPES[code]
    layer = labels["measurements" if measurements else "construction"]
    title = escape(f"{code}: {desc}. {layer}. {labels['generic']}.")
    overlay = ""
    if measurements:
        markers = []
        for loc in locations_for(code):
            x, y, tx, ty = _ANCHORS[group][loc.key]
            label = _LOC_PT[loc.key] if lang == "pt" else loc.label
            markers.append(
                f'<g data-location="{loc.key}"><title>{escape(label)}</title>'
                f'<path d="M{x} {y} L{tx} {ty - 8}" fill="none" stroke="@accent"/>'
                f'<circle cx="{x}" cy="{y}" r="7" fill="@surface" stroke="@accent"/>'
                f'<text x="{tx}" y="{ty}" fill="@chart-ink">{loc.key.upper()}</text></g>'
            )
        overlay = (
            f'<g font-family="{escape(design.family(), quote=True)}" '
            f'font-size="{design.font_px("body"):g}px">' + "".join(markers) + "</g>"
        )
    return design.render(
        template.replace("<!-- TITLE -->", title).replace(
            "<!-- MEASUREMENTS -->", overlay
        )
    )


def get_type(code: str | None, lang: str = "en") -> dict[str, Any] | None:
    """Fresh JSON-safe metadata; unknown/empty never inherits DE/NDE fallback."""
    known = (code or "").strip().upper()
    if known not in PUMP_TYPES:
        return None
    language = _language(lang)
    group = pump_family(known)
    assert group is not None
    asset = f"{group.lower()}.svg"
    labels = guide_labels(language)
    desc = _PT[known] if language == "pt" else PUMP_TYPES[known]
    manifest = json.loads(_resource_text("provenance.json"))
    classification = json.loads(_resource_text("classification.json"))["types"][known]
    measurement = json.loads(_resource_text("measurement.json"))
    guidance = measurement["groups"][measurement["types"][known]]
    from .pump_type_notes import presentation_notes, construction_variants

    return {
        "code": known,
        "family": known[:2],
        "family_label": _FAMILIES[language][known[:2]],
        "measurement_group": group,
        "description": desc,
        "distinctions": [p.strip() for p in desc.split(",")[1:]],
        "generic": True,
        "generic_note": labels["generic"],
        "alt": f"{known}: {desc}. {labels['generic']}.",
        "locations": [
            {
                "key": loc.key,
                "label": _LOC_PT[loc.key] if language == "pt" else loc.label,
            }
            for loc in locations_for(known)
        ],
        "source": {
            "status": "code-recorded-unverified",
            "verified": False,
            "implementation": "pump/vibration.py::PUMP_TYPES, pump_family, locations_for, LOCATIONS",
            "reference": "API 610 8th Table 1-1; 11th/12th Table 1 (source-recorded, not independently checked)",
            "classification": {
                "edition": 12,
                "fields": classification["fields"],
                "reference": classification["source"],
            },
            "artwork": {
                "manifest": "pump/design/pump_types/provenance.json",
                "origin": manifest["origin"],
                "license": manifest["license"],
                "review_status": manifest["review_status"],
                "asset": manifest["assets"][asset],
            },
        },
        "construction_asset": f"pump/design/pump_types/renderer.py#{known}",
        "construction_renderer": "pump/design/pump_types/renderer.py",
        "presentation_notes": presentation_notes(known, language),
        "construction_variants": construction_variants(known, language),
        "measurement_guidance": {
            "metadata": measurement["metadata"],
            "edition": 12,
            "axes": guidance["axes"],
            "locations": guidance["locations"],
            "shared": measurement["shared"],
            "note": guidance["notes"][language],
        },
        "construction_variant": "BB1-A (illustrative)" if known == "BB1" else "",
        "construction_limitations": "Original symbolic configuration; proportions and optional arrangements are illustrative. VS stage count is unspecified; BB1/BB2 show one of the permitted stage counts. OH6 is horizontal here; BB5 inner details are schematic; VS7 shows the volute alternative.",
        "construction_svg": _render_svg(known, language, False),
        "measurement_svg": _render_svg(known, language, True),
    }


def catalog(lang: str = "en") -> list[dict[str, Any]]:
    """Every supported code in authoritative insertion order."""
    entries = [get_type(code, lang) for code in PUMP_TYPES]
    return [entry for entry in entries if entry is not None]
