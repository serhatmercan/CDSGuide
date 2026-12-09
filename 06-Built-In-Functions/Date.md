# Date Functions — `DATS_*` arithmetic and validation

## What is it?

CDS provides built-in functions for date arithmetic and validation — adding/subtracting days or months, computing the number of days between two dates, validating a date, and converting date+time into a timestamp.

## Why is it used?

To perform date calculations (due dates, aging, validity checks) directly in the view, keeping business-date logic consistent and pushed down to the database.

## When should it be used?

Use these whenever a field is *derived* from one or more dates — due dates, day counts, calendar lookups. For actual **factory calendar / working day** logic (skipping weekends and holidays), see the table function example in [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) and [Function.md](Function.md).

## Examples (original notes, with output annotated)

> 📌 **PARTIAL SNIPPET** — element list entries only; they assume a field `ReferenceDate` of type DATS, two fields `GoodsIssueDate` and `LeadTimeDays` in the same view, and an association `_CashFlow` with a field `PaymentDate`. The [activated example](#activated-example) below is complete.

```abap
// Date Functions
// Assume: ReferenceDate = '20241114' (YYYYMMDD)

// Add & Subtract Days
// dats_add_days( date, days, on_error )
dats_add_days(ReferenceDate, 10,  'NULL')    // => 2024-11-24
dats_add_days(ReferenceDate, -10, 'NULL')    // => 2024-11-04

// Add & Subtract Days w/ Projection
// --> $projection.GoodsIssueDate = '20241114'
// --> $projection.LeadTimeDays   = 10
// <-- DueDate = '20241124'
dats_add_days( $projection.GoodsIssueDate, cast( $projection.LeadTimeDays as abap.int4 ), 'FAIL' ) as DueDate

// Add & Subtract Months
// dats_add_months( date, months, on_error )
dats_add_months(ReferenceDate, 2, 'NULL')    // => 2025-01-14
dats_add_months(ReferenceDate, -2, 'NULL')   // => 2024-09-14

// Calculate Between Days
// dats_days_between( date1, date2 )
dats_days_between(ReferenceDate, abap.dats'20241104') // => -10
dats_days_between(ReferenceDate, abap.dats'20241124') // => 10

cast( dats_days_between( $session.system_date,
                         _CashFlow.PaymentDate ) as abap.dec( 10, 2 ) ) as DaysToPayment

// Check Date
// dats_is_valid( date )
dats_is_valid(ReferenceDate) // => 0: False || 1: True
```

> ⚠️ **Corrected from the original note.** Every original call passed `'INITIAL'` as `on_error`. `'INITIAL'` turns an invalid result into `00000000`, which looks like a date; use it only where the consumer reads the initial date as "none" (CDS Rule 5.5). The examples now say what they want: `'NULL'` where a missing result is acceptable, `'FAIL'` for the due date, where an invalid result means broken data. The fields `p_wadat` and `p_valtg` looked like parameters but were fields of the view; they are now `GoodsIssueDate` and `LeadTimeDays` (CDS Rules 2.2 and 2.4). The date literals are typed (CDS Rule 5.2), and the association `TransactionCashFlow` is named `_CashFlow` (CDS Rule 2.3).

> 📝 **Combining a date and a time into a timestamp** uses `dats_tims_to_tstmp`, which takes a genuine time-zone argument. It is documented in full — alongside `tstmp_to_dats`, `tstmp_to_tims` and `abap_system_timezone`, which share the same time-zone/client arguments — in **[Conversion.md](Conversion.md)**, rather than being duplicated here.

## Function Reference

According to the ABAP Keyword Documentation ([date functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_date_functions_v2.htm)), these functions have no optional parameters: every argument is passed, by position.

| Function | Arguments | Result | Purpose |
|---|---|---|---|
| `dats_add_days(date, days, on_error)` | DATS, INT4, literal | DATS | Adds (or, with a negative value, subtracts) days. |
| `dats_add_months(date, months, on_error)` | DATS, INT4, literal | DATS | Adds/subtracts whole months. |
| `dats_days_between(date1, date2)` | DATS, DATS | INT4 | Days from `date1` to `date2`: positive if `date2` is later, negative if it is earlier. |
| `dats_is_valid(date)` | DATS | INT4 | `1` for a valid date, `0` for everything else, including null and the initial value `00000000`. |
| `datn_add_days`, `datn_add_months`, `datn_days_between` | DATN, … | DATN / INT4 | The same calculations for the type `DATN`. They have no `on_error`; an invalid result is an error. |
| `dats_tims_to_tstmp(date, time, tzone, clnt, on_error)` | | DEC(15,0) | Combines a date + time into a timestamp, converting from the given time zone. Documented in [Conversion.md](Conversion.md). |

> ⚠️ **The third parameter of `dats_add_days`/`dats_add_months` is `on_error`, not a time zone.** These functions perform no time-zone conversion. `on_error` is a **literal** of type `CHAR(10)`, its value is **case-sensitive**, and it controls what happens when the calculation produces an invalid date (CDS Rule 5.5):
>
> | Value | Behaviour on error | Use it when |
> |---|---|---|
> | `'FAIL'` | Raises an exception | An invalid date means broken data that must stop the read |
> | `'NULL'` | Returns the null value | The consumer can handle a missing result |
> | `'INITIAL'` | Returns the initial value | The consumer reads `00000000` as "none" |
> | `'UNCHANGED'` | Returns the unmodified value of `date` | The input date is an acceptable fallback |
>
> A genuine time-zone parameter *does* appear in the timestamp conversion functions (`dats_tims_to_tstmp`, `tstmp_to_dats`, …) — see [Conversion.md](Conversion.md). Do not confuse the two.

> ⚠️ **Corrected from the original note.** The note said `on_error` is not case-sensitive. The ABAP Keyword Documentation says the values are case-sensitive: write them in capitals.

> 📝 **`dats_is_valid` return value:** the CDS built-in returns an integer (`0`/`1`), not a boolean type — always compare it explicitly (`dats_is_valid(ReferenceDate) = 1`) rather than treating it as a native boolean, which is exactly the pattern used in [Time.md](Time.md) for `tims_is_valid`.

## Explaining the "Projection" Variant

```abap
dats_add_days( $projection.GoodsIssueDate, cast( $projection.LeadTimeDays as abap.int4 ), 'FAIL' ) as DueDate
```

`$projection.GoodsIssueDate` (goods issue date) and `$projection.LeadTimeDays` (lead time in days) are both fields **already exposed by this same view** — `$projection` lets a calculated field reference other output fields of the view rather than the raw source table fields. View entities allow this in the element list ([reusable expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_reusable_expression_v2.htm)). The result is a computed `DueDate = GoodsIssueDate + LeadTimeDays` days. Note the `cast(... as abap.int4)` — `dats_add_days` expects an `INT4` number of days, so a numeric-but-differently-typed field must be cast first (see [Conversion.md](Conversion.md)). The third argument, `'FAIL'`, stops the read when the due date cannot be calculated.

## Activated Example

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Due dates'

define view entity ZSM_I_DueDates
  as select from zsm_t_funcdemo
{
  key doc_id    as DocumentId,
  key item_no   as ItemNo,
      ref_date  as ReferenceDate,
      lead_days as LeadDays,

      // an invalid due date means broken data: stop the read
      dats_add_days( $projection.ReferenceDate, $projection.LeadDays, 'FAIL' )       as DueDate,

      // the consumer shows no follow-up date when the result is invalid
      dats_add_months( ref_date, abap.int4'1', 'NULL' )                              as FollowUpDate,

      dats_days_between( ref_date, $session.system_date )                            as DaysSinceReference,

      dats_is_valid( ref_date )                                                      as ReferenceDateIsValid
}
```

Each `on_error` value carries a comment that states the decision (CDS Rule 5.5). The test table `zsm_t_funcdemo` holds one field per function family of this chapter; here `ref_date` (DATS) and `lead_days` (INT4).

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo`. The active source was read back and matched on both systems. The table holds no data, so the results in the comments above were not produced by a run.

## Common Mistakes

- ❌ Passing a character string with an invalid date format directly into `dats_add_days`/`dats_days_between` without validating with `dats_is_valid` first — invalid input can cause runtime errors or unexpected results.
- ❌ Treating the third parameter of `dats_add_days`/`dats_add_months` as a time zone — it is `on_error`, and it must be one of the literals listed above.
- ❌ Writing `'INITIAL'` out of habit. The consumer then sees `00000000` and cannot tell it from a real "no date" (CDS Rule 5.5).
- ❌ Writing the `on_error` value in lower case — the values are case-sensitive.
- ❌ Using `as` to declare a type (`... as abap.dec(10,2)`) — in a CDS element list `as` introduces an **alias**. To change the type, wrap the expression in `cast( ... as <type> )` and then alias the result.
- ❌ Forgetting the sign convention: `dats_days_between(date1, date2)` is positive when `date2` is later, so swapping the arguments flips the sign of the result.
- ❌ Treating `dats_is_valid()` as a native boolean instead of comparing it to `1`/`0` explicitly.

## Performance Considerations

- Date functions are lightweight and execute per row — no special performance concerns beyond the general "push logic to the database" principle.
- When combining several date functions in one expression (as in the day-of-week example in [Condition.md](../05-Filtering-and-Parameters/Condition.md)), keep an eye on readability rather than performance — the cost is negligible either way.
- A date function on a field in `WHERE` usually keeps the database from using an index on that field. Measure before relying on it (CDS Rule 11.1).

## SAP Best Practices

- Always validate external/raw date input with `dats_is_valid()` before using it in arithmetic, especially when the source is a character field rather than a proper `abap.dats`.
- Choose `on_error` per element and write the reason next to it (CDS Rule 5.5).
- Use `$session.system_date` (see [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md)) rather than hardcoding "today" logic; where the caller must choose the date, use a key-date parameter (CDS Rule 6.1).

## Interview Notes

- **Q: How do you calculate the number of days between two dates in a CDS view?**
  A: `dats_days_between(date1, date2)`. It is positive when `date2` is later than `date1`.
- **Q: How would you safely add a variable number of lead-time days to a date field that might come in as a different numeric type?**
  A: Cast the lead-time field to `abap.int4` first, then pass it into `dats_add_days(date, cast(days as abap.int4), on_error)`.
- **Q: Which `on_error` value would you choose for a due date?**
  A: It depends on the consumer: `'FAIL'` when an invalid date means broken data, `'NULL'` when the consumer can show "no date". `'INITIAL'` only when `00000000` already means "none".

## Related Chapters

- [Time.md](Time.md) — the equivalent functions for time-of-day values
- [Conversion.md](Conversion.md) — `cast()` and timestamp conversions
- [05-Filtering-and-Parameters/Condition.md](../05-Filtering-and-Parameters/Condition.md) — date functions combined with `CASE`
