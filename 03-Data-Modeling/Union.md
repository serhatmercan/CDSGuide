# Union — `UNION` and `UNION ALL`

> **CDS generation:** The original examples are DDIC-based views. A union in a view entity has stricter rules: it needs `@Metadata.ignorePropagatedAnnotations: true`, and its key elements must match in every branch (see the view entity example below). See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

`UNION` (and `UNION ALL`) combines the result sets of two or more `SELECT` statements **vertically** — stacking rows on top of each other — as long as each `SELECT` returns a compatible set of columns (same number, compatible types).

## Why is it used?

- To combine data from structurally similar tables/views into a single result (e.g. combining sales orders and returns into one "documents" view).
- To build a **union view**, a well-known CDS design pattern for aggregating heterogeneous sources under one semantic view.

## When should it be used?

Use `UNION`/`UNION ALL` when you need to **stack** compatible row sets from different sources. Use a [join](Join.md) instead when you need to combine columns from different sources for the *same* row.

## `UNION` vs. `UNION ALL`

| | `UNION` | `UNION ALL` |
|---|---|---|
| Duplicate rows | Removed (implicit `DISTINCT`) | Kept |
| Performance | Slower (extra de-duplication step) | Faster |
| Typical use | When exact duplicates must not appear | When sources are already known to be distinct, or duplicates are acceptable/expected |

> 💡 **Best practice:** default to `UNION ALL` unless you specifically need de-duplication — the `DISTINCT` pass behind plain `UNION` has a real performance cost, especially on large result sets (CDS Rule 4.7).

## Basic Syntax Example (original note)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The original examples are DDIC-based views, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_UNIONALL'

define view ZSM_I_UnionAll
  as select from zsm_t_unionsrc1
{
  column1 as Column1
}

union all
  select from zsm_t_unionsrc2
{
  column1 as Column1
}
```

Each branch of the union must expose the **same number of columns**, in the **same order**, with compatible types. The element names must match in every branch, and the first `SELECT` determines the data types ([UNION in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v1.htm)).

> ⚠️ **Corrected from the original note.** The original note said that the column names of the *first* `SELECT` become the column names of the combined result. Without an explicit name list, the names, or their `AS` aliases, must be the same in every branch; the first branch does not rename the others. The original examples read numbered tables (`ZSM_T_001` to `ZSM_T_003`); they now read the test tables `zsm_t_unionsrc1` to `zsm_t_unionsrc3`, each with the fields `id` and `column1`.

> 📝 **Activation record.** This view was activated in Standard ABAP, on the test tables `zsm_t_unionsrc1` and `zsm_t_unionsrc2`. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_UNIONALL` exists. DDIC-based views are verified on-premise only (CDS Rule 14.2).

## Union Branch with a `WHERE` Condition (original note)

> 📌 **PARTIAL SNIPPET** — a single union branch, shown on its own. It must follow a first branch carrying the full `define view … as select from …` header (see the complete example below).

```abap
union all
  select from zsm_t_unionsrc2
{
  column1 as Column1
}

where column1 < 10
```

Each individual branch of a `UNION`/`UNION ALL` can carry its own `WHERE` condition — filters apply only to that branch before the rows are stacked.

> ⚠️ **Corrected from the original note.** The original notes also contained a branch written as `union / select from ZSM_T_002 / as select from ZSM_T_001 { column1 } where column1 > 10` — mixing `union` (which expects a bare `select from ...`) with the `define view ... as select from ...` view-header syntax is not valid CDS. A `UNION`/`UNION ALL` branch after the first is always a plain `select from <source> { ... }` (optionally with `where`), **without** a leading `define view` or `as`. A corrected, complete three-way union looks like this:

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_UNIONFILT'

define view ZSM_I_UnionFiltered
  as select from zsm_t_unionsrc1
  {
    column1 as Column1
  }
  where column1 > 10

  union all
    select from zsm_t_unionsrc2
    {
      column1 as Column1
    }
    where column1 < 10

  union all
    select from zsm_t_unionsrc3
    {
      column1 as Column1
    }
```

> 📝 **Activation record.** This view was activated in Standard ABAP, on the test tables `zsm_t_unionsrc1` to `zsm_t_unionsrc3`. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_UNIONFILT` exists. DDIC-based views are verified on-premise only (CDS Rule 14.2).

## Union in a View Entity

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Union of two sources'
@Metadata.ignorePropagatedAnnotations: true

define view entity ZSM_I_SourceUnion
  as select from zsm_t_unionsrc1
{
  key id      as Id,
  key 'SRC1'  as SourceType,
      column1 as Column1
}

union all
  select from zsm_t_unionsrc2
{
  key id      as Id,
  key 'SRC2'  as SourceType,
      column1 as Column1
}
```

The ABAP Keyword Documentation sets these rules for a union in a view entity ([UNION in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v2.htm), CDS Rule 4.7):

- `@Metadata.ignorePropagatedAnnotations: true` must be specified.
- The element names, or their aliases, must match in every branch.
- The key elements must match in every branch. The literal `SourceType` is part of the key here, so the same `Id` in both tables still gives two distinct rows.
- Element annotations are allowed only in the first branch.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_unionsrc1` and `zsm_t_unionsrc2`. The active source was read back and matched on both systems.

## Common Mistakes

- ❌ Mismatched column count/order across union branches — CDS will raise an activation error.
- ❌ Giving an element a different name or alias in a later branch — the names must match in every branch (CDS Rule 4.7).
- ❌ Leaving out `@Metadata.ignorePropagatedAnnotations: true` in a view entity with a union (CDS Rule 4.7).
- ❌ Mixing `union` and `union all` inconsistently within the same view without understanding the de-duplication cost of the plain `union` branches.
- ❌ Expecting an `ORDER BY` in the view. CDS views and view entities support no `ORDER BY` at all ([SELECT clauses](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_clauses_v2.htm)); the consumer sorts when it reads the view.
- ❌ Repeating `define view ... as` syntax in subsequent branches (only the very first branch uses the full view header).

> ⚠️ **Corrected from the original note.** The original list said that `ORDER BY` can appear only once, at the end of the whole union. A CDS view has no `ORDER BY` clause, neither per branch nor at the end.

## Performance Considerations

- `UNION ALL` avoids an implicit sort/de-duplication step — always prefer it when duplicates are not a concern (CDS Rule 4.7).
- Filtering each branch's `WHERE` clause as early as possible (rather than filtering the combined result afterward) lets the database prune rows per source before the union executes (CDS Rule 11.2).

## SAP Best Practices

- Keep exposed column names identical in meaning and type across branches. The names must match anyway; the types and meaning are your responsibility, because the first branch determines the data types.
- Document (via comments or `@EndUserText.label`) what each branch represents, since the combined view hides the origin of each row unless you explicitly add a literal/discriminator column (e.g. `'ORDER' as SourceType`, as in the view entity example).
- A union view can be extended only if its enhancement category includes `#UNION` (CDS Rule 9.3).

## Interview Notes

- **Q: What's the difference between `UNION` and `JOIN`?**
  A: `UNION` stacks rows vertically from compatible result sets; `JOIN` combines columns horizontally based on a matching condition.
- **Q: Why would you prefer `UNION ALL` over `UNION`?**
  A: `UNION ALL` skips the duplicate-removal step, which is cheaper — use it whenever duplicate rows are impossible or acceptable.
- **Q: What does a union in a view entity need that a DDIC-based view does not?**
  A: The annotation `@Metadata.ignorePropagatedAnnotations: true`, and matching key elements in every branch.

## Related Chapters

- [Join.md](Join.md) — combining columns instead of stacking rows
- [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) — aggregation and filtering patterns that often accompany unions
