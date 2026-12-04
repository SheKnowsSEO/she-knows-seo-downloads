# Save checkpoints and export the book

`brand-data.json` is the source of truth. Read `data-format.md`: current storage is compact schema 2; the helper expands it to the full tracked record set internally and still accepts old schema-1 data. The domain Markdown files and completed book are generated from it. `field-map.json` links every answer to the approved book. Keep the book prompts/examples outside confirmed business references. Use the helper when code execution exists; it is local-only, standard-library Python and makes no network calls. The host still owns installing/saving a skill.

## Data and helper

Each logical record has a field ID, entity ID, status, category, value, source and confirmation date. Schema 2 stores answers and provenance once, with implicit unanswered coverage; do not recreate the old verbose record array for a native save. Single fields use entity `default`; repeatable audience, offers, freebies and partners use stable IDs such as `offer-1`. Create every field for each repeated entity, even if some are unanswered. Do not use a display name as the permanent ID. Preserve brand ID when transferring a brand; keep different businesses in separate personal copies.

Use a writable working copy of the skill, not an assumed writable installed directory. Commands below are relative to its folder. If the host has no terminal, edit the same files through its supported tools and perform the equivalent checks.

```sh
python brand_brain.py check
```

This returns the current answer version, hash and progress. Prepare a JSON patch with `base_version`, `base_hash`, `brand_id` and `changes`. For example, after the buyer directly confirms their name:

```json
{
  "base_version": 0,
  "brand_id": "brand-001",
  "changes": [
    {"field_id": "F001", "entity_id": "default", "status": "confirmed", "value": "The buyer's actual business name", "source": "Directly confirmed by the buyer in this conversation"}
  ]
}
```

The example above is a schema illustration, not a saved answer. Include the actual current `base_hash` from `check` for concurrency protection. Leave inferred/retrieved answers `proposed` until verified. The confirmation flag below is only appropriate when the user explicitly confirmed those changes; it is not a substitute for their answer.

```sh
python brand_brain.py apply --patch changes.json --out working-copy --confirmed-by-user --preview
python brand_brain.py apply --patch changes.json --out working-copy --confirmed-by-user
```

`working-copy` receives the updated data and generated references. Merge these files into the full working skill without dropping the method, field map, scripts or source book. Retiring an offer means changing its F082 status to `retired`; a complete deletion uses `delete_entities: [{"group":"offers","entity_id":"offer-1"}]`. Generated metadata updates version/date; it does not imply every business detail was rechecked. The helper rejects stale versions, duplicate keys, unknown fields and attempts to confirm without the flag. Keep source evidence in plain language without credentials or unrelated personal information.

If a canonical data file was intentionally edited through host tools, validate it and regenerate references:

```sh
python brand_brain.py --profile working-copy/brand-data.json check
python brand_brain.py --profile working-copy/brand-data.json sync --out working-copy
```

## Manual book import

```sh
python brand_brain.py import-book --input completed-book.docx --out proposed-import.json
```

The helper maps the approved 193-table template or its own tagged completed exports, excludes unchanged template prompts and produces candidates only. It preserves full writing sample text. If the user duplicated/rearranged fields or has an older book, read and map their sections semantically instead of guessing positions. PDF imports use the host’s text/document tools. Review mixed template/example text, contradictions and dates with the buyer. Map clearly answered, explicitly verified user material into confirmed records; get approval for your interpretation or external research. Do not force the buyer to retype existing answers.

## Persist the installed copy

Use the platform’s real edit/save capability. The standard edition updates `brand-data.json`, `brand-index.md`, all seven domain files and `progress.md` together. Preserve the other skill files. Read the saved files back from the installed editor or supported skill tool. Check the answer version and a changed value. In Claude, a generated `.skill` download is not proof of an update: use the skill edit route and the **Update** action where offered. If this action needs the buyer’s click, say the new files are prepared and ask them to click it. Do not claim saved until observed.

Verify reuse in a fresh chat when practical: invoke this personal skill and ask for the current offer/style value without supplying the new value in the verification prompt. If the host cannot open a new chat, give that short verification prompt and mark fresh-chat reuse as unverified. Never treat this check as permission to message other people.

If installed editing fails, keep a complete current replacement package and the editable checkpoint. Explain that the current chat can use it, but another chat/account may still have the old version until installed. Stop after one concrete repair attempt; do not loop blindly or claim automatic synchronisation.

## Buyer-owned exports

```sh
python brand_brain.py --profile working-copy/brand-data.json export --out my-brand-brain --pdf
```

This creates a DOCX by filling the actual approved book’s answer cells, plus Markdown, HTML, JSON, reference files, `.skill` and ZIP installation copies and an export manifest. Repeated audience/offer/freebie/partner blocks are cloned in the original layout. Unknown answers say “To confirm”, skipped fields say so, and unused template examples are removed from answer cells. Authored written guidance remains in the book unless explicitly personalised; only adopted/confirmed policy answers enter runtime references. The method and data have different versions; all answer exports share the same answer version/date.

The helper can create a PDF when LibreOffice is available. Otherwise it keeps the generated DOCX/HTML and reports the missing PDF capability. Use the host’s real PDF/document renderer to finish it. Do not call a Markdown/HTML file a PDF. Before delivering, reopen files, verify all expected fields, preserve long samples and repeatable records, check clickable links as requested, and inspect rendered pages for overflow, missing text, broken tables and misplaced headers. Keep the source book unchanged. Do not quietly omit content to make a PDF shorter.

The helper fills text and clickable URL fields. For buyer-supplied logos, headshots, screenshots or rich tables, keep the actual files alongside the skill and record their filenames and approved meaning in the relevant answers. Inspect those files with the host’s real tools. Use the host’s document tools to place them into the completed workbook when requested; do not claim the text helper embedded an image or reproduced a rich table. If those tools are unavailable, include the original assets with the export and explain that the book contains their references rather than embedded copies. Do not lose an asset simply because its image text could not be extracted.

If code execution and native document generation are both unavailable, provide the complete current data, references and an editable Markdown/HTML book with every field in order. Explain that the formatted DOCX/PDF is not generated on this surface, and guide the buyer to a supported file-generation surface or their word processor. This is a fallback, not a claim of full export parity.

At final approval on either route, generate and link the personalised owner ZIP and follow “Finish both routes” in platform-setup.md in the same reply. Use a fresh export directory. If PDF rendering is unavailable, deliver the owner ZIP with the editable book and explain how to save that book as PDF. If the host renders a PDF separately, include it in the owner ZIP and verify the contents before calling it included. A completed interview may retain declined optional fields and individually confirmed not-applicable reasons. Unresolved main fields prevent completion; offer a DRAFT checkpoint instead.

## Ordered review and final export

The patch accepts `approve_sections: ["Brand Snapshot"]` only after that section's main fields are resolved and every preceding main section is reviewed. It accepts `optional_decisions: [{"section":"Bios (optional)","choice":"decline"}]` for the buyer's actual choices. `include` means its optional fields must be resolved. Set `review_complete: true` only after showing and obtaining approval of the final review. Decisions and reviews require `--confirmed-by-user`; use the actual current version/hash. Main `skipped` records are rejected, and `not_applicable` needs its specific reason in `value` plus a source.

`export` without `--final` produces a DRAFT checkpoint. For a completed, approved book use:

```sh
python brand_brain.py --profile working-copy/brand-data.json export --out my-brand-brain --pdf --final
```

This command blocks incomplete or unreviewed books. Do not bypass it by changing the helper or manually labelling a draft final. Without execution, perform the same ordered audit from the field map and save the section/optional/final-review records with equivalent checks. Any uncertainty means DRAFT. Replacing or deleting an entity reopens its affected section review.

A normal chat may have working-file tools but no installed-skill writer. Identify that limitation before saying “saved for next time”. Prefer the platform's Edit with AI route when available. Some generated skill cards create a NEW copy instead of updating the original: check the destination name and leave only the intended copy active, with the buyer's approval. Do not silently accumulate competing personal copies.


Native editing writes root version, primary_home and updated_at once. F147/F148/F149 are derived from them and must not appear in schema-2 status maps. The helper rejects duplicates and derives the same values for the full book. Read back `progress.md` against the canonical records too.

Fallback files must be complete, not illustrative code blocks. Never omit later records with “keep the rest unchanged” or substitute a small progress summary for the full data and reference set. If output limits prevent a complete transfer, use real file-creation tools or split into complete named files while preserving the full canonical record set. Otherwise stop short of an import/save claim and identify exactly what is missing.


## Verbatim export transaction

Generate every filled book from the CURRENT canonical profile, not from the originally uploaded filled book or chat memory. The original blank source-book.docx supplies layout only. Print each current saved answer string verbatim, including historical sample sign-offs; do not polish, paraphrase, add alternate CTAs, synchronise examples to new preferences or combine old source wording with updates. Derive answer version/home/date from current root metadata; do not print an uploaded book’s old v5 label as the current book version. Retain all repeated entities, rules and optional answers. Reconcile EVERY rendered field against the canonical value before claiming the export complete; if verification fails, keep the result a draft and correct it. Main-section review names/order come from the field map and the exact sequence in interview.md, never a PDF writer’s outline. A generated file is not proof of correct content or original-workbook layout. State any missing editable format honestly.
