# CDS View Basics — `define view` and `define view entity`

> **CDS generation:** This chapter introduces both generations, the classic DDIC-based `define view` and the modern `define view entity`. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

The `define view` statement is the entry point for creating a classic CDS view. It declares a new **DDL source** that selects fields from one or more underlying tables (or other CDS views) and exposes them as a reusable, database-independent data model.

## Why is it used?

- To model a reusable **read** view on top of one or more tables without duplicating SQL logic across programs.
- To give ABAP programs, other CDS views and OData services one entity to read. A DDIC-based view also generates a DDIC view, named by `@AbapCatalog.sqlViewName`; consumers read the CDS entity, never that generated view (see [Program.md](Program.md)).
- To attach semantic and UI metadata (annotations) directly to the data model.

## When should it be used?

Use `define view` (or its modern successor `define view entity` — see note below) whenever you need to expose table data for reporting, consumption by another view, RAP, or OData — instead of writing an ad-hoc `SELECT` in a report.

> 📝 **`define view` vs. `define view entity`**
>
> | | `define view` (DDIC-based) | `define view entity` |
> |---|---|---|
> | Status in the ABAP Keyword Documentation | Obsolete: can still be created, but not recommended | Recommended instead |
> | Generated DDIC view | Yes — named via `@AbapCatalog.sqlViewName` | **None** — the entity is the only object |
> | Association targets | Tables, view entities, DDIC-based views and other CDS entities | The same; a DDIC-based view as target is obsolete |
> | Entity of a RAP business object | Allowed but deprecated; not in BDEF strict mode | Required in BDEF strict mode |
> | Recommended for new development | No | **Yes** |

Sources: [DDIC-based views (obsolete)](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v1_views.htm), [associations in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm), [associations in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v1.htm), [DEFINE BEHAVIOR](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenbdl_define_beh.htm). The classic `define view` syntax is preserved throughout this guide because it is still widely found in existing systems and is what these original notes were written against — but favor view entities for new development (CDS Rule 1.1).

> ⚠️ **VERSION-DEPENDENT: view entities.** The release from which each generation is available is in the root README table ([README.md](../README.md#compatibility--version-notes)). Check the ABAP Keyword Documentation of your release.

## Basic Syntax (original note)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The ABAP Keyword Documentation lists DDIC-based views as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

```abap
// Main CDS Template
@AbapCatalog.sqlViewName            : 'ZSM_SQ_MATTMPL'
@AccessControl.authorizationCheck   : #NOT_REQUIRED
@EndUserText.label                  : 'Main CDS'

define view ZSM_I_MaterialTemplate
  as select from mara

{
  matnr
}
```

> 📝 The original template has no key element. New code marks its keys with `key` (see the Modern Example below).

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATTMPL` exists. As a DDIC-based view on the SAP table `MARA`, it is verified on-premise only (CDS Rule 14.2).

### Keyword-by-keyword explanation

| Element | Meaning |
|---|---|
| `@AbapCatalog.sqlViewName` | The name of the DDIC view that activation generates, visible in `SE11`. At most 16 characters ([view annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_anno_v1.htm)); this guide uses the prefix `ZSM_SQ_` (CDS Rule 2.5). |
| `@AccessControl.authorizationCheck` | Whether an access control (DCL) check is enforced when the view is selected. See [09-Security/AccessControl.md](../09-Security/AccessControl.md). |
| `@EndUserText.label` | The human-readable description shown in `SE11`/ADT. |
| `define view <name>` | Declares the CDS view. Custom names follow ABAPGuide Rule 2.6: `ZSM_I_` for an interface view, then a descriptive name in CamelCase, e.g. `ZSM_I_MaterialTemplate` (CDS Rule 2.1). |
| `as select from <table>` | The data source — a table, CDS view, or table function. |
| `{ ... }` | The **element list** — the fields exposed by the view. |

## Modern Example (`define view entity`)

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material'

define view entity ZSM_I_Material
  as select from zsm_t_material
{
  key material      as Material,
      material_type as MaterialType,
      base_unit     as BaseUnit
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_material` (fields `material`, `material_type`, `base_unit`). The active source was read back and matched on both systems.

> 💡 Note what is **absent**: there is no `@AbapCatalog.sqlViewName`. A view entity has no generated DDIC view, and the annotation is not among the annotations of a view entity (CDS Rule 3.3). The entity name is the only name the object has — which is exactly why view entities are simpler to work with than DDIC-based views.

> 💡 Mark every key element with the `key` keyword. A view entity must start its element list with at least one key element only when it defines a to-child or to-parent association; otherwise keys are optional ([element list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_entry_v2.htm)). Without a key, consumers such as OData cannot identify rows, so this guide always marks keys.

## Naming Conventions

This guide names CDS objects by the object naming table of ABAPGuide Rule 2.6 (CDS Rule 2.1): the prefix states the view type, a descriptive CamelCase name follows.

| Prefix | Meaning |
|---|---|
| `ZSM_I_` | Basic or interface view (reusable building block) |
| `ZSM_C_` | Consumption or projection view (exposed to UI/OData, built on top of interface views) |
| `ZSM_R_` | Restricted reuse view (RAP base) |
| `ZSM_P_` | Private view |
| `ZSM_SQ_` | `@AbapCatalog.sqlViewName` of a DDIC-based view (existing views only) |

## Common Mistakes

- ❌ Forgetting `key` on the primary key field(s) — causes errors or unpredictable behavior when the view is consumed by OData/Fiori.
- ❌ Reusing an existing `sqlViewName` — causes activation conflicts.
- ❌ Selecting `*` in production views (see [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md)) — makes the view fragile to table changes and hides which fields are actually needed.
- ❌ Numbering views (`ZSM_I_001`) instead of naming them — the name no longer says what the view holds (CDS Rule 2.1).

## Performance Considerations

- A `define view` with only field selection (no joins/aggregation) compiles to a simple database view — negligible overhead.
- Keep the field list as narrow as needed; extra fields increase the payload for every consumer of the view, even if unused.

## SAP Best Practices

- Prefer `define view entity` on releases that support it (CDS Rule 1.1).
- Always assign a meaningful `@EndUserText.label` (CDS Rule 3.2).
- Name views by ABAPGuide Rule 2.6: `ZSM_I_` plus a descriptive CamelCase name (CDS Rule 2.1).
- Alias the source table (`as Mara`) once the view grows associations or joins — makes field references unambiguous (see [03-Data-Modeling/Association.md](../03-Data-Modeling/Association.md)).

## Interview Notes

- **Q: What's the difference between a CDS view and a classic database view (`SE11` view)?**
  A: A CDS view is defined in ABAP-managed DDL source, supports associations, annotations, and can be consumed by OData/RAP. For a DDIC-based view, the generated DDIC view is only an artifact; a view entity has none.
- **Q: Is a CDS view a physical table?**
  A: No — it stores no data of its own; each read fetches the data from the underlying tables. A buffer on the application server can serve a read instead: table buffering (`@AbapCatalog.buffering`) for a DDIC-based view, a CDS entity buffer (`define view entity buffer`) for a view entity. Either holds a copy of the data, not a second store (see [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md)).

## Related Chapters

- [Program.md](Program.md) — using this view in an ABAP report
- [Classic-vs-Modern.md](Classic-vs-Modern.md) — where the boundary between the two generations runs
- [03-Data-Modeling/Association.md](../03-Data-Modeling/Association.md) — adding associations and joins
- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — enriching the view with metadata
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md) — the CDS rules cited in this chapter
