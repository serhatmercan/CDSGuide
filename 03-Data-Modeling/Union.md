# Union and Set Operators — `UNION`, `INTERSECT`, `EXCEPT`

> **CDS generation:** The original examples are DDIC-based views. A union in a view entity has stricter rules: it needs `@Metadata.ignorePropagatedAnnotations: true`, and its key elements must match in every branch (see the view entity example below). `INTERSECT` and `EXCEPT` exist only in view entities. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

`UNION` (and `UNION ALL`) combines the result sets of two or more `SELECT` statements **vertically** — stacking rows on top of each other — as long as each `SELECT` returns a compatible set of columns (same number, compatible types).

`INTERSECT` and `EXCEPT` compare result sets instead of stacking them: they return the rows that are in every result set, or the rows of the first that are in no other.

## Why is it used?

- To combine data from structurally similar tables/views into a single result (e.g. combining sales orders and returns into one "documents" view).
- To build a **union view**, a well-known CDS design pattern for aggregating heterogeneous sources under one semantic view.

## When should it be used?

Use `UNION`/`UNION ALL` when you need to **stack** compatible row sets from different sources. Use a [join](Join.md) instead when you need to combine columns from different sources for the *same* row.

Use `INTERSECT` or `EXCEPT` when the requirement is a comparison of whole rows: rows that are in both sources, or rows that are missing in a second source (CDS Rule 7.4).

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
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Union of two sources'
@Metadata.ignorePropagatedAnnotations: true

define view entity ZSM_I_SourceUnion
  as select from zsm_t_unionsrc1
{
  key id      as Id,
  key abap.char'SRC1' as SourceType,
      column1 as Column1
}

union all
  select from zsm_t_unionsrc2
{
  key id      as Id,
  key abap.char'SRC2' as SourceType,
      column1 as Column1
}
```

The ABAP Keyword Documentation sets these rules for a union in a view entity ([UNION in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v2.htm), CDS Rule 4.7):

- `@Metadata.ignorePropagatedAnnotations: true` must be specified.
- The element names, or their aliases, must match in every branch.
- The key elements must match in every branch. The literal `SourceType` is part of the key here, so the same `Id` in both tables still gives two distinct rows.
- Element annotations are allowed only in the first branch.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_unionsrc1` and `zsm_t_unionsrc2`. The active source was read back and matched on both systems. After its literals were typed (CDS Rule 5.2), it was activated again in both systems on recreated test tables, and the active source was read back and matched.

## INTERSECT and EXCEPT

> **Lifecycle:** `CURRENT / RECOMMENDED`. `INTERSECT` and `EXCEPT` exist only in view entities ([set operators](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_set_operators.htm)).

`UNION` stacks result sets. The two other set operators compare them row by row:

- `INTERSECT` returns the rows that are in every result set — for example, planned materials that are also in stock ([INTERSECT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_intersect_v2.htm)).
- `EXCEPT` returns the rows of the first result set that are not in the following ones — for example, planned materials that are missing in stock ([EXCEPT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_except_v2.htm)).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Planned materials that are in stock'
@Metadata.ignorePropagatedAnnotations: true

// rows that are in both tables
define view entity ZSM_I_PlannedInStock
  as select from zsm_t_matplan
{
  key material as Material,
  key plant    as Plant
}

intersect
  select from zsm_t_matstock
{
  key material as Material,
  key plant    as Plant
}
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Planned materials that are not in stock'
@Metadata.ignorePropagatedAnnotations: true

// rows of the first table that are missing in the second
define view entity ZSM_I_PlannedNotInStock
  as select from zsm_t_matplan
{
  key material as Material,
  key plant    as Plant
}

except
  select from zsm_t_matstock
{
  key material as Material,
  key plant    as Plant
}
```

### Differences from `UNION`

According to the ABAP Keyword Documentation pages linked above:

| | `UNION` | `INTERSECT` | `EXCEPT` |
|---|---|---|---|
| Result | All rows of all branches | Distinct rows that are in every branch | Rows of the first branch that are in no later branch |
| Duplicates | Removed, unless `ALL` is written | Removed | Removed, see the note below |
| `ALL` | `UNION ALL` keeps duplicates | Not available | Not available |

The rules for the branches are the same for all three operators:

- `@Metadata.ignorePropagatedAnnotations: true` is a prerequisite.
- Every branch has the same number of elements, and elements in the same position have compatible types. The types `STRING`, `RAWSTRING`, `LCHR`, `LRAW` and `GEOM_EWKB` are not supported in `INTERSECT` and `EXCEPT`.
- The element names, or their aliases, match in every branch, and so do the key elements; otherwise the syntax check reports an error.
- The first `SELECT` defines the signature of the view. Annotations, element annotations included, are allowed only in its element list.
- Because the propagated annotations are ignored, the reference annotations of amounts and quantities are lost. State them again in the first branch (CDS Rule 3.5).

> ⚠️ **Duplicates in `EXCEPT`.** The [set operators](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_set_operators.htm) page says that `EXCEPT` returns "all distinct rows" of the first result set. The definition on the `EXCEPT` page says "all rows", while its example says that only unique rows are returned. A test with the CDS test environment returned each row once, although the first branch held it twice, on both test systems ([11-Testing/CDS-Test-Double.md](../11-Testing/CDS-Test-Double.md)). Do not rely on duplicates surviving (CDS Rule 7.4).

### Nesting

To nest a set operation inside another one, put it in parentheses: the nested part is merged first, and its result is then merged with the other branches. The result of an `EXCEPT` can itself be the left side of a further `EXCEPT`. Without the parentheses the result can differ; the pages for `UNION` and `EXCEPT` each show an example. The pages checked describe nesting of the same operator; mixing different set operators is not described there, so verify it in your system.

### `EXCEPT` or a Left Outer Join

"Rows of the first table without a partner in the second" can also be written as a left outer join that keeps only the rows without a join partner:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Planned materials without stock, by join'

// planned rows without a stock row for the same material and plant
define view entity ZSM_I_PlannedNoStockJoin
  as select from    zsm_t_matplan  as Plan
    left outer join zsm_t_matstock as Stock on  Stock.material = Plan.material
                                            and Stock.plant    = Plan.plant
{
  key Plan.material as Material,
  key Plan.plant    as Plant
}
where
  Stock.material is null
```

The two forms answer different questions:

- `EXCEPT` compares **whole rows**: every element of the branches counts. If both tables also had a quantity, a planned row whose quantity differs from the stock row would come back, although the material is in stock. Both branches must have the same elements, so the view can show only what both sources have.
- The join compares only the fields of its `ON` condition, and the element list can show any field of the first source. It needs no `@Metadata.ignorePropagatedAnnotations`, and it does not remove duplicates of the first source.

Use `EXCEPT` when the requirement is a comparison of whole rows; use the join when "missing" means "no partner for these key fields" (CDS Rule 7.4).

> 📝 **Activation record.** `ZSM_I_PlannedInStock`, `ZSM_I_PlannedNotInStock` and `ZSM_I_PlannedNoStockJoin` were activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_matplan` and `zsm_t_matstock` (key fields `client`, `material`, `plant`), and passed the syntax check without messages. The active sources were read back and matched on both systems. No read was run, so the results were not observed.

> 📝 **Negative tests.** The `EXCEPT` view without `@Metadata.ignorePropagatedAnnotations: true` failed activation on both systems with `Annotation Metadata.ignorePropagatedAnnotations is required.` The same `EXCEPT` in a DDIC-based `define view` failed in Standard ABAP with a syntax error at the `except` line; the DDIC-based pages list only `UNION` ([UNION in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v1.htm)).

## Common Mistakes

- ❌ Mismatched column count/order across union branches — CDS will raise an activation error.
- ❌ Giving an element a different name or alias in a later branch — the names must match in every branch (CDS Rule 4.7).
- ❌ Leaving out `@Metadata.ignorePropagatedAnnotations: true` in a view entity with a union (CDS Rule 4.7).
- ❌ Mixing `union` and `union all` inconsistently within the same view without understanding the de-duplication cost of the plain `union` branches.
- ❌ Expecting an `ORDER BY` in the view. CDS views and view entities support no `ORDER BY` at all ([SELECT clauses](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_clauses_v2.htm)); the consumer sorts when it reads the view.
- ❌ Repeating `define view ... as` syntax in subsequent branches (only the very first branch uses the full view header).
- ❌ Writing `INTERSECT` or `EXCEPT` in a DDIC-based `define view` — they exist only in view entities.
- ❌ Writing `INTERSECT ALL` or `EXCEPT ALL` — neither operator has an `ALL` variant.
- ❌ Using `EXCEPT` where "missing" means "no partner for these keys": `EXCEPT` compares whole rows, so any differing element brings a row back. Use a left outer join with `IS NULL` for a key comparison.
- ❌ Expecting duplicates of the first branch to survive an `EXCEPT` (CDS Rule 7.4).

> ⚠️ **Corrected from the original note.** The original list said that `ORDER BY` can appear only once, at the end of the whole union. A CDS view has no `ORDER BY` clause, neither per branch nor at the end.

## Performance Considerations

- `UNION ALL` avoids an implicit sort/de-duplication step — always prefer it when duplicates are not a concern (CDS Rule 4.7).
- `INTERSECT` and `EXCEPT` always remove duplicates, like a plain `UNION`, so they carry the same de-duplication cost.
- Filtering each branch's `WHERE` clause as early as possible (rather than filtering the combined result afterward) lets the database prune rows per source before the union executes (CDS Rule 11.2).

## SAP Best Practices

- Keep exposed column names identical in meaning and type across branches. The names must match anyway; the types and meaning are your responsibility, because the first branch determines the data types.
- Document (via comments or `@EndUserText.label`) what each branch represents, since the combined view hides the origin of each row unless you explicitly add a literal/discriminator column (e.g. `'ORDER' as SourceType`, as in the view entity example).
- A union view can be extended only if its enhancement category includes `#UNION` (CDS Rule 9.3). The same category covers `INTERSECT` and `EXCEPT`.
- Before reaching for `INTERSECT`, `EXCEPT` or `DISTINCT`, check whether duplicates come from a to-many path or join, and fix that cause instead (CDS Rules 4.5 and 7.4).

## Interview Notes

- **Q: What's the difference between `UNION` and `JOIN`?**
  A: `UNION` stacks rows vertically from compatible result sets; `JOIN` combines columns horizontally based on a matching condition.
- **Q: Why would you prefer `UNION ALL` over `UNION`?**
  A: `UNION ALL` skips the duplicate-removal step, which is cheaper — use it whenever duplicate rows are impossible or acceptable.
- **Q: What does a union in a view entity need that a DDIC-based view does not?**
  A: The annotation `@Metadata.ignorePropagatedAnnotations: true`, and matching key elements in every branch.
- **Q: What do `INTERSECT` and `EXCEPT` return, and where can you use them?**
  A: `INTERSECT` returns the distinct rows that are in every result set; `EXCEPT` returns the rows of the first result set that are in no later one. Both work only in view entities, need `@Metadata.ignorePropagatedAnnotations: true`, and have no `ALL` variant.
- **Q: When is a left outer join with `IS NULL` better than `EXCEPT`?**
  A: When "missing" means "no partner for these key fields". `EXCEPT` compares whole rows and needs the same elements in both branches; the join compares only its `ON` fields and can show any field of the first source.

## Related Chapters

- [Join.md](Join.md) — combining columns instead of stacking rows
- [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) — aggregation and filtering patterns that often accompany unions
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#74-remove-duplicates-only-on-purpose-distinct-intersect-and-except-compare-all-columns) — when to remove duplicates with `DISTINCT`, `INTERSECT` and `EXCEPT`
