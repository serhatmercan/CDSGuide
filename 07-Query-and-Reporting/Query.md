# Querying CDS Views — Filtering, Grouping & Aggregation

> **CDS generation:** Mixed by design. The original examples are DDIC-based `define view`; the activated examples next to them use `define view entity`. The element list `*`, `AVG` and literals differ between the two. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

This chapter collects the core query-shaping clauses available in a CDS view's `SELECT` — field selection, aggregate functions, `GROUP BY`/`HAVING`, `WHERE`, and `DISTINCT` — the same relational toolkit as SQL, expressed in CDS DDL.

## Why is it used?

Every non-trivial CDS view needs to filter, group, or aggregate data at some point — these clauses are the bread and butter of CDS view design.

## When should it be used?

Use these clauses whenever the view needs to expose a filtered, grouped, or summarized subset of the underlying data rather than a 1:1 row copy.

## Field Selection (original notes)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. These examples are DDIC-based views, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

```abap
// Table: zsm_t_salesdoc
// Fields: VBELN, POSNR, AMOUNT, WAERS, ERSDA, MENGE, ZZMENGE, MEINS, BISMT, AUART
@AbapCatalog.sqlViewName: 'ZSM_SQ_SDOCITEM'

define view ZSM_I_SalesDocItem
as select from zsm_t_salesdoc {
    key vbeln,
    key posnr,

    amount
}
```

A basic view exposing a composite key (`vbeln` + `posnr`) and one data field.

> ⚠️ **Corrected from the original note.** The original examples read the table `ZSM_T_001`, used the forbidden SQL view prefix `ZSM_V_` and gave all three views the same name `ZSM_I_001`, so only one of them could exist. The table is now `zsm_t_salesdoc`, the SQL views use `ZSM_SQ_` (CDS Rule 2.5), and the two views have their own names (ABAPGuide Rule 2.6); the second `*` form below is the same view `ZSM_I_SalesDocAll` written another way. The field list also names the currency key `WAERS`, which the amount needs.

> 📝 **Activation record.** `ZSM_I_SalesDocItem` and `ZSM_I_SalesDocAll` (below) were activated in Standard ABAP on the test table `zsm_t_salesdoc`. The active sources were read back and matched. As DDIC-based views, they are verified on-premise only.

### Selecting All Elements

```abap
// All Elements - I: Select All Elements
@AbapCatalog.sqlViewName: 'ZSM_SQ_SDOCALL'

define view ZSM_I_SalesDocAll
as select from zsm_t_salesdoc {
    *
}
```

> 📌 **PARTIAL SNIPPET** — the element list holds only a comment, so this view does not activate as written.

```abap
// All Elements - II: Select All Elements
@AbapCatalog.sqlViewName: 'ZSM_SQ_SDOCALL'

define view ZSM_I_SalesDocAll
as select from zsm_t_salesdoc {
    // Insert All Elements
}
```

> ⚠️ **Corrected from the original note.** The original note presented the second form as a valid way to select all elements. It is not syntax: a comment is not an element, and the empty element list failed activation in Standard ABAP with `Unexpected word "}"`. Read the comment as the place where the ADT code assistance inserts the field list; the name of that assistance depends on your ADT version (verify in your system).

> ⚠️ **`*` exists only in DDIC-based views.** According to the ABAP Keyword Documentation, a DDIC-based view accepts `*` in the element list, but not when the view contains a join or a union ([element list, DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_v1.htm)). A view entity does not accept `*` at all ([element list, view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_v2.htm)): list the elements.

> ⚠️ **Avoid `*` in real views.** Exposing every source field makes the view fragile to future table changes (adding or removing a column changes the view's structure implicitly) and hides which fields are actually intended for consumption. Let ADT insert the explicit field list once, then maintain it.

## Aggregate Functions (original note)

> 📌 **PARTIAL SNIPPET** — `SELECT` body only; prepend a `define view … as` header to make it a DDIC-based view. For a view entity, see the form below.

```abap
// Average & Count & Count(Distinct) & Min & Max & Sum
select from zsm_t_salesdoc {
    vbeln,
    avg(amount)                 as AverageAmount,
    count(*)                    as ItemCount,
    count( distinct amount )    as DistinctAmountCount,
    min(amount)                 as MinAmount,
    max(amount)                 as MaxAmount,
    sum(amount)                 as TotalAmount
}
group by vbeln
```

> ⚠️ **Corrected from the original note.** The original note said the body becomes a view entity just as well. It does not: in a view entity, `AVG` must be written with `AS dtype`, and an aggregated amount needs its currency reference (CDS Rules 7.2 and 3.5). In a DDIC-based view, `AS dtype` is optional and `AVG` without it returns a floating-point number ([aggregate expressions, DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_aggregate_functions_v1.htm)). The table is now `zsm_t_salesdoc`, and the aliases no longer start with `PO`, which suggested purchase orders.

| Function | Purpose |
|---|---|
| `avg(expr)` | Average value. A view entity needs `avg( expr as dtype )` ([AVG AS](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_avg_as_v2.htm)). |
| `count(*)` | Number of rows in the group. |
| `count(distinct expr)` | Number of **distinct** non-null values of `expr` in the group. |
| `min(expr)` / `max(expr)` | Minimum/maximum value. |
| `sum(expr)` | Total. |

> 📝 Any field in the `SELECT` list that is **not** wrapped in an aggregate function must appear in `GROUP BY` — here, `vbeln` is grouped, and all other fields are aggregates over each `vbeln` group (CDS Rule 7.1).

### View Entity Form

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document totals'

define view entity ZSM_I_SalesDocTotals
  as select from zsm_t_salesdoc
{
  key vbeln                                  as SalesDocument,
  key waers                                  as Currency,

      @Semantics.amount.currencyCode: 'Currency'
      avg( amount as abap.curr( 15, 2 ) )    as AverageAmount,
      count(*)                               as ItemCount,
      count( distinct amount )               as DistinctAmountCount,
      @Semantics.amount.currencyCode: 'Currency'
      min( amount )                          as MinAmount,
      @Semantics.amount.currencyCode: 'Currency'
      max( amount )                          as MaxAmount,
      @Semantics.amount.currencyCode: 'Currency'
      sum( amount )                          as TotalAmount
}
group by vbeln,
         waers
having sum( amount ) > abap.curr'100000.00'
```

The currency key `waers` is grouped together with the document, so every total is a sum in one currency (CDS Rule 7.1). A document with items in two currencies gives two rows, so `Currency` is part of the key. `AVG` targets `CURR` with the decimals of `amount`, and every aggregated amount keeps its currency reference (CDS Rule 7.2). The `HAVING` clause, explained [below](#having), compares with a typed `CURR` literal (CDS Rule 5.2). The literal is compared with the stored amount, so with grouping by currency the threshold means a different amount in each currency.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`. The active source was read back and matched on both systems.

## `CASE`/`COALESCE` in the Field List

See [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md) and [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) for the full explanation of these patterns:

> 📌 **PARTIAL SNIPPET** — field list only. The aliases `Cond1`, `Cond2` and `Cond3` refer to pricing condition tables that would be outer-joined in the (omitted) `FROM` clause.

```abap
// Condition: Coalesce (Check If Exist Property I & Property II)
select from zsm_t_salesdoc {
    key vbeln                                                                                                                   as SalesDocument,
    coalesce(menge, zzmenge)                                                                                                    as Quantity,
    coalesce(bismt, '')                                                                                                         as OldMaterialNumber,
    cast(coalesce(coalesce(Cond1.kbetr * Cond1.kpein, Cond2.kbetr * Cond2.kpein), Cond3.kbetr * Cond3.kpein ) as abap.dec(10,2))  as Amount
}
```

The last field nests `coalesce()` three levels deep — a "try the first condition table, then the second, then the third" cascade, a common pricing pattern for picking the first available condition record across several condition tables.

> ⚠️ **Corrected from the original note.** The original aliases named specific condition tables of one system; they are now the neutral `Cond1` to `Cond3`, and the element aliases are CamelCase (CDS Rule 2.2).

> 📝 `COALESCE` only changes a result where an operand can be null, such as a field from the outer-joined side of a join (CDS Rule 5.4). In a view entity, the quantity also needs `@Semantics.quantity.unitOfMeasure` (CDS Rule 3.5).

## `DISTINCT` (original note)

> 📌 **PARTIAL SNIPPET** — `T1` and `T2` stand for any two tables with a common `number` field.

```abap
// Distinct
define view entity ZSM_I_DistinctDemo
  as select distinct from T1
  inner join T2 on T2.number = T1.number
{
  key T1.srfxnr     as FieldI,
      T2.com_idtext as FieldII
}
```

`select distinct` removes duplicate rows from the result **after** the join — useful when a join can legitimately produce repeated combinations that should be collapsed. All columns count, not only the key elements (CDS Rule 7.4). Compare this with `UNION` vs. `UNION ALL` de-duplication semantics (see [03-Data-Modeling/Union.md](../03-Data-Modeling/Union.md)).

> ⚠️ **Corrected from the original note.** The original defined a `root view entity` named `ZSM_I_001`. `root` makes the view the root of a RAP business object and has nothing to do with `DISTINCT`, so it is gone; the view has its own name (ABAPGuide Rule 2.6).

The activated form reads one table and keeps one row per sales document and unit:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document and base unit'

// one row per sales document and unit, however many items share them
define view entity ZSM_I_SalesDocUnit
  as select distinct from zsm_t_salesdoc
{
  key vbeln as SalesDocument,
  key meins as BaseUnit
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`. The active source was read back and matched on both systems.

## Consuming a Table Function

A CDS table function is selected from exactly like a regular view — including passing its parameters — so nothing in this chapter changes when the data source happens to be AMDP-backed.

The worked example, together with the AMDP class that implements it, lives in **[06-Built-In-Functions/Function.md](../06-Built-In-Functions/Function.md)** rather than being repeated here.

## `GROUP BY` with a Composite Key

> 📌 **PARTIAL SNIPPET** — `SELECT` body only.

```abap
// Group By II
select from zsm_t_salesdoc {
    key vbeln,
    key posnr
}
group by vbeln, posnr
```

Without an aggregate, grouping by every element returns each combination once, like `select distinct`. Group only where aggregates follow.

## `WHERE` Conditions (original note)

> ⚠️ **CONCEPTUAL CATALOGUE — the block collects every `WHERE` operator in one place and references data sources that its `FROM` clause does not declare.** It uses `ekko`, `likp`, `vbrk`, `vbap` and the fields `s_fiscyear`/`funcarea`, so it will not activate as written. Take the operators, not the statement; the activated view entity form follows below.

```abap
// Where Condition
select from zsm_t_salesdoc {
    key vbeln,

    meins
}
where meins =  'ST'
  and auart <> 'ZTST'
  and ersda =  $session.system_date
  and s_fiscyear = left( $session.system_date, 4 )
  and ( ekko.bsart like 'ZA%' or ekko.bsart like 'ZB%' )
  and not( likp.vbeln is null and vbrk.sfakn = '' )
   or vbap.matnr between '000000000000005000' and '000000000000006999'
   or vbrk.vbeln is null
   or funcarea is not initial
```

This example demonstrates the full range of `WHERE` operators: `=`, `<>`, `LIKE` (with `%` wildcard), `BETWEEN`, `IS NULL`/`IS NOT NULL`, `IS INITIAL`/`IS NOT INITIAL`, `NOT (...)`, parenthesized groups, and combining `AND`/`OR`.

> ⚠️ **Corrected from the original note.** The original compared with document type values of one particular system; they are now the placeholders `ZTST`, `ZA%` and `ZB%`.

> 📝 **`IS INITIAL` is not `IS NULL`.** `IS [NOT] INITIAL` tests whether the operand holds the initial value of its built-in dictionary type; `IS [NOT] NULL` tests whether there is no value at all (typically the unmatched side of an outer join). They are different tests and must not be substituted for one another. `IS [NOT] INITIAL` is available in both DDIC-based views and view entities, but the operand may not have certain types, among them `CLNT`, `STRING`, `RAW`, `RAWSTRING`, `DECFLOAT16`/`DECFLOAT34`, `DATN`, `TIMN` and `UTCL` ([IS INITIAL](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cond_expr_initial_v2.htm)). In a view entity it is not allowed in `HAVING` (CDS Rule 7.3). Whether it is allowed in join and association `ON` conditions, as an earlier version of this note said, could not be confirmed for this guide; verify in your system.

> ⚠️ **Operator precedence trap:** `AND` binds tighter than `OR`, and `NOT` tighter than both ([conditional expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_conditional_expression_v2.htm)). In the snippet above, the conditions after the first `or` are **not** grouped with the earlier `AND` chain unless explicitly parenthesized — as written, this `WHERE` clause evaluates as `(meins = 'ST' AND auart <> 'ZTST' AND ... AND NOT(...)) OR (vbap.matnr BETWEEN ...) OR (vbrk.vbeln IS NULL) OR (funcarea IS NOT INITIAL)`. If the intent was for *all* conditions to apply together, wrap the entire `OR` chain in its own parentheses, or restructure with explicit grouping. This is one of the most common real-world CDS bugs — always add parentheses when mixing `AND` and `OR` in the same `WHERE` clause, even when operator precedence would technically produce the intended result, purely for readability and to avoid future mistakes when the condition is edited.

### View Entity Form

The same operators on one table, with every `OR` group in parentheses and typed literals (CDS Rule 5.2):

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Filtered sales document items'

define view entity ZSM_I_SalesDocFilter
  as select from zsm_t_salesdoc
{
  key vbeln as SalesDocument,
  key posnr as SalesDocumentItem,
      auart as SalesDocumentType,
      matnr as Material,
      meins as BaseUnit
}
where
      meins = abap.unit'ST'
  and auart <> abap.char'ZTST'
  and ersda = $session.system_date
  and gjahr = left( $session.system_date, 4 )
  and (
         auart like 'ZA%'
      or auart like 'ZB%'
  )
  and (
         matnr between abap.char'000000000000005000' and abap.char'000000000000006999'
      or fkber is not initial
  )
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`. The active source was read back and matched on both systems.

Where the two generations differ, according to the ABAP Keyword Documentation ([WHERE, view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_where_clause_v2.htm), [WHERE, DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_where_clause_v1.htm)):

- In a view entity, the left side of a comparison may be a built-in function or a cast; in a DDIC-based view it must be a field of a data source.
- A view entity accepts typed literals; a DDIC-based view accepts a domain prefix on a literal instead.
- In a view entity, the `WHERE` condition must not start with a parenthesis. The example starts with `meins` for that reason.

Both generations want the `LIKE` pattern as a character literal, with `%` for any string and `_` for one character; `ESCAPE` takes a one-character literal ([LIKE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cond_expr_like_v2.htm)).

## `HAVING`

> 📌 **PARTIAL SNIPPET** — the `HAVING` clause on its own; it follows the `GROUP BY` of an aggregating view.

```abap
// Having Sum
having sum( amount ) > abap.curr'100000.00'
```

`HAVING` filters **after** aggregation — use it to filter on aggregate results (like `SUM`, `COUNT`) where a plain `WHERE` (which filters rows *before* grouping) cannot be used. The view entity [`ZSM_I_SalesDocTotals`](#view-entity-form) above uses this clause. In a view entity, `HAVING` supports neither `BETWEEN` nor `IS INITIAL` (CDS Rule 7.3).

## `WHERE` vs. `HAVING`

| | `WHERE` | `HAVING` |
|---|---|---|
| Applied | Before grouping/aggregation | After grouping/aggregation |
| Can reference aggregate functions | ❌ No | ✅ Yes |
| Typical use | Filtering individual rows | Filtering groups (e.g. "only groups where SUM > X") |

## Common Mistakes

- ❌ Mixing `AND`/`OR` without parentheses and assuming the "obvious" grouping — always parenthesize explicitly (see the warning above).
- ❌ Using `*` in views meant for long-term consumption, or in a view entity, which does not accept it.
- ❌ Writing `avg( amount )` without `AS dtype` in a view entity, or dropping the currency reference of an aggregated amount (CDS Rule 7.2).
- ❌ Trying to filter an aggregate value with `WHERE` instead of `HAVING`.
- ❌ Forgetting that every non-aggregated field in the SELECT list must appear in `GROUP BY`.
- ❌ Summing amounts without grouping by their currency (CDS Rule 7.1).

## Performance Considerations

- Filter as early as possible: conditions in `WHERE` (applied before aggregation) are typically cheaper than the equivalent logic pushed into `HAVING` (CDS Rule 7.3).
- `COUNT(DISTINCT ...)` is more expensive than `COUNT(*)` — use it only when true distinct counting is required.
- Excessive `LIKE '%...%'` (leading wildcard) patterns prevent index usage and can force full table scans on large tables.

## SAP Best Practices

- Always parenthesize mixed `AND`/`OR` conditions, even when precedence would technically resolve correctly — future maintainers (including yourself) will thank you.
- Prefer an explicit field list over `*`.
- Name every aggregate and group by every other element, the currency or unit included (CDS Rule 7.1).
- Use `HAVING` only for aggregate filtering; keep all row-level filtering in `WHERE` (CDS Rule 7.3).
- Use `DISTINCT` only on purpose; duplicates usually point to a join or path that needs fixing (CDS Rule 7.4).

## Interview Notes

- **Q: What's the difference between `WHERE` and `HAVING`?**
  A: `WHERE` filters individual rows before grouping and cannot reference aggregate functions; `HAVING` filters groups after aggregation and can reference aggregates like `SUM`/`COUNT`.
- **Q: Why should `SELECT *` be avoided in CDS views?**
  A: It makes the view's structure implicitly dependent on the underlying table's current columns, so table changes can unexpectedly break or change consumers. View entities do not accept `*` at all.
- **Q: What changes for `AVG` when a DDIC-based view becomes a view entity?**
  A: The view entity needs `AVG( arg AS dtype )`; for an amount, the target type is `CURR` with the same decimals, and the result keeps the currency reference.

## Related Chapters

- [Report.md](Report.md) — displaying query results via ALV
- [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md) — `CASE` expressions in depth
- [03-Data-Modeling/Union.md](../03-Data-Modeling/Union.md) — `DISTINCT`-like de-duplication via `UNION`
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#7-aggregation-and-set-operations) — the rules for aggregation, `HAVING` and `DISTINCT`
