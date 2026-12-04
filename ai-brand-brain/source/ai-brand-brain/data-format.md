# Current answer format (schema 2)

`brand-data.json` is the single saved answer authority. It stores only actual answers and decisions. `field-map.json` still tracks every workbook field. An omitted key means unanswered, never skipped or deleted from the book. The helper reads old schema-1 profiles too; do not mix both shapes in one file.

## Shape

Keep these root fields: schema_version (2), method_version, book_version, brand_id, name, version, updated_at, primary_home, entities, answers, proposed, needs_confirmation, not_applicable, skipped, evidence, default_evidence, evidence_for, categories, section_reviews, optional_decisions and events. Preserve import_audit and final_review when present and valid. Preserve runtime_edition when present.

- `entities` lists each repeated audience, offer, freebie and partner ID under the groups audience, offers, freebies and partners. Every original field for every entity remains tracked through the map, even when it has no answer yet. Do not drop an entity when it is retired.
- `answers` maps field keys to buyer-confirmed text. A single/default field key is F001; repeated keys are F020/audience-1 or F082/offer-1. Do not use `/default` suffixes. Use the same IDs everywhere.
- `proposed`, `needs_confirmation` and `not_applicable` are separate maps using the same keys. Not applicable values are the buyer's specific reasons. A key appears in exactly one status map. `skipped` is a list of declined OPTIONAL field keys only. The `unanswered` map is usually empty; use it only to retain the evidence of an explicitly cleared answer.
- `evidence` defines short source IDs, each with source (plain-language origin/confirmation) and confirmed_at (date/time, or null if unconfirmed). `default_evidence` identifies the evidence used for most answers. `evidence_for` overrides that evidence ID for individual keys, especially later updates. Confirmed answers need a real source and confirmation date. Do not replace earlier provenance with the latest edit's source.
- Field categories come from the field map. `categories` is only for a genuine exception; never turn a goal, plan or writing sample into an achieved fact.
- `section_reviews` and `optional_decisions` record actual buyer reviews and choices. They are not business facts. `final_review` is valid only for the current answer version after the completion gates pass. Any lasting edit invalidates it.

## Version fields: write once

Increment root `version` once per saved checkpoint, set root `updated_at` to that save time, and keep root `primary_home`. F147 is generated as `v` + version, F148 from primary_home, and F149 from the updated_at date. **Do not put F147/F148/F149 in any answer/status map.** Runtime references and workbook exports derive them from these root values. This avoids three duplicate metadata records drifting apart.

## Newlines

Actual line breaks in an answer are represented once as `\n` in JSON syntax. After JSON decoding they must be real line breaks. Never store `\\n` unless the buyer literally wants a backslash followed by n. Preserve real writing samples, links, punctuation and paragraph breaks exactly.

## Native update transaction

Load the platform's built-in skill updater before preparing an installed change. Read the current complete canonical file. Change only the requested keys, provenance and review state. Keep every unrelated answer/entity. Save the entire valid SMALL canonical file, not fragments or an illustrative code block. In the standard edition, update domain references and index/progress at the root version; domain files contain all relevant confirmed answers, not just the last change.

Before committing, compare old and new answer-key sets: every removed key needs the buyer's explicit removal or a deliberate status change. Reopen the persisted resources and check actual decoded values and version. If the updater is unavailable, deliver a complete replacement package and say it needs installing. Never substitute an empty or shortened file for a failed save.

## Complete-book import

Read every section of the supplied book before saving. If retrieval is partial, retrieve the remaining content first. Map all clear answers throughout it; later sections stay answered while reviews happen in order. Preserve all repeated blocks, samples, source material and exact links. Unchanged prompts/teaching examples are not answers.

Keep `import_audit` with exact keys `source` (filename), `source_answer_keys` (all actual source-answer field/entity keys, excluding the three generated metadata fields), `excluded` (key-to-reason map for source answers deliberately not adopted) and `removed_after_import` (key-to-reason map for later explicit removals). Every inventoried source answer must remain present in an answer/status map unless a reasoned exception is recorded. This audit must match the actual supplied book and saved maps; do not invent a target count. `source_answer_count` is optional and only a deterministic helper should add it as the list length. Native AI-only saves should omit it entirely; the inventory list itself is authoritative. Never manually guess or copy an old count. If the buyer explicitly verifies their completed book, its clear filled answers may be confirmed with that evidence. Unanswered fields remain implicit through the field map. Ordered section reviews are separate; they must not erase later answers.

Reconcile the entire source before claiming the import succeeded. A partial result, lost later section, truncated sample or “keep the remaining fields” placeholder is an incomplete import. Resume the review at the earliest unreviewed main section.

The root book_version identifies the approved TEMPLATE/field map (2026-11-28), not the buyer’s filled-book answer version. Copy book_version, schema_version, method_version and brand_id from the installed profile unchanged during imports/answer edits. A source document labelled v5 is an old answer checkpoint; it must never overwrite book_version or method_version. Use root version for the new saved answer checkpoint and derive F147/F148/F149 from its metadata.

## Exact review and optional-choice objects

Use these shapes, not prose status strings or newly invented section labels:

```json
{
  "section_reviews": {
    "Brand Snapshot": {"at": "2026-11-28T18:00:00-05:00"}
  },
  "optional_decisions": {
    "Brand Awareness": {"choice": "include", "at": "2026-11-28T18:00:00-05:00"}
  },
  "final_review": null
}
```

The dates above illustrate syntax only; use the actual approval time. `at` is the required timestamp key. Only explicitly approved main sections enter section_reviews. Optional keys are exact `section` values from optional fields in field-map.json, including mixed main/optional sections: use `Brand Awareness`, not `Brand Awareness (What You Never Want To Be Known For)`, and `Key Offers & Details`, not `Current Price & Currency`. The decision applies only to optional fields within that section. Never write a bare `"included"` string. One optional section may cover several fields or repeated entities; keep all supplied answers.

Before final review, final_review may be absent or null; neither approves anything. After explicit final approval, store exactly `{ "version": <new saved answer version>, "at": "<actual approval timestamp>" }`. Any later lasting edit removes it or sets it null. Final approval cannot precede complete ordered main reviews and all optional choices. Use the exact optional registry in interview.md. The helper rejects malformed review objects, unknown section names, premature final flags and invalid choices instead of producing a misleading finished book.
