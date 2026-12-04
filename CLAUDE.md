# CLAUDE.md — CDSGuide

Coding rules: docs/CDS-Development-Rules.md (sections 0–11 adopted;
for the planned sections 12–14, follow the existing chapters).
ABAP code follows ABAPGuide's docs/ABAP-Development-Rules.md
(https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md);
cite rules by number.

## Purpose and scope
- Practical ABAP CDS reference covering both generations: classic
  DDIC-based `define view` and modern `define view entity`. Keep classic
  examples; do not rewrite them into view-entity syntax for style.
- Classic CDS is reference knowledge; view entities and service
  definition/binding are the recommended approach for new development.
  "Classic vs Modern CDS" (02-CDS-Basics) is the boundary map; update it
  when a classification changes.
- Out of scope: RAP behavior definitions/implementations, draft, managed
  vs unmanaged, and an "available in ABAP Cloud" matrix. Mention RAP only
  as the consumer of the CDS model.
- ABAP-side topics (ABAP SQL, classes, ALV, reports) are not explained
  here; link to ABAPGuide (https://github.com/serhatmercan/ABAPGuide).
- Release numbers appear only as in the root README "Compatibility &
  Version Notes" table; everything else release-sensitive is labelled.
- Original notes are preserved in substance; identifiers follow the
  current naming rules. Fix errors in place and flag them with a
  `> ⚠️ **Corrected from the original note.**` callout; do not drop them.

## Structure
- Chapter folder `NN-Title-Words/` holding one or more `Topic-Name.md`
  files; `Appendix/` is unnumbered. New files get a row in the root README
  "Chapter Reference" table, including the "CDS generation" column.
- Title `# Topic — qualifier` (em dash), no chapter number. `##` headings
  carry no emoji.
- Section order: `## What is it?` → `## Why is it used?` →
  `## When should it be used?` → syntax/example sections →
  `## Common Mistakes` → `## Performance Considerations` →
  `## SAP Best Practices` → `## Interview Notes` → `## Related Chapters`.
- Exempt from the section order, with their own headings:
  `01-Introduction/README.md`, `02-CDS-Basics/Classic-vs-Modern.md` (the
  boundary map) and the files in `Appendix/`.
- Headings over preserved notes end in `(original note)` or
  `(original notes)`.
- Common Mistakes items start with `- ❌`. Interview Notes use
  `- **Q: <question>**` followed by an indented `  A: <answer>` line.

## Labels
- Exactly five labels, shared with ABAPGuide: `CURRENT / RECOMMENDED`,
  `CLASSIC BUT STILL RELEVANT`, `LEGACY / HISTORICAL REFERENCE`,
  `ABAP CLOUD / MODERN CONTEXT`, `VERSION-DEPENDENT`.
- Lifecycle notes use the ABAPGuide format:
  ``> **Lifecycle:** `LABEL`. <one or two sentences>``. Existing
  `**Classification: LABEL**` lines are migrated in the planned chapter
  pass.
- Version notes: `> ⚠️ **VERSION-DEPENDENT: <feature>.** <text>`, pointing
  to the ABAP Keyword Documentation.
- Existing `ABAP CLOUD / MODERN` labels and the 🕒 version callout are
  migrated in the planned chapter pass.
- `> **CDS generation:** <text>. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).`
  goes directly under the title, only for notes about the CDS generation
  and only where the generation changes what the reader sees.
  Generation-neutral chapters get no generation note; other context
  notes use `> 📝`.
- Callouts: `> ⚠️` pitfalls and corrections, `> 💡` tips, `> 📝` notes,
  `> 🔐` security implications. One idea per callout.

## Code examples
- Fences are ```` ```abap ```` for CDS DDL/DCL and ABAP alike; an
  untagged fence only for plain-text trees or diagrams.
- Fragments get `> 📌 **PARTIAL SNIPPET** — <what is missing or assumed>.`
  directly above. Lookup collections that cannot activate as a whole get
  `> ⚠️ **CONCEPTUAL CATALOGUE — <why>.**`. Complete examples need no label.
- Comments: `//` in CDS DDL/DCL, `"` in ABAP. Never mix them.
- Object names, CDS and ABAP alike, follow the object naming table of
  ABAPGuide Rule 2.6
  (https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#26-name-development-objects-by-the-object-naming-table):
  for example `ZSM_I_SalesOrder`, `ZSM_C_SalesOrder`, `ZSM_TF_` table
  functions, `ZSM_SQ_` for `sqlViewName`, access controls and metadata
  extensions named after their entity, tables `zsm_t_` (lower case, also
  in CDS sources), classes `zcl_zsm_`, reports `zsm_r_`.
- Prefixes outside Rule 2.6 are not allowed: `ZSD_*`, `ZSM_CDS_*`,
  `ZSM_CL_`, `ZSM_DCL_`, `ZSM_V_` for `sqlViewName`, `ZSM_F_` and
  `zsm_p_`. Existing ones are renamed in the chapter pass.
- View-entity element aliases are CamelCase (`matnr as Material`). Mark
  key elements with `key`.
- ABAP naming per ABAPGuide Rules 2.1–2.6. Existing examples are
  migrated in the planned chapter pass; legacy-labelled examples keep
  their construct but use current naming.
- A security-relevant read (`WITH PRIVILEGED ACCESS`, generated SQL view)
  is always shown next to the access-controlled alternative.
- Example data: new examples and all view-entity examples read `zsm_t_`
  tables or released `I_` views, so they can be activated on-premise and
  on SAP BTP. Classic original examples keep their tables and are
  verified on-premise only.

## Links
- Relative links only. Same folder: file name as text (`[Main.md](Main.md)`);
  other folder: repo-root path as text
  (`[09-Security/AccessControl.md](../09-Security/AccessControl.md)`).
- Related Chapters list: `- [path](relative-path) — reason`.
- For version questions link the ABAP Keyword Documentation (latest index
  URL as in the root README).
- External links are limited to official SAP documentation (help.sap.com,
  ABAP Keyword Documentation) and the sibling guides in
  github.com/serhatmercan.
- Clean ABAP is cited only through the ABAPGuide rule that builds on it
  (`ABAPGuide Rule n.m`); do not link or quote it directly.
