# CDSGuide — A Practical SAP ABAP CDS Reference

**At a glance**

- **81 numbered rules** in [docs/CDS-Development-Rules.md](docs/CDS-Development-Rules.md). The 77 rules of sections 1–14 stand one line each in [ai/AGENTS.md](ai/AGENTS.md) (8.9 KB) for AI assistants; `python tools/build_compact_rules.py --check` keeps the file current ([For AI Assistants](#for-ai-assistants)).
- **Chapters 01–11 and an Appendix**, covering both CDS generations, with view entities as the default for new work.
- **Checked and activated:** chapters 02–11 are checked against the ABAP Keyword Documentation of the release named in the [Compatibility & Version Notes](#compatibility--version-notes) table. Their examples are activated in Standard ABAP and, where the content allows, in ABAP for Cloud Development; the same table names both systems.
- **Context7:** indexed as `/serhatmercan/cdsguide`, benchmark score 95 (as of 2026-12-23).
- **Latest release:** [v2026.12.09](https://github.com/serhatmercan/CDSGuide/releases/tag/v2026.12.09).

A structured, example-driven engineering reference for **SAP ABAP Core Data Services** — covering data modeling, annotations, parameters and built-in functions, access control, and service exposure, across both the classic `define view` generation and modern CDS view entities.

> **Scope.** This is a practical engineering reference maintained from accumulated SAP development notes and examples — not official SAP documentation. Examples span different SAP releases and both CDS generations; where that matters, the chapter says so. Code blocks are labelled as complete examples, partial snippets, or conceptual catalogues. For anything release-sensitive, verify against the [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_latest_index_htm/latest/en-US/index.htm) for your target system.

> **Not covered yet.** These topics are planned, not forgotten; the guide does not teach them today:
>
> - CDS hierarchies (`define hierarchy`)
> - analytics: cubes, dimensions and analytical queries
> - CDS simple types and enumerated types
> - CDS scalar functions
> - custom and abstract entities in depth
> - the DDL side of projection views in depth (provider contracts, redirected associations)
> - access control in depth: aspects, inheriting conditions, `BYPASS WHEN`, access policies
> - metadata extension layers and variants
> - an activated CDS entity buffer example
> - performance analysis beyond ST05
>
> ABAP SQL belongs to [ABAPGuide](https://github.com/serhatmercan/ABAPGuide) and OData V2 to [GWGuide](https://github.com/serhatmercan/GWGuide). RAP behaviour and SQLScript beyond table functions are outside this guide, and no sibling guide covers them yet; the [CDS-Cookbook](https://github.com/serhatmercan/CDS-Cookbook) has AMDP patterns.

---

## Highlights

- **12 structured chapters** — fundamentals through service exposure, each following the same *what / why / when → syntax → examples → common mistakes → performance → best practices* shape.
- **Both CDS generations, clearly separated** — classic DDIC-based `define view` and modern `define view entity`, with an explicit chapter on where the boundary runs.
- **Data modeling in depth** — associations and cardinality, path expressions, joins, unions, extensions, input parameters and `$session`.
- **Annotation coverage** — global and element-level, including UI, ObjectModel, Consumption, Analytics and Semantics, with notes on which annotations are generation-specific.
- **Built-in functions** — string, math, date/time, casts, plus currency and unit conversion; table functions and AMDP as a deliberate escape hatch.
- **Access control (DCL)** — `define role`, `aspect pfcg_auth`, and the cases where CDS access control does *not* apply.
- **Service exposure, both routes** — classic CDS OData auto-exposure alongside the service definition / service binding model.

---

## Classic vs Modern CDS

Real SAP landscapes contain more than one generation of CDS, and most engineering work happens in between them — maintaining classic artifacts while designing new development against the modern model. This guide keeps both, labelled, rather than pretending the older one no longer exists.

Classic CDS here is **reference knowledge**; view entities and the service model are the **recommended approach for new development**. Which one applies to a given piece of work is a decision, not a default.

**→ [02-CDS-Basics/Classic-vs-Modern.md](02-CDS-Basics/Classic-vs-Modern.md)** — DDIC-based views, view entities, projection views and RAP context, service exposure, the ABAP Cloud perspective, and a quick decision table.

---

## Chapter Reference

| Folder | Topic | Contents | CDS generation |
|---|---|---|---|
| [01-Introduction](01-Introduction/) | What CDS is, prerequisites | `README.md` | — |
| [02-CDS-Basics](02-CDS-Basics/) | First CDS view, consuming views from ABAP, classic vs modern, VDM layers | `Main.md`, `Program.md`, `Classic-vs-Modern.md`, `VDM.md` | Both |
| [03-Data-Modeling](03-Data-Modeling/) | Associations, joins, unions and set operators, extensions | `Association.md`, `Path-Expression.md`, `Join.md`, `Union.md`, `Extend.md` | Both |
| [04-CDS-Annotations](04-CDS-Annotations/) | Global & element-level annotations, UI/OData metadata | `Annotation-Global.md`, `Annotation-Local.md`, `Annotation-LocalEx.md` | Both, flagged per annotation |
| [05-Filtering-and-Parameters](05-Filtering-and-Parameters/) | Input parameters, conditions, session variables | `Parameters.md`, `Condition.md`, `Session.md` | Both |
| [06-Built-In-Functions](06-Built-In-Functions/) | String, math, date, time, conversion, table functions & AMDP | `String.md`, `Math.md`, `Date.md`, `Time.md`, `Conversion.md`, `Function.md` | Generation-neutral |
| [07-Query-and-Reporting](07-Query-and-Reporting/) | Aggregation, grouping, filtering, ALV reporting | `Query.md`, `Report.md` | Both |
| [08-OData-and-Consumption](08-OData-and-Consumption/) | Classic auto-exposure, service definition & binding | `OData.md` | Both |
| [09-Security](09-Security/) | Access control (DCL), authorization checks | `AccessControl.md` | Both |
| [10-Examples](10-Examples/) | Worked ABAP example — virtual element exit class | `Class.md` | Both |
| [11-Testing](11-Testing/) | ABAP Unit tests of CDS views with test doubles, role tests | `CDS-Test-Double.md` | View entities tested |
| [Appendix](Appendix/) | ADT tips, comment syntax, transaction codes | `Tips-and-Tcodes.md` | — |

---

## How to Use

- **Browse by chapter**, or jump straight to a topic from the table above — chapters cross-link heavily rather than repeating each other.
- **Try the examples in ADT** (ABAP Development Tools) or the SAP BTP ABAP Environment.
- **Check the code-block labels.** Blocks are marked as complete examples, `PARTIAL SNIPPET`, or `CONCEPTUAL CATALOGUE`. A partial snippet is a fragment on purpose; it will not activate as written.
- **Read the generation note at the top of a chapter** before copying anything — it tells you which syntax the examples use and whether that matters.
- **Note the comment syntax.** CDS DDL/DCL uses `//` and `/* */`; ABAP uses `"` and `*`. The samples follow this distinction, and mixing the two is a common first-time error — see [Appendix/Tips-and-Tcodes.md](Appendix/Tips-and-Tcodes.md).

Each chapter ends with **Common Mistakes**, **Performance Considerations**, **SAP Best Practices** and **Interview Notes** — the "why" behind the syntax.

---

## For AI Assistants

1. **Copy the rules into your project.** Put [ai/AGENTS.md](ai/AGENTS.md), one line per CDS rule, at the root of your ABAP project. Claude Code, GitHub Copilot and Cursor can read a file of that name. Claude Code reads AGENTS.md only when the folder and the folders above it have no CLAUDE.md; with a CLAUDE.md, import the file there (`@path/to/AGENTS.md`). A project that uses both guides imports both files from its CLAUDE.md. For the ABAP code around your views, ABAPGuide has its own compact rule file ([ai/AGENTS.md of ABAPGuide](https://github.com/serhatmercan/ABAPGuide/blob/master/ai/AGENTS.md)). For recipes to adapt, CDS-Cookbook has an entry file ([ai/AGENTS.md of CDS-Cookbook](https://github.com/serhatmercan/CDS-Cookbook/blob/master/ai/AGENTS.md)); with both repositories cloned next to your project, the import lines are `@../CDSGuide/ai/AGENTS.md` and `@../CDS-Cookbook/ai/AGENTS.md`.
2. **Point the assistant to a chapter for details.** Clone this repository next to your project and name chapters and rules in your prompts ("follow 09-Security/AccessControl.md and CDS Rules 8.1 and 8.7"). The section "Where to look" at the end of `ai/AGENTS.md` maps topics to chapter files.
3. **Give it the full rule set** when detail matters more than size: [docs/CDS-Development-Rules.md](docs/CDS-Development-Rules.md).
4. **With Context7:** the guide is indexed as `/serhatmercan/cdsguide`.

`ai/AGENTS.md` is generated by `tools/build_compact_rules.py` from the rules and the table [Chapter Reference](#chapter-reference). After a change to either, regenerate it; `python tools/build_compact_rules.py --check` must pass.

---

## Compatibility & Version Notes

Availability is stated per **Application Server ABAP** release, since that is what the syntax depends on:

| Capability | Available from |
|---|---|
| Classic CDS views (`define view`) | AS ABAP **7.40** |
| CDS view entities (`define view entity`) | AS ABAP **7.55** — and recommended over DDIC-based views for new development from that release |
| Reading a CDS view's generated database view in ABAP SQL | Obsolete; rejected by the syntax check in **strict mode from AS ABAP 7.50**. Use the CDS entity |
| ABAP Keyword Documentation the chapters are checked against | Release 7.58 (AS ABAP 758) |
| Activation records "in Standard ABAP" (on-premise test system) | SAP_BASIS 758, SP 0003 (ABAP Platform 2023, SP03) |
| Activation records "in ABAP for Cloud Development" | SAP BTP ABAP environment (current release at the time of activation) |

> ⚠️ `define view entity` does not exist before AS ABAP 7.55. On older systems only classic `define view` is available — which is one reason the classic examples in this guide are kept rather than rewritten.

Other capabilities referenced in this guide (RAP scope, service binding protocol versions, CDS entity buffering, ABAP Cloud released-API status) are release- and platform-dependent. This guide deliberately does not state release numbers for them; check the ABAP Keyword Documentation for your target system.

---

## Status

- **Chapters 02–11 have been checked** against the ABAP Keyword Documentation and the rules in [docs/CDS-Development-Rules.md](docs/CDS-Development-Rules.md). Errors in the original notes are corrected in place and flagged.
- **Examples are activated.** Every chapter file except `01-Introduction/README.md`, the Appendix and the two annotation reference tables in 04 carries an activation record; the activated example in `Annotation-LocalEx.md` covers those. Where the content allows, examples were activated both in Standard ABAP and in ABAP for Cloud Development; ABAP programs and DDIC-based views only in Standard ABAP. The systems are listed in the table above.
- **Open points are marked.** 7 statements in the rules file are marked **[verify]**, and a few chapter notes say "verify in your system" where the documentation checked does not settle a point.

---

## Who This Is For

- **SAP developers** working with CDS in S/4HANA projects who want a searchable reference rather than a tutorial.
- **Teams maintaining classic CDS** while adopting view entities, who need the differences stated precisely.
- **Developers moving toward RAP / ABAP Cloud** who want to know which existing habits carry over and which do not.
- **Technical leads** reviewing CDS design, annotation usage and access-control patterns.

---

## Prerequisites

Core **ABAP** syntax (internal tables, `SELECT`, classes) · the **ABAP Dictionary** (tables, data elements, domains) · basic **SQL** (joins, aggregation, filtering) · **ADT** in Eclipse or the BTP-based ABAP environment.

Transaction codes and ADT navigation tips: [Appendix/Tips-and-Tcodes.md](Appendix/Tips-and-Tcodes.md).

---

## Contributing

Corrections and improvements are welcome — particularly technical inaccuracies, missing functions or annotations, and release-specific clarifications. Please keep additions consistent with the existing chapter structure, and cite SAP documentation for version-sensitive claims.

## Related Guides

| Guide | Focus |
|---|---|
| [ABAPGuide](https://github.com/serhatmercan/ABAPGuide) | ABAP language and techniques, classic to modern |
| **CDSGuide** (this repository) | ABAP CDS, structured route through both generations |
| [CDS-Cookbook](https://github.com/serhatmercan/CDS-Cookbook) | CDS and AMDP pattern library |
| [GWGuide](https://github.com/serhatmercan/GWGuide) | SAP Gateway: SEGW and OData V2 |
| [UIGuide](https://github.com/serhatmercan/UIGuide) | SAPUI5 and Fiori control and pattern reference |
| [JSGuide](https://github.com/serhatmercan/JSGuide) | JavaScript up to senior level: language, browser, Node.js, security, performance, testing |
| [PYGuide](https://github.com/serhatmercan/PYGuide) | Python reference with verified outputs |

## Author

**Serhat Mercan** — SAP BTP & AI Technical Lead | Generative AI for SAP | ABAP & SAP Fiori/UI5

- LinkedIn: [serhat-mercan](https://www.linkedin.com/in/serhat-mercan/)
- E-mail: serhatmercan94@gmail.com
- GitHub: [serhatmercan](https://github.com/serhatmercan)

## License

[MIT](LICENSE).

**Trademarks:** SAP, ABAP and other SAP products and services mentioned here are trademarks or registered trademarks of SAP SE or its affiliates in Germany and other countries. This is an independent project, not affiliated with or endorsed by SAP.
