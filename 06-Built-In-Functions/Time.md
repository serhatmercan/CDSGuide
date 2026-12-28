# Time Functions — `TIMS_IS_VALID` and `TIMS_TO_TIMN`

## What is it?

CDS provides built-in functions to validate and convert time-of-day (`TIMS`) values, complementing the date functions in [Date.md](Date.md).

## Why is it used?

To safely validate and normalize time values coming from potentially inconsistent source data (e.g. `999999` used as a sentinel/placeholder rather than a real time).

## When should it be used?

Use `tims_is_valid` whenever a time field's input cannot be trusted to always be a genuine `HHMMSS` value, before performing further time arithmetic or display formatting.

## Examples (original notes, with output annotated)

> 📌 **PARTIAL SNIPPET** — a `WHERE` condition and one element; they assume a data source with the alias `Main` and a TIMS field `DocumentTime`. The [activated example](#activated-example) below is complete.

```abap
// Validation: Return => (0 = Invalid || 1 = Valid)
tims_is_valid( Main.DocumentTime ) = abap.int4'1'

// Validation & Conversion
// --> '123456' || '999999' || NULL
// <--  123456  ||  000000  || 000000
case when tims_is_valid( Main.DocumentTime ) = abap.int4'1'
     then tims_to_timn( Main.DocumentTime, 'FAIL' )
     else tims_to_timn( abap.tims'000000', 'FAIL' )
end as ConvertedDocumentTime
```

> ⚠️ **Corrected from the original note.** The original wrote `cast( '000000' as abap.tims )` and the untyped literal `1`; both are typed literals now (CDS Rule 5.2). It also passed `'NULL'` as `on_error`. The `CASE` has already checked the time, so a conversion error cannot come from the data; `'FAIL'` makes such an error visible instead of turning it into null.

## Function Reference

| Function | Arguments | Result | Purpose |
|---|---|---|---|
| `tims_is_valid(time)` | TIMS | INT4 | `1` for a valid time (`000000`–`235959`), `0` for everything else, including null and values such as `999999` ([time functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_time_functions_v2.htm)). |
| `tims_to_timn(tims, on_error)` | TIMS, literal | TIMN | Converts a value from the ABAP `TIMS` representation to the `TIMN` type. |
| `tims_from_timn(timn, on_null)` | TIMN, literal | TIMS | The way back from `TIMN` to `TIMS`. |

`tims_to_timn` and `tims_from_timn` are documented with the date and time conversions ([date/time conversions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_date_time_conversions_v2.htm)). Their `on_error` and `on_null` arguments are literals with the case-sensitive values `'FAIL'`, `'NULL'` and `'INITIAL'`; there are no optional parameters.

> 📝 **`tims_to_timn` is a type conversion, not a formatter.** It moves a value from the ABAP `TIMS` representation (a six-character `HHMMSS` field) to the `TIMN` type, which maps to the database's native time type. Its second parameter is `on_error` — the same error-handling concept used by the date functions in [Date.md](Date.md) — not a display mode.

> 📝 CDS has no dedicated function for the current time of day, but it can be derived: `tstmp_current_utctimestamp()` returns the current UTC timestamp, and `tstmp_to_tims()` returns the time of a timestamp in a time zone, for example the one from `abap_system_timezone()` ([Conversion.md](Conversion.md)). The second view of the [activated example](#activated-example) nests them. The other way is a parameter annotated with `@Environment.systemField: #SYSTEM_TIME`, which ABAP SQL fills with the system time (CDS Rule 6.2); that can differ from the time in the time zone you pass to `tstmp_to_tims()`.

## Explaining the Pattern

The combined `CASE` + `tims_is_valid` pattern is a defensive-programming idiom: rather than letting an invalid sentinel time (`999999`, often used in legacy interfaces to mean "no time recorded") flow downstream and break formatting or comparisons, the view explicitly checks validity first and substitutes a safe default (`000000`) when the source value isn't a real time.

The `ELSE` branch also catches null: `tims_is_valid` returns `0` for null, so a missing time becomes `000000` as well.

## Activated Example

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Document time'

define view entity ZSM_I_DocumentTime
  as select from zsm_t_funcdemo
{
  key doc_id   as DocumentId,
  key item_no  as ItemNo,
      doc_time as DocumentTime,

      tims_is_valid( doc_time ) as DocumentTimeIsValid,

      // the CASE has already checked the time, so a conversion error is a bug
      case when tims_is_valid( doc_time ) = abap.int4'1'
           then tims_to_timn( doc_time, 'FAIL' )
           else tims_to_timn( abap.tims'000000', 'FAIL' )
      end                       as ConvertedDocumentTime
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo` (field `doc_time` of type TIMS). The active source was read back and matched on both systems. The table holds no data, so the conversions were not run.

The current time of day, derived from the current UTC timestamp in the system time zone:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Current time of day'

define view entity ZSM_I_CurrentTime
  as select from zsm_t_funcdemo
{
  key doc_id  as DocumentId,
  key item_no as ItemNo,

      tstmp_to_tims( tstmp_current_utctimestamp(),
                     // no system time zone: null, which makes the time null too
                     abap_system_timezone( $session.client, 'NULL' ),
                     $session.client,
                     // an invalid timestamp gives no time; the consumer shows it empty
                     'NULL' )   as CurrentTime
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo`, and passed the syntax check without messages. The active source was read back and matched on both systems. Nothing was read, so no time was produced.

## Common Mistakes

- ❌ Feeding a raw, unvalidated `TIMS` field straight into time arithmetic or display logic — if the source system uses `999999`/other sentinels for "unknown," downstream calculations can silently produce nonsense.
- ❌ Treating `tims_is_valid()` as returning a native boolean rather than the integer `0`/`1` it actually returns.
- ❌ Writing an `on_error` value in lower case — the values are case-sensitive.

## Performance Considerations

- Time validation/conversion functions are lightweight, row-level operations — no meaningful performance concern beyond normal `CASE` evaluation cost.

## SAP Best Practices

- Always validate time fields coming from legacy/interface tables with `tims_is_valid()` before using them, exactly as with `dats_is_valid()` for dates (see [Date.md](Date.md)).
- Keep the "invalid → default" substitution logic consistent across views that read the same source field, so the same input always normalizes to the same output.
- Choose `on_error` deliberately, as for the date functions (CDS Rule 5.5).

## Interview Notes

- **Q: Why would a CDS view need to validate a time field before using it?**
  A: Legacy or interface data sometimes stores sentinel values (like `999999`) instead of a real time to indicate "not recorded" — using them directly in time arithmetic can produce invalid or misleading results, so `tims_is_valid()` is checked first.
- **Q: How do you get the current time of day into a CDS view?**
  A: Either derive it with `tstmp_to_tims( tstmp_current_utctimestamp(), … )` in a chosen time zone, or pass it as a parameter with `@Environment.systemField: #SYSTEM_TIME`, which ABAP SQL fills with the system time. CDS has no dedicated function that returns it directly.

## Related Chapters

- [Date.md](Date.md) — the equivalent date validation/conversion functions
- [Conversion.md](Conversion.md) — timestamp construction from date + time (`dats_tims_to_tstmp`)
- [05-Filtering-and-Parameters/Parameters.md](../05-Filtering-and-Parameters/Parameters.md) — parameters filled by `@Environment.systemField`
