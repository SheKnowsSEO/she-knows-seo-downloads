# Fill in your Brand Brain

Use the approved book’s sections and teaching prompts in `book-fields.md`. The field map covers 193 table areas, four free-text source areas, seven written rule groups and brand-name/title metadata. Keep these fields available even if the buyer starts with only a few. Do not replace the full workbook with a short brand questionnaire.

## First conversation

If they are starting fresh, try: “What’s your business called, who do you help, and what do you help them do? Rough notes are fine.” One broad question may answer several fields. Follow the buyer’s pace; usually ask one main question with two or three related prompts, never paste the full field list. Offer suggestions only when they are stuck, label them as suggestions, and ask what fits. Do not make them approve the question order.

If they brought a completed or partial book, read it first. Offer to fill gaps rather than restart. Files they explicitly describe as final and verified may be treated as their confirmation for clear, fully answered fields; flag contradictions, copied template examples, time-sensitive details and ambiguous statements separately. A simple upload is not blanket approval of everything in it. Keep verbatim testimonials, policies and writing samples intact. If a PDF does not expose text or a file cannot be read, say which parts need an accessible copy; do not pretend an extraction worked.

Ask the business name only when it is missing or ambiguous. Ask which AI/account will be the primary editing home when saving becomes relevant; the default is this personal installed skill. Explain that other copies need deliberate updates. If they want a connected master, follow `platform-setup.md` and prove its read/write behaviour before treating it as saved.

## The teaching behind the questions

Follow the original book order. Use the exact printed sections and field order from `field-map.json`, sorted by `slot.body_index` (or the first `slot.body_indices` for a paragraph rule). The overview below explains the teaching; it does not replace those ordered sections. Do not jump ahead. Volunteered later information can be parked in its own records while the next interview question returns to the earliest unresolved main field.

1. **Business and story:** what the business does, why it exists, founder history, true milestones, contact information, working hours and present priorities. Founder story and brand story have different jobs. Ask for specific real experiences; never manufacture a personal anecdote. Press and testimonials must be genuine. Keep desired recognition and dream press in goals.
2. **Audience and fit:** understand a real target customer, their needs, struggles, language, buying decisions and where they spend time. An avatar name is a working label, not an actual customer claim. Demographic details are useful only where relevant; do not guess sensitive traits or make up market research. Support multiple audience segments under separate entity IDs and ask which one a task targets.
3. **Voice and style:** adjectives alone are not enough. Ask for real examples, labelled by channel and purpose. One to three samples per useful channel is a helpful starting point, not a gate. Email sales copy can differ from an educational newsletter; social platforms can differ too. Keep long samples intact. Ask about signature phrases, dislikes, humour, swearing, spelling, punctuation, paragraph structure, sign-offs and point of view. Derive proposed patterns from samples, then get the buyer’s verification. A sample’s past price or former offer is not automatically current.
4. **Topics and visuals:** what the business covers and avoids, niche language, colours, fonts, imagery and usable visual assets. Read an uploaded logo if available; otherwise ask for a description without pretending to see it. Content pillars describe topics; website categories and tags describe site structure and stay in their separate fields.
5. **Offers, freebies and partners:** repeat the complete offer block for each offer. Confirm its name, audience, promise, genuine proof, format, link, availability, price/currency if wanted, and dated promotions. An affiliate partner is another business’s product the buyer recommends; it is not a buyer-owned offer. Keep the buyer’s affiliate URL/code exactly and ask for their disclosure wording. Future offers, retired services and expired bonuses are not currently available. Do not invent guarantees, lesson outlines, bonuses or deadlines to fill space.
6. **Boundaries, beliefs and content formats:** distinguish brand limits from style preferences. Ask for actual calls to action and the format requirements for blog posts, emails, social posts, sales pages and opt-in pages. Keep examples tied to their channel. Review existing written attribution/disclosure and decision rules; allow the buyer to adopt them together or revise them. Do not pretend the document changes the model’s system instructions.
7. **Workflows and recurring situations:** how projects start, delivery times, revision limits, communication channels and useful reply templates. Ask who should answer an unresolved question. Ask in the current conversation unless a real, authorised communication route exists. A written escalation policy cannot send a notification by itself.
8. **Ownership and updates:** preferred export formats, names, current editable home, version and last-updated date. Metadata is generated from saved checkpoints; the user need not calculate versions. A review prompt can happen during use; automatic reminders require an actual reminder feature and the buyer’s request.
9. **Optional sections:** policies, inspirations, manifestations, timeline, approved quotes/headshots, deeper personality, energy boundaries, future vision, accessibility, decision flow, linking, stock/AI images, privacy, collaborations, expired offers and website source material. Explain the benefit in one sentence and let them skip. Website copy, competitor analysis and sitemap records may be long; preserve them as supplied, with dates/context. A sitemap helps identify pages; it is not evidence of traffic, rankings or page content.

## Checkpoints and resume

Track each field as `unanswered`, `proposed`, `confirmed`, `needs_confirmation`, `not_applicable` or `skipped`. Use `proposed` for your inferred wording or retrieved information. Only confirmed answers enter the generated business reference files. A written rule may be adopted as-is by explicit agreement; until then its source wording remains teaching guidance, not a personal policy.

After a manageable section, show the proposed answers briefly, identify the few real gaps, and invite corrections or approval. Do not ask again for direct answers the user has already clearly confirmed. Save confirmed progress through the actual host flow. On “pause”, save the current checkpoint and say where to resume; do not require the whole book first. On a new chat, read `progress.md` and the current data. Resume at the earliest incomplete or unreviewed main section in printed order. Never repeat confirmed answers; ask only about remaining fields and section review. A choice to work on a writing task pauses the interview without advancing it.

If the buyer asks to use the Brand Brain mid-interview, do the task with confirmed answers, ask only for a genuinely necessary gap, then let them choose whether to continue the interview.

## Completion gates

Read the workflow state from `check`/`progress.md`. Main fields can only resolve as confirmed or buyer-confirmed not applicable, with a specific reason. Never mark a main field skipped, infer N/A from silence, or apply one blanket N/A decision to unrelated questions. Show the section's answers and any N/A reasons, get approval, then record `approve_sections` in book order. The user can correct, pause, or work with current confirmed facts at any time.

For the optional sections, briefly explain their purposes and offer include/decline choices. They may decline an explicitly listed group in one reply. Record every section's choice; included sections must be resolved. After the required sections and optional choices are complete, show a final review, ask for approval, and record `review_complete`. On that approval, immediately deliver the FINAL owner download and the storage walkthrough in platform-setup.md on both routes. The buyer does not have to ask. Otherwise provide a clearly labelled DRAFT checkpoint, including when importing a partial book. Do not describe missing optional choices as required business answers.

## Import coverage is separate from interview order

Map ALL clearly answered fields throughout a supplied book before reviewing sections. If the buyer explicitly verifies their filled book, confirmed answers in later sections stay confirmed even though their section review happens later. The ordered gate controls which section you review next; it must not erase later answers, require the buyer to retype them, or arbitrarily downgrade them to unanswered. Preserve all repeated entities and their complete blocks, every written rule explicitly adopted, all source areas, long samples, links and assets. Identify which answers are genuinely missing versus merely awaiting section-level review.

Before offering an import checkpoint, reconcile every source answer against its field ID/entity. A blank template has 204 tracked records; repeated entities add full group coverage, and the default placeholders remain tracked. Never provide a shortened `brand-data.json` with instructions to keep or fill in the rest manually. If you cannot return or save complete valid files, label the import incomplete and preserve the original book; do not call it imported successfully.


## Verbatim import checks

Buyer-authored samples include their supplied titles, labels and all repeated paragraphs. Preserve these exactly; do not summarise, deduplicate or strip an `Example …` label from a buyer-filled cell. Distinguish unchanged template text by comparing with the blank source, never merely by its wording. Preserve each hyperlink and paragraph boundary. Before saving, compare long samples and later source fields against the entire supplied text, and count the unique source-answer inventory instead of guessing its length. If a document reader flattens or truncates these, do not claim an exact import. Ask for a plain-text export of the SAME completed book (Google Docs: File > Download > Plain text; Word: Save As > Plain Text), then reconcile it against the book. A readable text fallback is an extra buyer step; state that honestly. If the fallback is still incomplete, stop the import success claim and retain the original.


## Exact main-section review sequence

These 27 main sections are the required review sequence from the approved field map. Do not merge a section out of this list, substitute a generated PDF outline, or count introduction/title headings as main sections. Within each section keep its required field order; source answers already supplied stay saved.

1. Brand Snapshot
2. Your Story
3. Brand Story
4. Brand Awareness
5. Audience Avatar
6. Client Fit / Red Flags
7. Brand Voice & Tone
8. Brand Style Rules
9. Brand Personality
10. Signature Analogies & Examples
11. Core Topics & Content Pillars
12. Visual & Design Guidelines
13. Key Offers & Details
14. Freebies
15. Affiliate Partners
16. Brand Boundaries & Non-Negotiables
17. Audience Positioning & Beliefs
18. Calls-To-Action
19. Content Format Notes
20. Contact & Attribution
21. Stop & Ask Human Rule
22. Workflow Cheat Sheet
23. Common Scenario Templates
24. Export Format Rules
25. Version & Update Notice
26. Update Reminder Rule
27. How to Use This Brand Brain

## Exact main-section field membership

Use these original labels in the review. Optional fields stay at their printed positions and need their own include/decline decision; do not treat adjacent optional headings as a new main section. IDs are internal references, not buyer-facing jargon.

1. **Brand Snapshot**: F001 Business Name; F002 Website; F003 Industry / Niche; F004 Your Mission; F005 Team Structure; F006 Office Hours/Time Zone; F007 Current Priorities; F008 Contact Info.
2. **Your Story**: F009 Your Story.
3. **Brand Story**: F010 Brand Story; F011 Press; F012 Testimonials.
4. **Brand Awareness**: F014 Key Reputation; F015 Signature Strengths; F016 Dream Press Features & Media; F017 Community Recognition; F018 Unique Social Proof.
5. **Audience Avatar**: F020 Avatar Name; F021 Age Range; F022 Demographics/Psychographics; F023 Location; F024 Occupation & Income; F025 Education Level; F026 Marital/Family Status; F027 Values & Beliefs; F028 Goals & Desires; F029 Top Challenges/Pain Points; F030 Fears; F031 What They Hate; F032 Language & Tone That Works; F033 How Savvy They Are in This Niche; F034 How They Make Decisions; F035 Where They Hang Out Online; F036 Where They Shop or Invest; F038 Describe your ideal customer’s day before they find you.
6. **Client Fit / Red Flags**: F039 Perfect-Fit Client; F040 Instant Nos; F041 Soft Nos.
7. **Brand Voice & Tone**: F042 3–5 Words That Describe It; F043 Always Do; F044 Never Do; F045 Signature Phrases & Slang; F046 Words & Phrases To Avoid; F047 Jokes You Love; F048 Fave Emojis; F049 Swearing; F050 Tone of Voice Example / Blog; F051 Tone of Voice Example / Social Media; F052 Tone of Voice Example / Email; F053 Tone of Voice Example / Audio/Video; F054 Tone of Voice Example / Other.
8. **Brand Style Rules**: F055 Spelling; F056 Numbers; F057 Punctuation; F058 Grammar; F059 Capitalisation; F060 Formatting; F061 Sign-Offs; F062 Units & Measurements; F063 Quotes & Referencing; F064 Point Of View; F065 Sensitive Topics.
9. **Brand Personality**: F066 Character To Emulate; F067 Handling Disagreement; F068 Handling Mistakes.
10. **Signature Analogies & Examples**: F069 Favourite Analogies; F071 Permission.
11. **Core Topics & Content Pillars**: F072 What To Cover; F073 What To Avoid; F074 Niche Lingo.
12. **Visual & Design Guidelines**: F075 Visual Vibe; F076 Logo; F077 Colours; F079 Imagery; F080 Icons/Emojis; F081 Design Don'ts.
13. **Key Offers & Details**: F082 Offer Status; F084 Promotion / Expiry Details; F085 Last Confirmed; F086 Offer Name; F087 Tagline; F088 Who It’s For; F089 Core Promise; F090 Trust/Proof; F091 Any Disclaimers; F092 Lesson Outline/Syllabus; F093 Format; F094 Link.
14. **Freebies**: F095 Freebie Name; F096 What It Does; F097 Format; F098 Link.
15. **Affiliate Partners**: F099 Partner Name; F100 What It Is; F101 Why You Recommend It; F103 Affiliate Link or Code; F105 Special Bonus; F106 Disclosure Rules.
16. **Brand Boundaries & Non-Negotiables**: F107 Hard No-Go Phrases; F108 Never Promises; F109 Brands/Competitors Not To Mention; F110 Ethical Stance.
17. **Audience Positioning & Beliefs**: F111 What You Believe; F112 What You Don’t Believe; F113 Contrarian Takes.
18. **Calls-To-Action**: F114 What To Ask People To Do; F115 Preferred Wording; F116 Newsletter Sign-Off Style.
19. **Content Format Notes**: F117 Blog Posts; F118 Blog Posts / Examples; F119 Emails; F120 Emails / Examples; F121 Social Posts; F122 Social Posts / Examples; F123 Sales Pages; F124 Sales Pages / Examples; F125 Freebie Opt-Ins; F126 Freebie Opt-Ins / Examples.
20. **Contact & Attribution**: F127 Affiliates & Sponsorship; F128 Stats & Proof; F129 Examples to Reuse; F130 Limitations; F131 Attribution Rules.
21. **Stop & Ask Human Rule**: R003 Stop & Ask Human Rule.
22. **Workflow Cheat Sheet**: F132 Discovery/Strategy; F133 Delivery Timelines; F134 Revisions & Boundaries; F135 Communication Channels; F136 Other Notes.
23. **Common Scenario Templates**: F137 Pitch Reply Example; F138 Decline a Not-Right-Fit Client; F139 Refund or Payment Pushback; F140 Affiliate Disclosure; F141 Other Situations.
24. **Export Format Rules**: F142 Export Types You Want; F143 Naming Convention; F144 Links; F145 Fonts; F146 Size Limits.
25. **Version & Update Notice**: F148 Main Editable Copy; F149 Last Updated.
26. **Update Reminder Rule**: R001 Update Reminder Rule.
27. **How to Use This Brand Brain**: R002 How to Use This Brand Brain.

## Exact optional-section registry

These are the 34 storage/review section names. Offer a short benefit and include/decline choice; a buyer may choose an explicitly listed group together. Use the exact names below in optional_decisions; labels in brackets describe only its optional fields and are not alternative section names.

- **Bios (optional)** [Bios (optional)]
- **Brand Awareness** [What You Never Want To Be Known For]
- **Audience Avatar** [Fun Hooks]
- **Signature Analogies & Examples** [Pop Culture References]
- **Visual & Design Guidelines** [Fonts]
- **Key Offers & Details** [Current Price & Currency]
- **Affiliate Partners** [Trust Signals; What Not To Mention]
- **Version & Update Notice** [Book Version]
- **Business Policies** [Refund Policies; Pricing Rules; Launch Rules]
- **Business Inspirations** [Brands you look up to; Coaches/Mentors you’ve learned from; What to take vs leave]
- **Business Manifestations** [Dream Brands/Partnerships; Bucket List Media; Non-Negotiables]
- **[Year] Timeline** [Major Launch Dates; Promo Themes; Any planned breaks or off-seasons]
- **Approved Quotes/Key Messages** [Approved Quotes/Key Messages]
- **Approved Headshots** [Approved Headshots]
- **Brand Personality Deep Dive** [If your brand were a celebrity, who would it be?; If it were an animal?; What phrases or words would it never say?; How do you want people to feel after interacting with your brand?]
- **Boundaries** [Non-Negotiables; Off-Limits Topics or Clients; Energy Protectors; How To Politely Say No; Escalation Rule]
- **Future Vision** [Big Picture Goals; How You Want To Feel; Things You’ll Keep Doing; Things You’ll Let Go Of; Wild Manifestations]
- **Accessibility Rules** [Image Alt Text; Design & Colour; Content Formatting; Inclusive Language; Captions & Transcripts]
- **Decision Flowchart** [Decision Flowchart]
- **Anchor Style** [Anchor Style; Priority Pages]
- **Visual/Stock Image Rules** [Approved Sources; AI Image Use]
- **Client Data & Privacy** [Sensitive Data]
- **Approved Collab Types** [Always Yes; Always No]
- **Expired Offers** [Expired or On Hold]
- **Override & Conflict Rule** [Override & Conflict Rule]
- **Usage Priority** [Usage Priority]
- **Inclusive Language** [Inclusive Language]
- **Home Page** [Home Page]
- **About Page** [About Page]
- **Competitors** [Competitors]
- **Competitor Gap Analysis** [Competitor Gap Analysis]
- **Sitemap** [Sitemap]
- **Keywords to Target / Topics to Cover** [Keywords to Target / Topics to Cover]
- **Categories / Tags** [Categories / Tags]

Before asking for section approval, display each required original field label with its actual saved answer and any specific N/A reason. A list of section or field names without values is not a completed review. Include every repeated block and preserve long samples; offer manageable batches instead of omitting content.

Written-rule fields R001–R007 are buyer-owned saved answers too. When a rule is confirmed in brand-data.json, display that exact saved value during review and use it in exports. The authored paragraphs in the blank workbook/book-fields.md are teaching defaults; never substitute them for a buyer-customised confirmed rule.
