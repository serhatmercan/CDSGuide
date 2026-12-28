# Conditions — `CASE` Expressions

## What is it?

`CASE` is CDS's conditional expression, equivalent to SQL `CASE WHEN` — it evaluates conditions in order and returns a value for the first one that's true (with an optional `ELSE` fallback).

## Why is it used?

- To derive a new field from one or more existing fields based on business rules (status text, categorization, sign flipping).
- To push conditional/branching logic down to the database instead of post-processing in ABAP.

## When should it be used?

Use `CASE` whenever a field's value depends on a condition more complex than a simple null-check (for null-checks, prefer `COALESCE` — see [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) and CDS Rule 5.3).

## Two Forms of `CASE`

| Form | Syntax | When to use |
|---|---|---|
| **Simple CASE** | `case <expr> when <value> then ... else ... end` | Comparing one expression against a list of discrete values. |
| **Searched CASE** | `case when <condition> then ... else ... end` | Arbitrary boolean conditions (ranges, combined conditions). |

Both forms return null when no `WHEN` matches and there is no `ELSE`. Write the `ELSE` anyway, even as `else null`, so the reader sees that the fallback was intended (CDS Rule 5.3).

## Examples (original notes)

> 📌 **PARTIAL SNIPPET** — single `CASE` expressions as they would appear in an element list; the data source and the other elements are missing. The [activated example](#activated-example) below shows three of them in a complete view entity.

### Simple CASE — Day of the Week

```abap
// Case w/ Date + Mod: Get the Day of the Week for a Given Date
// Note: The 'dats_days_between' Function is used to Calculate the Number of Days Between Two Dates
case mod( dats_days_between( cast( '20241230' as abap.dats ), $projection.DueDate ), 7 )
    when 0 then 'Monday'
    when 1 then 'Tuesday'
    when 2 then 'Wednesday'
    when 3 then 'Thursday'
    when 4 then 'Friday'
    when 5 then 'Saturday'
    when 6 then 'Sunday'
    else null
end as DayOfWeek
```

This combines a **simple CASE** with the [Date](../06-Built-In-Functions/Date.md) function `dats_days_between` and the [Math](../06-Built-In-Functions/Math.md) function `mod`: it computes the number of days since a known Monday (`2024-12-30`), takes the remainder modulo 7, and maps the remainder to a weekday name.

> ⚠️ **Corrected from the original note.** The original used `2025-01-01` as the reference Monday, but 1 January 2025 is a Wednesday, so every weekday came out two days off. The reference date is now Monday, 30 December 2024. The original also had no `ELSE`; `else null` now states the fallback (CDS Rule 5.3), and the element reads `$projection.DueDate` instead of `$projection.due_date`, following the CamelCase alias (CDS Rule 2.2).

> ⚠️ `dats_days_between( date1, date2 )` is negative when `date2` lies before `date1`, and `mod` keeps that sign ([date functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_date_functions_v2.htm), [numeric functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_numeric_v2.htm)). For a due date before the reference date, the remainder is between −6 and −1, matches no `WHEN` and returns null. Choose a reference date before every date the view will see.

> 📝 `$projection.DueDate` reuses an element of the same element list. View entities allow this in the element list, but not in `WHERE`, `GROUP BY` or `HAVING` ([reusable expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_reusable_expression_v2.htm)). For DDIC-based views the documentation does not state it; verify in your system.

### Simple CASE — Sign Flipping by Indicator

```abap
// Case w/ Indicator: Get the Indicator Value
case matdoc.shkzg
   when 'H' then - matdoc.menge
   when 'S' then matdoc.menge
   else null
end as Quantity
```

A very common MM/FI pattern: `shkzg` ("debit/credit indicator") is `H` (Haben/Credit) or `S` (Soll/Debit); the quantity is negated for one and kept positive for the other so that summing `Quantity` gives a correct net movement.

> ⚠️ **Corrected from the original note.** The original had no `else` branch and called the resulting null "acceptable". The result is the same, but the guide states the fallback explicitly as `else null` (CDS Rule 5.3), so that a reader knows the gap is intended. The unary `+` before `matdoc.menge` was dropped; it changes nothing. A quantity element also needs its unit reference (CDS Rule 3.5), as in the activated example.

### Simple CASE — Unit of Measure Flag

```abap
// Case w/ String: Get the Unit of Measure
case mara.meins
    when 'ST' then 'X'
    else ''
end as IsPieceUnit
```

A simple two-way flag: `'X'` if the base unit is "piece" (`ST`), blank otherwise. The alias `UOM` was renamed to `IsPieceUnit` (CDS Rule 2.2).

### Nested CASE — Status Logic

```abap
// Condition: Case
coalesce( Item.quantity, Item.fallback_quantity ) as Quantity,

case Item.billing_status
     when 'P' then 'Paid'
     when ' ' then
        case Item.delivery_status
            when 'D' then 'Delivered'
            when ' ' then 'Open'
            else Item.delivery_status
        end
     else Item.billing_status
 end                                               as Status
```

`CASE` expressions can be **nested** — here, when `billing_status` is blank, a second `CASE` inspects `delivery_status` to derive a more specific status text. This mirrors how classic ABAP nested `IF`/`CASE` logic is expressed declaratively in CDS.

> ⚠️ **Corrected from the original note.** The original was headed "Searched CASE", but both status `CASE` expressions are simple ones. It also selected from `ZSM_T_001` with an opening brace and no `define` statement, read every field through an alias `T1` that was never declared, and wrote `case when T1.menge is null then T1.zzmenge else T1.menge end`, which is the fallback that `COALESCE` exists for (CDS Rule 5.3). The snippet now keeps the element list only, uses one declared alias `Item` with neutral field names, and writes the fallback as `COALESCE`.

## Activated Example

The day-of-week, sign-flip and status expressions in one view entity, on a test table `zsm_t_matmove` (fields `doc_id`, `item_no`, `due_date`, `debit_credit`, `quantity` with the unit reference `unit`, `billing_status`, `delivery_status`):

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material movement'

define view entity ZSM_I_MaterialMovement
  as select from zsm_t_matmove
{
  key doc_id   as DocumentId,
  key item_no  as ItemNo,
      due_date as DueDate,

      // 2024-12-30 is a Monday; due dates before it give a negative remainder
      // the cast fixes the length at 9, the longest name, whatever length the CASE gets
      cast(
        case mod( dats_days_between( abap.dats'20241230', $projection.DueDate ), abap.int4'7' )
          when abap.int4'0' then abap.char'Monday'
          when abap.int4'1' then abap.char'Tuesday'
          when abap.int4'2' then abap.char'Wednesday'
          when abap.int4'3' then abap.char'Thursday'
          when abap.int4'4' then abap.char'Friday'
          when abap.int4'5' then abap.char'Saturday'
          when abap.int4'6' then abap.char'Sunday'
          else null
        end as abap.char( 9 ) ) as DayOfWeek,

      @Semantics.quantity.unitOfMeasure: 'Unit'
      case debit_credit
        when abap.char'H' then - quantity
        when abap.char'S' then quantity
        else null
      end      as SignedQuantity,
      unit     as Unit,

      case billing_status
        when abap.char'P' then abap.char'Paid'
        when abap.char' ' then
          case delivery_status
            when abap.char'D' then abap.char'Delivered'
            when abap.char' ' then abap.char'Open'
            else delivery_status
          end
        else billing_status
      end      as Status
}
```

The `cast` to `abap.char( 9 )` makes the length of `DayOfWeek` explicit, because the ABAP Keyword Documentation checked does not say how long a `CASE` result is when its character branches have different lengths, here 6 to 9 characters.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_matmove`. The active source was read back and matched on both systems. The weekday mapping was checked against the calendar, not against data: the test table holds no rows. After its literals were typed (CDS Rule 5.2), it was activated again in both systems on recreated test tables, and the active source was read back and matched. The same holds for the version with the `cast` around the weekday `CASE`, which passed the syntax check without messages in both systems.

## Common Mistakes

- ❌ Omitting `ELSE` when a fallback value is actually needed — an unmatched row silently becomes `NULL`, which can break downstream `NOT NULL` assumptions or UI rendering. Write the `ELSE` even when null is the intended fallback (CDS Rule 5.3).
- ❌ Taking a reference date for a weekday calculation on trust. Check it against a calendar; the original note's "Monday" was a Wednesday.
- ❌ Deeply nesting `CASE` expressions until they become unreadable — move a long value list into a mapping table that the view joins, or split the logic across view layers. Do not move it into a virtual element: the database cannot calculate, filter or sort it, and ABAP SQL reads it as an initial value (CDS Rule 11.5).
- ❌ Using `CASE ... IS NULL ... ELSE ...` for a plain fallback where `COALESCE` would be shorter and clearer (see [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) and CDS Rule 5.3).

> ⚠️ **Corrected from the original note.** The original list offered a virtual element as a way out of deep `CASE` nesting. A virtual element is calculated outside the database, so it only fits what CDS SQL cannot express (CDS Rule 11.5).

## Performance Considerations

- `CASE` expressions execute per row on the database — cheap compared to fetching the data first and branching in ABAP, but avoid extremely long `WHEN` chains on very large tables; consider a lookup/mapping table with a join instead if the list grows beyond a handful of values.
- A `CASE` result in `WHERE` usually stops the database from using an index on the underlying field. Measure before and after (CDS Rule 11.1). A join's ON condition cannot contain a `CASE` expression at all (CDS Rule 4.8).

## SAP Best Practices

- Prefer **searched CASE** for range/boolean conditions, **simple CASE** for discrete value mapping — pick whichever reads more naturally for the specific comparison.
- Always consider whether an `ELSE` is needed, even if only to explicitly return a sentinel value (e.g. `''` or `'UNKNOWN'`) instead of `NULL`. Write `null` only as `else null`; in a `THEN` branch it does not activate (CDS Rule 5.3).

## Interview Notes

- **Q: What's the difference between simple and searched `CASE`?**
  A: Simple `CASE` compares one expression against a list of discrete values (`case x when 1 then ...`); searched `CASE` evaluates independent boolean conditions (`case when x > 10 then ...`).
- **Q: What happens if no `WHEN` matches and there's no `ELSE`?**
  A: The expression evaluates to `NULL`.
- **Q: When do you use `COALESCE` instead of `CASE`?**
  A: When a missing value only needs a replacement: `coalesce( a, b )` returns `b` if `a` is null. Use `CASE` when the value depends on conditions.

## Related Chapters

- [Parameters.md](Parameters.md) — parameters often used inside `CASE`/`WHERE` conditions
- [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) — `COALESCE` as a shorthand for the simplest `CASE` pattern
- [06-Built-In-Functions/Date.md](../06-Built-In-Functions/Date.md) — `dats_days_between` and the other date functions
- [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) — `CASE`/`COALESCE` used alongside `WHERE`, `GROUP BY`, and aggregation
