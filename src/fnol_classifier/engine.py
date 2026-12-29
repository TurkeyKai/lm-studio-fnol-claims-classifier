"""Zero-dependency FNOL Shorthand Claim Classifier into P&C Reserving Lines + Local LM Studio."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple


VALID_LINES = ("AUTO_BI", "AUTO_PD", "PROP_WATER", "PROP_FIRE", "COMM_LIAB")


@dataclass(frozen=True)
class FNOLNote:
    claim_id: str
    shorthand_note: str
    reported_estimate: float = 0.0


@dataclass(frozen=True)
class FNOLClassification:
    claim_id: str
    reserving_line: str
    severity_band: str  # "ATTRITIONAL", "LARGE", "CATASTROPHIC"
    suggested_initial_reserve: float
    mode: str
    rationale: str


LINE_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "AUTO_BI": ("whiplash", "injury", "er ", "ambulance", "bodily", "hospital", "pedestrian", "concussion"),
    "AUTO_PD": ("rear-end", "bumper", "fender", "windshield", "collision", "towed", "hail dent", "vehicle"),
    "PROP_WATER": ("burst pipe", "water", "flood", "basement", "sewer", "leak", "roof leak"),
    "PROP_FIRE": ("fire", "smoke", "arson", "kitchen blaze", "burnt", "flame"),
    "COMM_LIAB": ("slip and fall", "customer", "premises", "product liability", "contractor", "lawsuit"),
}

BASE_RESERVES: Dict[str, float] = {
    "AUTO_BI": 28_000.0,
    "AUTO_PD": 6_500.0,
    "PROP_WATER": 18_000.0,
    "PROP_FIRE": 65_000.0,
    "COMM_LIAB": 42_000.0,
}


def _deterministic_classify(note: FNOLNote) -> Tuple[str, str]:
    low = note.shorthand_note.lower()
    best_line = "AUTO_PD"
    best_hits = -1
    for line, kws in LINE_KEYWORDS.items():
        hits = sum(1 for kw in kws if kw in low)
        if hits > best_hits:
            best_hits = hits
            best_line = line
    rationale = f"Lexicon matched reserving bucket {best_line} ({max(0, best_hits)} domain cue hits)."
    return best_line, rationale


def classify_fnol_note(
    note: FNOLNote,
    use_lm_studio: bool = False,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 8.0,
) -> FNOLClassification:
    """Classify messy FNOL note into a closed-set P&C reserving line via LM Studio or offline fallback."""
    if not note.shorthand_note.strip():
        raise ValueError("shorthand_note must be non-empty")

    line, rationale = _deterministic_classify(note)
    mode = "offline_fallback"

    if use_lm_studio:
        prompt = (
            f"Classify this insurance FNOL note into EXACTLY ONE of {list(VALID_LINES)}. "
            f"Reply with JSON {{\"line\": \"...\", \"rationale\": \"...\"}} only.\nNote: {note.shorthand_note}"
        )
        payload = json.dumps(
            {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.0, "max_tokens": 120}
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                raw = data["choices"][0]["message"]["content"].strip()
                parsed = json.loads(raw)
                cand = str(parsed.get("line", "")).upper().strip()
                if cand in VALID_LINES:
                    line = cand
                    rationale = str(parsed.get("rationale", "Classified via local LM Studio")).strip() or "Classified via local LM Studio"
                    mode = "lm_studio_live"
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
            pass

    reserve = max(note.reported_estimate, BASE_RESERVES[line])
    if reserve >= 50_000.0:
        sev = "CATASTROPHIC"
    elif reserve >= 20_000.0:
        sev = "LARGE"
    else:
        sev = "ATTRITIONAL"

    return FNOLClassification(
        claim_id=note.claim_id,
        reserving_line=line,
        severity_band=sev,
        suggested_initial_reserve=reserve,
        mode=mode,
        rationale=rationale,
    )


def classify_fnol_batch(
    notes: Sequence[FNOLNote],
    use_lm_studio: bool = False,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
) -> List[FNOLClassification]:
    if not notes:
        raise ValueError("notes must be non-empty")
    return [classify_fnol_note(n, use_lm_studio=use_lm_studio, base_url=base_url, model=model) for n in notes]


def demo_fnol_batch() -> List[FNOLNote]:
    return [
        FNOLNote("FNOL-01", "IV rear-ended CV at Bloor St, bumper cracked, no injury, towed to shop", 4_800.0),
        FNOLNote("FNOL-02", "Clmt pedestrian struck in crosswalk, ambulance to ER, suspected concussion and bodily injury", 35_000.0),
        FNOLNote("FNOL-03", "Frozen burst pipe in unfinished basement, heavy water damage to drywall and furnace", 22_000.0),
        FNOLNote("FNOL-04", "Kitchen blaze spread to attic rafters, heavy smoke damage, fire dept responded", 85_000.0),
        FNOLNote("FNOL-05", "Customer slip and fall on icy retail store premises, retained lawyer for lawsuit", 48_000.0),
    ]
