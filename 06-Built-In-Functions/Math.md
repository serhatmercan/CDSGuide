# Math Functions — numeric functions and aggregates

## What is it?

CDS provides built-in arithmetic and aggregate functions — absolute value, rounding, ceiling/floor, division variants, modulo, min/max — evaluated directly in the database.

## Why is it used?

To perform numeric transformations and aggregations without pulling raw data into ABAP first — especially valuable for reports/analytics summing large data sets.

## When should it be used?

Use CDS math functions for every calculation that the database can do. Multi-step calculations belong in further view layers. A virtual element is only for what the database cannot compute; the database cannot filter or sort on it, and ABAP SQL reads it as an initial value (CDS Rule 11.5).

> ⚠️ **Corrected from the original note.** The original sent "business logic that depends on many additional factors" to a virtual element with an exit class. That moves the calculation out of the database; keep it in CDS wherever CDS can express it (CDS Rule 11.5).

## Examples (original notes, with output annotated)

> 📌 **PARTIAL SNIPPET** — element list entries only; they assume a DEC field `Amount`, DATS fields `Begda` and `Endda`, and a data source `Pricing` with a quantity field `ConditionQuantity`. The [activated examples](#activated-examples) below are complete.

```abap
// Math Operations in CDS
// Assume: Amount is a DEC(13,3) field with the value 17.856

// Abs: Absolute Value
abs(Amount) as AmountABS    // => 17.856

// Add & Subtract & Multiply
Amount + 10                 // => 27.856
Amount - 10                 // => 7.856
Amount * 10                 // => 178.560

// Ceil: Smallest Whole Number Not Less Than the Argument
ceil(Amount)                // => 18

// Div: Division Rounded to a Whole Number
div(Amount, 5)              // => 17.856 / 5 = 3.5712, rounded to a whole number

// Division: Division w/ Decimal Places
// --> 17.856 / 3 = 5.952, rounded to 2 decimal places
// <-- 5.95
division(Amount, 3, 2) as AmountDiv

// Floor: Largest Whole Number Not Greater Than the Argument
// --> 17.856
// <-- 17
floor(Amount) as AmountFloor

// Max: Find Maximum
max( Begda ) as BeginDate

// Min: Find Minimum
min( Endda ) as EndDate
min( case when Item.Category = abap.char'A' then Item.ValidTo else null end ) as MinDate

// Mod: Returns the Remainder of a Number
mod( cast( ceil(Amount) as abap.int4 ), 5 ) as Remainder // => 3

// Numeric Value: Amount/Quantity Without Its Currency/Unit Key
get_numeric_value(Pricing.ConditionQuantity)

// Round: Rounded To The Given Number of Decimal Places
round(Amount, 1) // => 17.9
round(Amount, 2) // => 17.86
```

> ⚠️ **Corrected from the original note.** Three corrections:
> 1. `mod(ceil(Amount), 5)` does not fit the documented types: `ceil` returns the type of its argument (here DEC), and the first argument of `mod` must be an integer type. The example now casts to `abap.int4` first.
> 2. `div(Amount, 5)` was annotated `=> 3`. The documentation says the result of `DIV` is rounded to a whole number, without naming the rounding mode; 3.5712 rounds to 4 under commercial rounding. Verify in your system which value you get.
> 3. The conditional minimum compared `o.Lictp` with a Customizing value of one particular system and had no `ELSE`. It now uses a neutral category, a typed literal (CDS Rule 5.2) and `else null` (CDS Rule 5.3).
>
> The `Amount` field is now stated as DEC: `ceil`, `floor`, `div` and `division` do not accept CURR or QUAN ([numeric functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_numeric_v2.htm)).

## Function Reference

According to the ABAP Keyword Documentation ([numeric functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_numeric_v2.htm), [GET_NUMERIC_VALUE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_conv_func_unit_curr_v2.htm)):

| Function | Arguments | Result | Purpose |
|---|---|---|---|
| `abs(n)` | integer types, DEC, CURR, QUAN, DECFLOAT16/34, FLTP | type of `n` | Absolute value. |
| `ceil(n)` | DEC, DECFLOAT16/34 | type of `n` | The first whole number greater than or equal to `n`. |
| `floor(n)` | DEC, DECFLOAT16/34 | type of `n` | The largest whole number not greater than `n`. |
| `round(n, pos)` | integer types, DEC, CURR, QUAN, DECFLOAT16/34; `pos` INT1/INT2/INT4 | INT4 for integer `n`, otherwise type of `n` | Rounds to `pos` decimal places; a negative `pos` rounds left of the decimal separator. |
| `div(a, b)` | INT1–INT8, DEC | type with the larger value range | Division, rounded to a whole number. Positive if both signs are equal. `b` must not be 0. |
| `division(a, b, dec)` | INT1–INT8, DEC; `dec` an integer literal ≥ 0 | DEC with `dec` decimal places | Decimal division, rounded to `dec` places. |
| `mod(a, b)` | `a` INT1–INT8, `b` INT1–INT4 | type of `a` | Remainder; can be negative, unlike ABAP's `MOD`. |
| `min(expr)` / `max(expr)` | | type of `expr` | Aggregate minimum/maximum — usable with `GROUP BY` (see [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md)) or over a `CASE` expression. |
| `get_numeric_value(field)` | a field of a data source: CURR, QUAN, DEC, integer, FLTP, DECFLOAT | DECFLOAT34 | The **number of an amount or quantity**, without its currency key or unit, so that it can be used in arithmetic. |

> 📝 **`ceil` and `floor` take exactly one argument.** They return a whole number in the type of the argument — `ceil(17.856)` is `18`, `floor(17.856)` is `17`. There is no decimal-place parameter; if you need rounding to a given number of decimals, that is `round(n, decimals)`. The original notes wrote these as `ceil(Amount, 1)` / `floor(Amount, 1)`, which does not compile.

## Division Without a Zero Divisor

```abap
// the divisor can be 0: return null instead of dividing
case when total <> abap.int4'0'
     then division( pieces, total, abap.int1'2' )
     else null
end as PieceShare
```

Divide integers and decimal numbers with `division` and keep 0 out of every divisor (CDS Rule 5.7). The documentation forbids 0 as the divisor of `div` and of the operator `/` but does not describe what happens at runtime. The `CASE` above never divides by 0, and its `else null` says that "no share" is intended (CDS Rule 5.3). Amounts and quantities are cast to DEC before they are divided (CDS Rule 5.7).

> 📝 The scale of `division` is an INT1 literal. In activation tests in Standard ABAP, `abap.int1'2'` activated, while `abap.int4'2'` failed with `Function DIVISION: Type INT4 of Parameter 3 not supported ( INT1 )`.

## Real Business Example — Aggregated Min/Max with a Condition

```abap
min( case when Item.Category = abap.char'A'
          then Item.ValidTo
          else null
     end ) as MinDate
```

Combines an aggregate function (`min`) with a [`CASE`](../05-Filtering-and-Parameters/Condition.md) expression: only rows of category `A` contribute a value to the `min()`. For every other row the `else null` branch returns null, and `min()` ignores null values — a common pattern for "minimum date, but only among a specific subset of rows." The `else null` gives the same result as a `CASE` without `ELSE`, but it shows that the null is intended (CDS Rule 5.3).

## Activated Examples

The row-level functions and the guarded division:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Measure math'

define view entity ZSM_I_MeasureMath
  as select from zsm_t_funcdemo
{
  key doc_id                                            as DocumentId,
  key item_no                                           as ItemNo,
      measure                                           as Measure,

      abs( measure )                                    as MeasureAbs,
      ceil( measure )                                   as MeasureCeil,
      floor( measure )                                  as MeasureFloor,
      round( measure, abap.int4'1' )                    as MeasureRounded,
      div( measure, abap.int4'5' )                      as MeasureDivFive,
      mod( cast( ceil( measure ) as abap.int4 ), abap.int4'5' ) as CeilRemainder,

      // the divisor can be 0: return null instead of dividing
      case when total <> abap.int4'0'
           then division( pieces, total, abap.int1'2' )
           else null
      end                                               as PieceShare
}
```

The conditional minimum, in an aggregated view:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'First valid-to date by category'

define view entity ZSM_I_FirstValidTo
  as select from zsm_t_funcdemo
{
  key doc_id                                         as DocumentId,

      // only rows of category A count; all others give null, which MIN ignores
      min( case when category = abap.char'A'
                then valid_to
                else null
           end )                                     as FirstValidToCategoryA,

      max( valid_to )                                as LastValidTo
}
group by doc_id
```

> 📝 **Activation record.** Both view entities were activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo` (`measure` DEC(13,3), `pieces` and `total` INT4, `category` CHAR 4, `valid_to` DATS). The active sources were read back and matched on both systems. `div` accepted a DEC argument with decimal places. The table holds no data, so the results in the comments above were not produced by a run. After its literals were typed (CDS Rule 5.2), `ZSM_I_MeasureMath` was activated again in both systems on a recreated test table, and the active source was read back and matched. The same holds for the version with the typed scale `abap.int1'2'` in `division`, which passed the syntax check without messages in both systems.

## Common Mistakes

- ❌ Confusing `div()` (whole-number result) with `division()` (decimal division with a specified precision) — using the wrong one silently drops the decimals.
- ❌ Passing a second argument to `ceil()`/`floor()` — they take one argument and return a whole number. Only `round(n, decimals)` and `division(a, b, decimals)` accept a decimal-place argument.
- ❌ Passing a DEC result to `mod()` — its first argument must be an integer type; cast first.
- ❌ Passing a CURR or QUAN field to `ceil`, `floor`, `div` or `division` — cast it to DEC, or use `get_numeric_value`.
- ❌ Dividing by a field that can be 0 without a `CASE` guard (CDS Rule 5.7).
- ❌ Using `min()`/`max()` without a `GROUP BY` when a per-group result was intended — without grouping, they aggregate over the *entire* result set.

## Performance Considerations

- Aggregate functions (`min`, `max`, `sum`, `avg`, `count`) are pushed down to the database and are typically far more efficient than fetching detail rows and aggregating in ABAP.
- Wrapping fields in multiple nested math functions (as in `mod( cast( ceil(Amount) as abap.int4 ), 5 )`) is fine for correctness but makes the generated SQL harder to read/debug — comment non-obvious formulas.

## SAP Best Practices

- Prefer CDS aggregate functions over ABAP-side `LOOP ... AT` summation whenever possible — this is a core "code-to-data" performance principle.
- Reach for `round(n, decimals)` when you need decimal-place rounding, and `ceil(n)`/`floor(n)` only when you genuinely want a whole number — mixing them up silently changes the scale of a result.
- Guard every divisor that can be 0, and write the `ELSE` of the guard (CDS Rules 5.3 and 5.7).

## Interview Notes

- **Q: What is the difference between `div()` and `division()`?**
  A: `div()` returns a whole number; `division()` returns a decimal number with an explicit number of decimal places.
- **Q: How would you get the minimum date among only a subset of rows using a single aggregate expression?**
  A: Wrap the field in `CASE WHEN <condition> THEN <field> ELSE NULL END` inside the `MIN()`/`MAX()` call, so only matching rows contribute.
- **Q: How do you avoid a division by zero in a CDS view?**
  A: Guard the divisor with `CASE`: divide only when it is not 0, and return null in the `ELSE` branch.

## Related Chapters

- [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md) — `CASE` expressions combined with aggregates
- [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) — `GROUP BY`/`HAVING` with aggregate functions
- [Conversion.md](Conversion.md) — decimal/currency type casting
