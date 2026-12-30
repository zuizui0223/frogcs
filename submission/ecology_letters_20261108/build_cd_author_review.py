"""Prepare Ecology Letters C-macro/D-mechanism author-review documents; no new science."""
from __future__ import annotations
import hashlib, json, re, shutil, sys
from pathlib import Path

from build_editorial_bundle import make_main, to_docx
from build_supplement_word import ARCHIVE_URL, MARKDOWN_LINK, build_supplement_word
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
PREP = ROOT / "submission/ecology_letters_20261108"
OUT = PREP / "_cd_review_bundle"
MAIN = ROOT / "editorial/MAIN_TEXT_CD_ECOLOGY_LETTERS_2026-11-09.md"
SI = ROOT / "editorial/SUPPLEMENTARY_METHODS_AND_EVIDENCE_R1_R4_2026-11-05.md"
REFS = ROOT / "editorial/REFERENCES_R1_R4_P1_G6_2026-11-06.md"
BIB = ROOT / "editorial/REFERENCES_R1_R4_P1_G6_2026-11-06.bib"
NOVELTY = ROOT / "editorial/EL_PRIMARY_LITERATURE_AND_NOVELTY_AUDIT_2026-11-09.md"
TIMING_AUDIT = ROOT / "editorial/DEVELOPMENTAL_TIMING_REFERENCE_AUDIT_2026-12-30.md"
COVER = PREP / "COVER_LETTER_CD_AUTHOR_REVIEW.md"
TITLE = PREP / "TITLE_PAGE_CD_AUTHOR_REVIEW.md"
SRCFIG = ROOT / "editorial/figures"
ADMIN = [
    PREP / "COAUTHOR_REVIEW_AND_SUBMISSION_APPROVAL_REQUEST.md",
    PREP / "EL_OFFICIAL_REQUIREMENTS_AND_ARCHIVE_GATE_20261108.md",
    PREP / "NOVELTY_AND_REVIEWER_AUTHOR_CHECK.md",
    PREP / "CLAIM_EVIDENCE_REVIEWER_CHECKLIST_20261109.md",
    PREP / "DATA_CODE_DOI_ARCHIVE_PREFLIGHT_20261109.md",
]

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verify() -> tuple[str, str, str, int, int]:
    main = MAIN.read_text(encoding="utf-8")
    si = SI.read_text(encoding="utf-8")
    refs = REFS.read_text(encoding="utf-8")
    abs_text = main.split("## Abstract\n\n",1)[1].split("\n\n**Keywords:",1)[0]
    body = main.split("## Introduction\n",1)[1].split("## Figure legends",1)[0]
    aw, mw = len(abs_text.split()), len(body.split())
    assert 0 < aw <= 150 and 3000 <= mw <= 5000, (aw,mw)
    assert all(term in abs_text for term in ("2.71 and 2.75", "0.040 and 0.041", "exploratory 40-day tadpole delay", "predator–prey developmental timing", "attenuated the negative odonate–caudate interaction", "two long-duration contrasts"))
    title = main.splitlines()[0].removeprefix("# ")
    assert title == "Relative developmental timing can reverse the demographic effects of habitat-mediated predation"
    assert f"**Title:** {title}" in TITLE.read_text(encoding="utf-8")
    assert f"“{title},”" in COVER.read_text(encoding="utf-8")
    running = re.search(r"\*\*Running title:\*\* (.+) \((\d+) characters\)", TITLE.read_text(encoding="utf-8"))
    assert running and len(running.group(1)) == int(running.group(2)) < 45
    assert "Relative predator–prey developmental timing can thus reverse the demographic value of vegetation within these food webs." in abs_text
    assert "### Exploratory seasonal carryover mechanisms" not in main
    assert "### Two routes from one larval season to the next" not in main
    assert "S15a" in main.split("## Discussion", 1)[1]
    assert "### S5a. Cohort carryover" in si and "### S15a. Predation on emerging" in si
    assert not re.search(r"\b(?:G\d+[a-z]?|P1|R[1-5]|cover_SF|support_DF|canonical IDs|source-background|context [0-2])\b", main, re.I)
    # All submission-section headings must describe the finding, not internal run IDs.
    assert main.count("### Frog-calling associations vary with caudates and vegetation") == 1
    assert main.count("### Salamander development reverses the demographic effect of vegetation") == 1
    assert main.count("### Vegetation effects across rates and distinct sets of food webs") == 1
    assert "## Figure legends" in main and "## Figure captions and submission layout" not in main
    assert not re.search(r"(?m)^###\s+(?:[A-Z]\d?\.|G\d|R\d|P\d)",main)
    assert "## Evidence, reproducibility and status" not in main
    assert "author-review candidate" not in main
    assert "### B. Calls and larval records" not in main
    assert "Local larval presence, density and seasonal overlap remain unknown" in main
    assert "S22a. Earlier choruses and subsequent counts" in si
    assert "Belgian tree frog counts support that interpretation across ponds" in main
    assert "60% to 74% at one fixed setting" in main
    assert "shelter contributed a larger benefit and feeding support imposed a smaller cost" in main
    assert "647 canonical structures versus 712" not in main.split("## Introduction",1)[0]
    assert "Supplementary Methods S20 and S22" in main and "S20, S22" in main
    assert "S21" in main and "Supplementary Methods S21." in si
    for token in ["−0.216", "−0.085", "+0.053", "+0.051", "794 (3.97%)",
                  "2.705", "2.754", "124", "0.1163", "0.1864"]:
        assert token in main, token
    scientific = main.split("## Evidence, reproducibility and status",1)[0]
    assert "29/30" not in scientific and "29/59" not in scientific
    assert "φ=+0.262" not in scientific
    assert "Observed egg deposition" not in scientific
    assert all(f"Supplementary Methods S{i}." in si for i in range(1,23))
    assert "## Supplementary Methods S22. Auxiliary biological premise" in si
    assert "Garretson, A." in refs and "Zurell, D." in refs
    required_literature = [
        ("Caldwell, J. P.", "10.1007/BF00346253"),
        ("Wilbur, H. M., & Fauth", "10.1086/285038"),
        ("Klecka, J.", "10.1007/s00442-014-3007-6"),
        ("McCoy, M. W.", "10.1111/ele.12005"),
        ("Baker, R. S.", "10.1111/1365-2656.70083"),
        ("Urushihara, R.", "10.1111/fwb.70223"),
        ("Kass, J. M.", "10.1111/2041-210X.13628"),
        ("Phillips, S. J.", "10.1111/ecog.03049"),
        ("Michel, M. J.", "10.1093/beheco/arp005"),
        ("Warkentin, K. M.", "10.1006/anbe.2000.1508"),
        ("Warkentin, K. M.", "10.1016/j.anbehav.2004.09.019"),
        ("Willink, B.", "10.1007/s10682-013-9661-z"),
    ]
    for author, doi in required_literature:
        assert author in refs and doi in refs, (author,doi)
    ref_block = refs.split("Alford, R. A.", 1)[1].split(
        "## G7 natural-history accounts", 1)[0]
    # Count the 44 bibliography paragraphs, not journal footnotes.
    all_refs = "Alford, R. A." + ref_block
    entries = [p for p in all_refs.strip().split("\n\n") if p.strip()]
    assert len(entries) == 44, (len(entries), "Reference registry mismatch")
    bib_keys = re.findall(r"@\w+\{([^,]+),", BIB.read_text(encoding="utf-8"))
    assert len(bib_keys) == len(set(bib_keys)) == 44
    assert NOVELTY.is_file() and TIMING_AUDIT.is_file()
    assert all(token in main for token in ("16.3 percentage points", "7.1 points", "9.0–53.5 points", "15 of 17", "Michel & Adams, 2009"))
    assert "their break-even thresholds are not used in this manuscript" in si
    assert (PREP / "CLAIM_EVIDENCE_REVIEWER_CHECKLIST_20261109.md").is_file()
    assert (PREP / "DATA_CODE_DOI_ARCHIVE_PREFLIGHT_20261109.md").is_file()
    assert all(s in main for s in ("Warfe & Barmuta, 2004", "McCoy et al., 2012", "Urushihara & Takatsu, 2026"))
    assert "Wilbur & Fauth, 1990" in main
    assert "Klecka & Boukal (2014)" in main
    assert "Baker et al., 2025" in main
    assert f"{mw:,} words" in TITLE.read_text(encoding="utf-8")
    assert f"{aw} words" in TITLE.read_text(encoding="utf-8")
    assert "**References:** 45" in TITLE.read_text(encoding="utf-8")
    # Current primary numerical source audit, independent of historical values.
    import csv
    source = ROOT / "research/results/enmeval_lq_cbi_20261228"
    with (source / "formal_effects.csv").open() as f:
        rows = list(csv.DictReader(f))
    raw = {x["term"]: x for x in rows if x["background"]=="uniform" and x["model"]=="raw"}
    expected = {"O:S":(-.216,-.286,-.146), "O:V":(-.085,-.121,-.046), "S:V":(.053,.003,.101), "O:S:V":(.051,.013,.089), "SV-OV":(.138,.072,.200)}
    for key, vals in expected.items():
        assert tuple(round(float(raw[key][x]),3) for x in ("beta","lo","hi"))==vals
    with (source / "geographic_prediction_slopes.csv").open() as f:
        slopes = {x["guild"]:x for x in csv.DictReader(f) if x["vegetation"]=="positive_minus_zero"}
    assert tuple(round(float(slopes["Odonata"][x]),3) for x in ("slope","lo","hi"))==(-.261,-.374,-.143)
    assert tuple(round(float(slopes["Caudata"][x]),3) for x in ("slope","lo","hi"))==(.163,.009,.312)
    for interval in ("+13.28 pp [+8.59, +17.97]", "+10.94 pp [+6.25, +16.02]", "+9.38 pp [+5.47, +13.28]", "+2.34 pp [+0.78, +4.30]"):
        assert interval in si
    return main, si, refs, aw, mw

def insert_main_figures(docx_path: Path, figures: list[Path]) -> None:
    """Keep each figure with its legend in the standalone author-review Word file."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor
    from PIL import Image

    doc = Document(docx_path)
    doc.core_properties.title = doc.paragraphs[0].text
    for style in doc.styles:
        if style.style_id in {"Heading1", "Heading2", "Heading3"}:
            style.font.color.rgb = RGBColor.from_string("202326")
    section = doc.sections[0]
    if section.page_width is None:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
    width_inches = (section.page_width - section.left_margin - section.right_margin) / Inches(1)
    for p in doc.paragraphs:
        if p.text == "Figure legends" or p.text.startswith("Data and code availability"):
            p.paragraph_format.page_break_before = True
    for index, path in enumerate(figures, 1):
        legend = next(p for p in doc.paragraphs if p.text.startswith(f"Figure {index} |"))
        p = legend.insert_paragraph_before()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        if index > 1:
            p.paragraph_format.page_break_before = True
        with Image.open(path) as img:
            ratio = img.width / img.height
        p.add_run().add_picture(str(path), width=Inches(min(width_inches, 5.65 * ratio)))
        legend.paragraph_format.line_spacing = 1.2
        legend.paragraph_format.keep_together = True
    doc.save(docx_path)


def build():
    main, si, refs, aw, mw = verify()
    OUT.mkdir(parents=True, exist_ok=True)
    # The S4/S5 evidence-to-assumption table cites the full source-verified
    # registry. Retain these cited papers in the manuscript reference list;
    # the separate USGS G18 dataset citation is appended by make_main.
    review_main = make_main(
        re.sub(r"(?m)^\*\*C \(observation\) → D \(mechanism\) author-review candidate[^\n]*\n+",
               "",main),refs)
    final_reference_text = review_main.split("\n## References\n\n",1)[1]
    assert len([r for r in final_reference_text.strip().split("\n\n") if r.strip()]) == 45
    supplementary_sources = [
        "g6_observation_context_20261106/G6_field_mechanism_context_diagnostic.png",
        "g7_trait_composition_20261106/G7_trait_composition_bridge.png",
        "p1_vegetation_benefit_20261106/P1_vegetation_benefit_decomposition.png",
        "g8_27rate_paired_20261107/audited/G8_27rate_pattern_vs_population.png",
    ]
    review_links = {
        MAIN.name: "Letter_CD_MAIN_AUTHOR_REVIEW.md",
        "figures/Figure1_Primary_Acoustic_Interactions.png": "figures/Figure1_Primary_Acoustic_Interactions.png",
        "figures/Figure2_InteractionSignature_VsFrogAbundance.png": "provenance/Figure2_D_VegetationMechanism_ORIGINAL.png",
        "figures/Figure4_GenuineFinitePopulation_R4.png": "figures/Supplementary_Figure_S5_R4_ORIGINAL.png",
    }
    for index, source in enumerate(supplementary_sources, start=1):
        destination = OUT / "figures" / f"Supplementary_Figure_S{index}.png"
        destination.parent.mkdir(exist_ok=True)
        original = ROOT / "research/results" / source
        shutil.copyfile(original, destination)
        assert sha(original) == sha(destination)
        review_links[f"../research/results/{source}"] = f"figures/{destination.name}"
    datasets = {
        "species_predator_correlations_20261111": [
            (name, f"tables/{name}") for name in ("breeding_traits_44.csv", "timing_matched_pairs.csv",
                "timing_trait_contrasts.csv", "shared_site_year_pairs.csv", "shared_site_year_summary.csv")
        ],
        "reverse_pulse_20261111": [
            ("figure_s12.png", "figures/Supplementary_Figure_S12.png"),
            *((name, f"tables/reverse_pulse_{name}") for name in
              ("calendar_summary.csv", "overlap_summary.csv", "pairs.csv.gz")),
        ],
        "joint_density_history_20261111": [
            ("figure_s11.png", "figures/Supplementary_Figure_S11.png"),
            *((name, f"tables/carryover_{name}") for name in (
                "high_minus_low_odonate.csv", "interaction_by_vegetation.csv",
                "interaction_summary.csv", "annual_account_by_draw.csv.gz")),
        ],
        "forest_use_wetland_species_20261111": [
            ("figure_s10.png", "figures/Supplementary_Figure_S10.png"),
            ("forest_traits_44_species.csv", "tables/Table_S10a_species_habitat.csv"),
            ("forest_traits_44_results.csv", "tables/Table_S10b_habitat_trends.csv"),
            ("species.csv", "tables/species_wetland_intervals.csv"),
        ],
        "annual_nlcd_wetlands_20261111": [("figure_s9.png", "figures/Supplementary_Figure_S9.png"), ("coefficients.csv", "tables/annual_nlcd_wetland_coefficients.csv")],
        "sdm_flooded_omission_20261111": [("coefficients.csv", "tables/sdm_flooded_omission.csv"), ("uniform_auc_by_fold.csv", "tables/uniform_auc_by_fold.csv")],
        "call_to_offspring_20261111": [
            (name, f"tables/{name}") for name in ('inbo_adjusted.csv', 'inbo_newt_interaction.csv', 'inbo_summary.csv', 'usgs_species_summary.csv', 'usgs_summary.csv')
        ],
        "naamp_species_sensitivity_20261109": [
            ("figS6_species.png", "figures/Supplementary_Figure_S6.png"),
            *[(name, f"tables/{name}") for name in ("interaction_results.csv", "species_support.csv", "detected_route_sensitivity.csv")],
        ],
        "public_larval_overlap_20261109": [
            (name, f"tables/{name}") for name in ("reviewed_paired_vouchers.csv", "usgs_brookshire_crosswalk.csv")
        ],
        "frog_arrival_20261109": [
            ("arrival_comparison.png", "figures/Supplementary_Figure_S8.png"),
            *[(name, f"tables/frog_arrival_{name}") for name in ("summary.csv", "paired_change_from_baseline.csv", "validation.json")],
        ],
        "naamp_shared_site_pair_20261109": [
            ("shared_sites_and_season.png", "figures/Supplementary_Figure_S7.png"),
            *[(name, f"tables/{name}") for name in ("monthly.csv", "timing.csv", "paired_coefficients.csv")],
        ],
    }
    for dataset, assets in datasets.items():
        for name, relative in assets:
            original = ROOT / "research/results" / dataset / name
            destination = OUT / relative
            destination.parent.mkdir(exist_ok=True)
            shutil.copyfile(original, destination)
            assert sha(original) == sha(destination)
            review_links[f"../research/results/{dataset}/{name}"] = relative
    for original_link, package_link in review_links.items():
        assert f"({original_link})" in si
        si = si.replace(f"({original_link})", f"({package_link})")
    packaged_targets = set(review_links.values())
    def resolve_extra_link(match: re.Match) -> str:
        label, target = match.groups()
        parts = urlsplit(target)
        if parts.scheme or target.startswith("#") or parts.path in packaged_targets:
            return match.group()
        evidence = (SI.parent / unquote(parts.path)).resolve()
        assert evidence.is_relative_to(ROOT) and evidence.exists(), target
        url = ARCHIVE_URL + quote(evidence.relative_to(ROOT).as_posix(), safe="/")
        if parts.fragment:
            url += "#" + parts.fragment
        return f"{label}({url})"
    si = MARKDOWN_LINK.sub(resolve_extra_link, si)
    prose = {
        "Letter_CD_MAIN_AUTHOR_REVIEW.md":review_main,
        "Letter_CD_SI_S1_S22_AUTHOR_REVIEW.md":si,
        "Letter_CD_COVER_AUTHOR_REVIEW.md":COVER.read_text(encoding="utf-8"),
        "TITLE_PAGE_CD_AUTHOR_REVIEW.md":TITLE.read_text(encoding="utf-8"),
    }
    for file, contents in prose.items():
        (OUT/file).write_text(contents, encoding="utf-8")
        docx_path = OUT / Path(file).with_suffix(".docx").name
        if file == "Letter_CD_SI_S1_S22_AUTHOR_REVIEW.md":
            build_supplement_word(SI, ROOT, docx_path)
        else:
            to_docx(OUT / file, docx_path, parse_latex=file == "Letter_CD_MAIN_AUTHOR_REVIEW.md")
    for file in ADMIN:
        shutil.copyfile(file, OUT/file.name)
    shutil.copyfile(NOVELTY, OUT / "PRIMARY_LITERATURE_NOVELTY_AUDIT_20261109.md")
    shutil.copyfile(TIMING_AUDIT, OUT / TIMING_AUDIT.name)
    shutil.copyfile(BIB, OUT / "VERIFIED_REFERENCES_20261109.bib")

    figs=OUT/"figures"
    figs.mkdir(parents=True,exist_ok=True)
    (figs/"Figure1_C_ContinentalAcousticAssociations_ORIGINAL.png").unlink(missing_ok=True)
    originalC=SRCFIG/"Figure1_Primary_Acoustic_Interactions.png"
    originalD=SRCFIG/"Figure2_InteractionSignature_VsFrogAbundance.png"
    originalR4=SRCFIG/"Figure4_GenuineFinitePopulation_R4.png"
    shutil.copyfile(originalC,figs/"Figure1_Primary_Acoustic_Interactions.png")
    provenance = OUT / "provenance"
    provenance.mkdir(exist_ok=True)
    archived_figure2 = provenance / "Figure2_D_VegetationMechanism_ORIGINAL.png"
    shutil.copyfile(originalD, archived_figure2)
    (figs / archived_figure2.name).unlink(missing_ok=True)
    shutil.copyfile(originalR4,figs/"Supplementary_Figure_S5_R4_ORIGINAL.png")

    # Copy the canonical, source-checked figures used in this revision. The
    # plotting scripts remain available for numerical/visual replay. The exact
    # publication image bytes are identical between the repository and Word.
    for name in ("Figure2_VegetationAndPredatorHazards_EDITORIAL.png",
                 "Figure3_D_RateAndDevelopment_EDITORIAL.png"):
        shutil.copyfile(SRCFIG/name, figs/name)
        assert sha(SRCFIG/name)==sha(figs/name)
    plots = [figs / "Figure1_Primary_Acoustic_Interactions.png",
             figs / "Figure2_VegetationAndPredatorHazards_EDITORIAL.png",
             figs / "Figure3_D_RateAndDevelopment_EDITORIAL.png"]
    insert_main_figures(OUT / "Letter_CD_MAIN_AUTHOR_REVIEW.docx", plots)
    for figure_link in re.findall(r"\]\((figures/[^)]+\.png)\)", si):
        assert (OUT / figure_link).is_file(), figure_link
    assert len(list(figs.glob("Figure*.png")))==3
    assert sha(originalC)==sha(figs/"Figure1_Primary_Acoustic_Interactions.png")
    assert sha(originalD)==sha(archived_figure2)
    assert sha(originalR4)==sha(figs/"Supplementary_Figure_S5_R4_ORIGINAL.png")

    (OUT/"README_NOT_SUBMITTED.txt").write_text(
        "C = continental adult frog calling associations (not tadpole birth).\n"
        "D = hypothetical food-web mechanisms and within-model population effects.\n"
        "Independent follow-up count and detection results appear in the main text "
        "with species and site comparisons in S22a.\n"
        "Calling is NOT hatching, counted new tadpoles, recruitment or larval survival. "
        "No observed same-year trophic causality claimed.\n"
        "Mohonk 29/30 and 29/59 and INBO phi=0.262 not original-source verified. "
        "R4 and R5 remain in SI.\n"
        "Awaiting all coauthors' explicit approval, permissions and actual project DOI. "
        "Never treated as journal submission.\n",
        encoding="utf-8")
    files=[MAIN,SI,REFS,BIB,NOVELTY,TIMING_AUDIT,COVER,TITLE]+ADMIN
    receipt={
        "status":"CD_MACRO_MECHANISM_AUTHOR_REVIEW_ONLY",
        "abstract_words":aw,"scientific_main_words":mw,
        "supplementary_figures":len(list(figs.glob("Supplementary_Figure_S*.png"))),"main_figures":3,"SI_sections":22,
        "literature_registry_entries":44,
        "main_manuscript_references_including_USGS_builder":45,
        "research_audit_only_reference_entries":0,
        "primary_literature_audit_included":True,
        "developmental_timing_primary_literature_audit_included":True,
        "figure3_compatibility_intervals_from_S8":True,
        "primary_figure_1_and_archived_figure_2_match_source":True,
        "main_figures_embedded_in_word":3,
        "original_R4_supplementary_figure_bytes_unchanged":True,
        "field_followup_reported_in_main_and_S22a":True,
        "tadpole_birth_directly_observed_from_calls":False,
        "inbo_phi_0262_source_verified":False,
        "mohonk_29_30_29_59_source_verified":False,
        "mechanism_identified_in_field":False,
        "original_scientific_simulations_rerun":0,
        "coauthor_approval":False,"project_archive_doi_verified":False,
        "journal_submitted":False,
        "source_sha256":{str(f.relative_to(ROOT)):sha(f) for f in files},
        "bundle_sha256":{str(f.relative_to(OUT)):sha(f) for f in OUT.rglob("*") if f.is_file() and f.name not in {"CD_AUTHOR_REVIEW_SOURCE_QA.json", "ORIGINAL_44_CLAIM_QA.json"}},
    }
    (OUT/"CD_AUTHOR_REVIEW_SOURCE_QA.json").write_text(
        json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CD_AUTHOR_REVIEW_PACKAGE_PASS",json.dumps({
        "main_words":mw,"abstract_words":aw,"main_figures":3,
        "SI_sections":22,"original_simulations_rerun":0,"not_submitted":True
    }))

if __name__ == "__main__":
    build()
