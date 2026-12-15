"""Shared, edition-scoped notices; no settings or conformity verdicts."""

import json
from importlib.resources import files

from pump import design
from pump.design.pump_types.renderer import render_construction


def presentation_notes(code, lang="en"):
    lang = "pt" if (lang or "").lower().startswith("pt") else "en"
    root = files("pump.design").joinpath("pump_types")
    classification = json.loads(
        root.joinpath("classification.json").read_text(encoding="utf-8")
    )
    measurement = json.loads(
        root.joinpath("measurement.json").read_text(encoding="utf-8")
    )
    record = classification["types"].get(code)
    if record is None:
        return []
    group = measurement["groups"][measurement["types"][code]]
    notes = [
        (
            "Classificação verificada no texto da edição 12; não comprova conformidade integral nem verifica outras edições. "
            if lang == "pt"
            else "Classification fields checked against edition 12; not full equipment compliance or verification of other editions. "
        )
        + record["source"],
        group["notes"][lang]
        + " "
        + group["axes"]["source"]
        + " ["
        + group["axes"]["status"]
        + "]",
        (
            "Marcadores existentes do aplicativo, não posições normativas de sensores."
            if lang == "pt"
            else "Existing application markers, not normative sensor positions."
        ),
        (
            "H/V no ponto nominal e demais pontos no plano da maior leitura: recomendação, não todos os eixos em cada ponto (§6.9.4.2)."
            if lang == "pt"
            else "H/V at rated flow, other points in the higher-reading plane: recommendation, not every axis at each point (§6.9.4.2)."
        ),
        (
            "Eixo X/Y: condicional a mancais hidrodinâmicos e previsão de sondas. Deslocamento pico a pico é distinto de velocidade RMS na carcaça (§6.9.4.2 b, .4, .5)."
            if lang == "pt"
            else "Shaft X/Y: conditional on hydrodynamic bearings and probe provisions. Peak-to-peak displacement differs from housing velocity RMS (§6.9.4.2 b, .4, .5)."
        ),
    ]
    if code in classification["special_consideration"]["codes"]:
        notes.append(
            "Consideração especial: especificação do comprador e experiência comprovada do fabricante para a aplicação; não é reprovação automática (§6.2, Tabela 3)."
            if lang == "pt"
            else "Special consideration: purchaser specification and proven manufacturer application experience; not an automatic rejection (§6.2, Table 3)."
        )
    if code == "BB1":
        notes.append(
            "BB1-A pelos pés / BB1-B próximo à linha de centro: prévias temporárias, código salvo BB1."
            if lang == "pt"
            else "BB1-A foot / BB1-B near-centerline: transient previews, saved code BB1."
        )
    if code == "OH6":
        notes.append(
            "Exemplo horizontal; orientação vertical também permitida."
            if lang == "pt"
            else "Horizontal example; vertical orientation also permitted."
        )
    if code == "VS7":
        notes.append(
            "Exemplo com voluta; voluta com difusor também é alternativa."
            if lang == "pt"
            else "Volute example; volute with diffuser is also an alternative."
        )
    return notes


def construction_variants(code, lang="en"):
    if code != "BB1":
        return []
    labels = (
        ("Apoio pelos pés", "Apoio próximo à linha de centro")
        if lang == "pt"
        else ("Foot support", "Near-centerline support")
    )
    return [
        {
            "code": variant,
            "label": variant + " — " + label,
            "svg": design.render(render_construction("BB1", lang, variant)).replace(
                "<!-- MEASUREMENTS -->", ""
            ),
        }
        for variant, label in zip(("BB1-A", "BB1-B"), labels)
    ]
