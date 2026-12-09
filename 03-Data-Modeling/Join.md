# Joins — inner, outer and cross joins

> **CDS generation:** These examples use classic `define view` syntax because the concept is common in existing productive SAP landscapes. The join types are the same in `define view entity`; there the view header differs, and an inner or left outer join can also carry a cardinality (CDS Rule 4.2). See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

A `JOIN` combines rows from two data sources (tables or CDS views) based on a matching condition, and — unlike an association — is **always executed** as part of the view's generated SQL.

## Why is it used?

- To combine data from multiple tables that must **always** appear together in the result (e.g. purchase order header + item).
- To implement fallback logic across several tables using `LEFT OUTER JOIN` + `CASE`/`COALESCE`.

## When should it be used?

Use a join when the related data is **mandatory** for every consumer of the view. If the relationship is optional or only needed by some consumers, prefer an [association](Association.md) instead — it avoids the join cost when unused (CDS Rule 4.1).

## Join Types (original notes, with explanations)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The examples are DDIC-based views, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

DDIC-based views support inner joins, left and right outer joins and cross joins ([joins in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_joined_data_source_v1.htm)).

### Cross Join

> The cross join is a join operation that produces the Cartesian product of two tables.

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_POCROSS'

define view ZSM_I_PoCrossJoin
  as select from ekko
  cross join ekpo
  {
    ekko.ebeln as PurchaseOrder,
    ekpo.ebelp as PurchaseOrderItem
  }
```

> ⚠️ **Corrected from the original note.** The original snippet wrote `cross join ekpo on ekpo.ebeln = ekko.ebeln`. A `CROSS JOIN` takes **no** `ON` condition — it multiplies every row of the left table with every row of the right table. The `on` clause has been removed above so the example is a genuine Cartesian product. If you need matched rows instead, use `inner join` (below). Use a cross join only when that combination is the point (CDS Rule 4.8).

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_POCROSS` exists. As a DDIC-based view on the SAP tables `EKKO` and `EKPO`, it is verified on-premise only (CDS Rule 14.2). The same holds for the inner, left outer and right outer join examples below (`ZSM_SQ_POINNER`, `ZSM_SQ_POLEFT`, `ZSM_SQ_PORIGHT`).

### Inner Join

> The inner join is a join operation that produces the result of the intersection of two tables.

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_POINNER'

define view ZSM_I_PoInnerJoin
  as select from ekko
  inner join ekpo on ekpo.ebeln = ekko.ebeln
  {
    ekko.ebeln as PurchaseOrder,
    ekpo.ebelp as PurchaseOrderItem
  }
```

Only rows that have a match in **both** `ekko` (PO header) and `ekpo` (PO item) are returned.

### Left Outer Join

> The left outer join is a join operation that produces the result of the intersection of two tables, plus all the rows from the left table that do not have a match in the right table.

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_POLEFT'

define view ZSM_I_PoLeftJoin
  as select from ekko
  left outer join ekpo on ekpo.ebeln = ekko.ebeln
  {
    ekko.ebeln as PurchaseOrder,
    ekpo.ebelp as PurchaseOrderItem
  }
```

All `ekko` rows are kept, even if there is no matching `ekpo` row (the `ekpo` fields would be `NULL` in that case).

### Left Outer Join — Fallback with `CASE WHEN`

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_STOCKCASE'

define view ZSM_I_StockCaseFallback
  as select from zsm_t_matloc as T1
  left outer join zsm_t_countqty as T2 on T2.matnr = T1.matnr and T2.lgort = T1.lgort
  left outer join zsm_t_bookqty  as T3 on T3.matnr = T1.matnr and T3.lgort = T1.lgort
  {
    T1.matnr                                  as MaterialNumber,
    case when T2.menge is null then T3.menge
         else T2.menge
     end                                      as Quantity
  }
```

A classic "prefer table T2, fall back to T3" pattern: if `T2.menge` is not found (i.e. `NULL` after the left outer join), use `T3.menge` instead.

> 📝 The original note read three numbered tables (`ZSM_T_001` to `ZSM_T_003`). The example now reads test tables with descriptive names: `zsm_t_matloc` (material and storage location), `zsm_t_countqty` (counted quantity) and `zsm_t_bookqty` (book quantity), each with the fields `matnr`, `lgort` and, in the two quantity tables, `menge`.

> 📝 **Activation record.** This view was activated in Standard ABAP, on the three test tables above. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_STOCKCASE` exists. DDIC-based views are verified on-premise only (CDS Rule 14.2).

### Left Outer Join — Fallback with `COALESCE`

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_STOCKCOAL'

define view ZSM_I_StockCoalesce
  as select from zsm_t_matloc    as T1
  left outer join zsm_t_countqty as T2 on T2.matnr = T1.matnr and T2.lgort = T1.lgort
  left outer join zsm_t_bookqty  as T3 on T3.matnr = T1.matnr and T3.lgort = T1.lgort
  {
    T1.matnr                    as MaterialNumber,
    coalesce(T2.menge,T3.menge) as Quantity
  }
```

`COALESCE(a, b)` returns the first non-`NULL` value — a shorter equivalent of the `CASE WHEN ... IS NULL` pattern above. Prefer `COALESCE` for simple "use this, otherwise that" fallbacks; reserve `CASE WHEN` for conditions beyond a plain null-check (see [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md)).

> 📝 **Activation record.** This view was activated in Standard ABAP, on the same test tables. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_STOCKCOAL` exists. DDIC-based views are verified on-premise only (CDS Rule 14.2).

### Right Outer Join

> The right outer join is a join operation that produces the result of the intersection of two tables, plus all the rows from the right table that do not have a match in the left table.

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_PORIGHT'

define view ZSM_I_PoRightJoin
  as select from ekko
  right outer join ekpo on ekpo.ebeln = ekko.ebeln
  {
    ekko.ebeln as PurchaseOrder,
    ekpo.ebelp as PurchaseOrderItem
  }
```

> 📝 `RIGHT OUTER JOIN` is supported but rarely used in practice — it's usually clearer to swap the `FROM`/join order and use `LEFT OUTER JOIN` instead, so the "driving" table always appears first.

## Join Type Comparison

| Join Type | Rows Returned |
|---|---|
| `INNER JOIN` | Only matching rows from both sides |
| `LEFT OUTER JOIN` | All rows from the left side + matches from the right (unmatched right fields = `NULL`) |
| `RIGHT OUTER JOIN` | All rows from the right side + matches from the left (unmatched left fields = `NULL`) |
| `CROSS JOIN` | Cartesian product — every row of A × every row of B (no `ON` condition) |

## Common Mistakes

- ❌ Writing `CROSS JOIN ... ON ...` — a cross join takes no `ON` condition. If you need a matching condition, you want `INNER JOIN` (CDS Rule 4.8).
- ❌ Chaining many `LEFT OUTER JOIN`s and forgetting that any field from the joined table can now be `NULL` — always handle with `COALESCE`/`CASE WHEN` where a non-null default matters.
- ❌ Joining on a non-indexed field, causing full table scans on large tables.
- ❌ Numbering views (`ZSM_I_001`) instead of naming them by what they hold (CDS Rule 2.1).

## Performance Considerations

- Every join in the data source is **always executed**, regardless of whether the joined fields are consumed — unlike associations. Only add a join when the data is genuinely needed for every consumer (CDS Rule 4.1).
- Join order and join fields matter for HANA's optimizer; join on **key fields** wherever possible.
- Multiple `LEFT OUTER JOIN`s to fetch "the first available value" (as in the fallback examples) can sometimes be replaced by an association with a filter — evaluate whether an association is more appropriate, and measure before you change the view (CDS Rule 11.1).

## SAP Best Practices

- Alias every source table (`as T1`, `as T2`) once more than one table is involved — improves readability and avoids ambiguous field errors.
- Give every element a CamelCase alias (`ekko.ebeln as PurchaseOrder`), so the view does not expose technical field names.
- Use `LEFT OUTER JOIN` (not `RIGHT OUTER JOIN`) as the default outer join style, keeping the "main" entity on the left for readability.
- Reach for an [association](Association.md) instead of a join whenever the relationship is optional (CDS Rule 4.1).

## Interview Notes

- **Q: When would you use a join instead of an association in a CDS view?**
  A: When the joined data is mandatory for every consumer and must always appear in the query result — associations are lazily resolved and won't execute unless explicitly used.
- **Q: What's the difference between `COALESCE` and `CASE WHEN ... IS NULL`?**
  A: `COALESCE` is a concise built-in for "return the first non-null value"; `CASE WHEN` is needed when the condition is more complex than a null check.

## Related Chapters

- [Association.md](Association.md) — the lazy alternative to joins
- [Union.md](Union.md) — combining result sets vertically instead of horizontally
- [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md) — `CASE`/`COALESCE` in depth
