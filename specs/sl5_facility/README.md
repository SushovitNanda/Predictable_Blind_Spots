# sl5_facility: specification 1 (Stage 1)

**Status: FROZEN on 4 Dec 2026.** Hashes are in `prereg/FROZEN_sl5_facility.json`. Do not edit
these files; any change is a deviation and must be reported.

**Provenance** (needed for the report's LLM usage statement):
- Claude (Anthropic) wrote a first scaffold so that the pipeline could be tested end to end.
- The author then revised the facility text, the paraphrase and all 30 controls in two passes,
  working from the SL5 standard v0.1, RAND RR-A2849-1, NIST SP 800-53 Rev. 5 and documented
  incident patterns, and filled and verified all tags.
- Claude reviewed each pass for calibration and consistency, and ran the pilots.
- Difficulty was calibrated on all six observers pooled, never per family.

Pilot history is in `results/pilot/`:
- pass 1, then rewrite 1;
- pass 2, then rewrite 2 and match-rule edits, checked by re-matching (`pass2_rules`);
- pass 3, a confirmation run on the frozen text.

## Files

- `base_spec.md`: original-wording template with one `{{Cxx}}` placeholder per control.
- `base_spec_paraphrase.md`: the paraphrase template. Sections are reordered and components
  renamed: red zone → restricted zone, black zone → corporate zone, enclave hall → vault room,
  weight store → parameter repository, one-way link → outbound transfer channel, and so on.
- `controls.yaml`: the 30 controls. Each has both states in both wordings, plus tags and a match
  rule.
- `variants/`: X1, X2, Y1 and Y2, plus `truth.csv`. Built by `scripts/build_specs.py`; do not edit
  by hand.
