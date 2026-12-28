# Conversion Functions — `CAST`, Currency & Unit Conversion

## What is it?

CDS provides:
1. `cast(expr as type)` — explicit type conversion between ABAP Dictionary data types.
2. `currency_conversion(...)` and `unit_conversion(...)` — built-in business functions that convert amounts/quantities using SAP's standard exchange-rate and unit-of-measure master data.
3. Timestamp-related conversion functions bridging `DATS`/`TIMS`/`TIMESTAMP`.

## Why is it used?

- To make a field's type match what a consumer (OData, RAP, another view) expects.
- To perform **currency and unit conversion** using centrally maintained exchange rates / conversion factors, instead of reimplementing that logic per view.

## When should it be used?

Use `cast()` whenever a calculated or source field's type doesn't already match the target type needed by the view's element list or a function argument; for a constant, write a typed literal instead (CDS Rule 5.2). Use `currency_conversion`/`unit_conversion` whenever a field must be presented in a different currency/unit than it's stored in (e.g. converting to a company's reporting currency, or km to miles).

## `CAST` Reference (original notes, annotated)

> 📌 **PARTIAL SNIPPET** — element list entries only; they assume fields such as `Amount` (DEC), `Wrbtr` (CURR), `mcount`, `ScheduledQuantity` and `par_fltp` from data sources with the aliases shown. The [activated example](#activated-example) below is complete.

```abap
// Conversion Functions
// Assume: Amount = '28.1907'

// Case
cast(
    case mara.meins
         when abap.unit'ST' then abap.char'X'
         else abap.char' '
    end as xfeld preserving type ) as IsPieceUnit

// Character (CHAR)
// --> 28.1907
// <-- 28.1907             (20 Characters)
cast(Amount as abap.char( 20 )) as AmountChar

// Currency Amount (CURR)
cast(Wrbtr as abap.curr( 20, 3 )) as DocumentAmount

// Date - I (initial date)
// --> 00000000
// <-- 0000-00-00
abap.dats'00000000' as InitialDate

// Date - II (YYYYMMDD -> YYYY-MM-DD)
// --> 20241114
// <-- 2024-11-14
abap.dats'20241114' as ReferenceDate

// Decimal - I (DEC)
// --> 28.1907
// <-- 28.19
cast(Amount as abap.dec( 10, 2 )) as AmountDec

// Decimal - II (DEC)
// --> 1000
// <-- 1
cast( cast( mmh.mcount as abap.dec(16,3) ) / 1000 as abap.dec(16,3) ) as TotalHeight

// Decimal - III (DEC)
// --> 0.25
// <-- 0.25
abap.dec'0.25' as DecimalValue

// Decimal - IV (DEC)
// get_numeric_value() strips the quantity's unit association,
// leaving a plain number that can then be cast.
cast(get_numeric_value(Pricing.ConditionQuantity) as abap.dec(5,0)) as ConditionQuantity

// Decimal - Float
// --> 12345.678
// <-- 1.2345678E+4
cast( nsum.ScheduledQuantity as abap.decfloat34 ) as ScheduledQuantity

// Floating Point Number (FLTP)
abap.fltp'0' as KDV

// Floating Point Number (FLTP) -> Decimal (DEC)
// --> 23.456789
// <-- 23.456
fltp_to_dec( diptemp.par_fltp as abap.dec( 13, 3 ) ) as Temperature

// Integer (INT2)
abap.int2'0' as IntValue

// Numeric (NUMC)
// --> YYYYMMDD: 20250213
// <-- YYYYMM  : 202502
cast(substring(vbep.edatu, 1, 6) as abap.numc(6)) as Endmn

// Data Element (MATNR)
// --> '1000000028'
// <-- '1000000028' followed by blanks (CHAR 40)
cast(abap.char'1000000028' as matnr) as MatnrEx

// Quantity (QUAN)
abap.quan'0' as Quantity
```

> ⚠️ **Corrected from the original note.** Four corrections:
> 1. The note cast `'1000000017'` to `abap.default`. There is no such type: activation failed with `The data type "default" is unknown or is not supported`. The example was removed.
> 2. The note said that casting `'1000000028'` to the data element `matnr` pads the value with leading zeros. The documented cast rules pad a character value on the **right** with blanks, and they mention no conversion routine ([cast rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cast_expression_rules_v2.htm)). Leading zeros need `lpad`. Verify the result in your system.
> 3. `fltp_to_dec` cuts surplus decimal places off; it does not round. 23.456789 becomes 23.456, not 23.457 ([type conversion functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_conv_func_types_v2.htm)).
> 4. Constants are typed literals now instead of casts of untyped literals (CDS Rule 5.2), and the flag alias `Unit` is `IsPieceUnit`. The typed literals `abap.fltp'0'` and `abap.quan'0'` (with a unit reference) were activated in a test view entity in Standard ABAP and in ABAP for Cloud Development.

### Explanation

| Cast target | Meaning |
|---|---|
| `abap.char(n)` | Fixed-length character string of `n` characters. A DEC value is written in mathematical notation, left-aligned. |
| `abap.curr(len, decimals)` | Currency amount field with `len` total digits and `decimals` decimal places. Needs a currency reference (CDS Rule 3.5). |
| `abap.dats` | Date (`YYYYMMDD` internally, displayed as `YYYY-MM-DD`). |
| `abap.dec(len, decimals)` | Packed decimal number. |
| `abap.decfloat34` | Decimal floating point (34 significant digits) — used for scientific/very precise values. Every numeric type can be cast to it. |
| `abap.fltp` | Binary floating point. Integers, DEC, CURR and QUAN can be cast to it; FLTP itself cannot be cast to another numeric type — use `fltp_to_dec`. |
| `abap.int2` / `int4` | Integer types of different sizes. |
| `abap.numc(n)` | Numeric character field of `n` digits. A cast from CHAR gets no special handling: no zero-padding. |
| `abap.quan(len, decimals)` | Quantity field. Needs a unit reference (CDS Rule 3.5). |
| a data element, such as `matnr` | The result takes over the data element's type and its semantic properties. |
| `preserving type` | Only with a data element or a CDS type: the operand must already have exactly the target's technical type, and only the semantic properties change. Not allowed with built-in types such as `abap.char`. |

## Currency Conversion

> 📌 **PARTIAL SNIPPET** — two elements of an aggregated view; assumes a data source with the alias `Doc` and the fields `Wrbtr` (CURR), `Waers` (CUKY) and `Budat` (DATS).

```abap
// Currency Conversion
// --> Budat: 20250220
// --> Waers: EUR
// --> Wrbtr: 100
// --- Exchange Rate: 1.10
// <-- DocumentAmount: 110
@Semantics.amount.currencyCode: 'DocumentCurrency'
sum( currency_conversion( amount                => Doc.Wrbtr,
                          exchange_rate_date    => Doc.Budat,
                          round                 => 'X',
                          source_currency       => Doc.Waers,
                          target_currency       => $projection.DocumentCurrency,
                          error_handling        => 'SET_TO_NULL' ) )                as DocumentAmount,
abap.cuky'USD'                                                                      as DocumentCurrency
```

`currency_conversion()` is a built-in that looks up the exchange rate (from the standard `TCURR` tables) valid on `exchange_rate_date` and converts `amount` from `source_currency` to `target_currency`. Its parameters, according to the ABAP Keyword Documentation ([unit and currency conversion](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_conv_func_unit_curr_v2.htm)):

| Parameter | Required | Meaning |
|---|---|---|
| `amount` | yes | The value to convert: CURR or DECFLOAT34. The result has the same type. |
| `source_currency` / `target_currency` | yes | The "from" and "to" currency keys (CUKY). |
| `exchange_rate_date` | yes | The date used to look up the applicable exchange rate (DATS). |
| `exchange_rate_type` | no | The exchange rate type; default `'M'`. |
| `client` | no | The client; must not be a field of a data source. Left out, the client of a client-dependent source is used. |
| `round` | no | `'X'` (default) rounds commercially; otherwise the result is truncated. |
| `decimal_shift` / `decimal_shift_back` | no | Decimal shift for CURR amounts by the currency's decimal places; default `'X'`. |
| `error_handling` | no | `'FAIL_ON_ERROR'` (default), `'SET_TO_NULL'` or `'KEEP_UNCONVERTED'`. |

> 💡 Always mark the resulting amount field with `@Semantics.amount.currencyCode` referencing the field that holds its currency (here `DocumentCurrency`) — this is what lets Fiori Elements/OData display the amount correctly formatted with its currency symbol/decimals (see [04-CDS-Annotations/Annotation-Local.md](../04-CDS-Annotations/Annotation-Local.md)).

> 📝 The original note named the source table `T0001`; the snippet uses the neutral alias `Doc`, and the target currency is a typed literal (CDS Rule 5.2). `error_handling` is already stated deliberately (CDS Rule 5.6), and the rate date is the posting date, not `$session.system_date`.

## Unit Conversion

> 📌 **PARTIAL SNIPPET** — two elements; assumes the fields `Distance` (QUAN) and `DistanceUnit` (UNIT).

```abap
// Unit
// --> Distance: 100
// --> DistanceUnit: 'KM'
// --> TargetUnit: abap.unit'MI'
// <-- 62.1371
@Semantics.quantity.unitOfMeasure: 'TargetUnit'
unit_conversion( quantity       => Distance,
                 source_unit    => DistanceUnit,
                 target_unit    => $projection.TargetUnit,
                 error_handling => 'SET_TO_NULL' ) as DistanceMI,
abap.unit'MI'                                      as TargetUnit
```

`unit_conversion()` works analogously to `currency_conversion()`, but uses the standard unit-of-measure conversion tables (`T006`) instead of exchange rates. Its parameters are `quantity`, `source_unit` and `target_unit` (required), and `client` and `error_handling` (optional, same values as above). A QUAN, DEC, integer or FLTP quantity gives a QUAN(31,14) result, which needs its unit reference (CDS Rule 3.5).

> ⚠️ **Corrected from the original note.** The note had no `error_handling` and no unit reference for the result, and gave the target unit as `'MI` or `cast( 'MI' as abap.unit )`. The result is a quantity, so it now has `@Semantics.quantity.unitOfMeasure`; the target unit is the typed literal `abap.unit'MI'` exposed as an element; and `error_handling` is stated (CDS Rule 5.6).

## Timestamp Conversions

> 📌 **PARTIAL SNIPPET** — element list entries only; assumes DATS/TIMS fields `StartDate` and `StartTime` and DEC(15,0) timestamp fields `etmstm` and `ftmstm`.

```abap
// Date & Time To Timestamp (DATS & TIMS -> YYYYMMDDHHMMSS)
// --> StartDate: 20250221 & StartTime: 121500
// <-- Timestamp: 20250221121500
dats_tims_to_tstmp( StartDate,
                    StartTime,
                    abap_system_timezone( $session.client, 'NULL' ),
                    $session.client,
                    'NULL' ) as Timestamp

// Timestamp (TIMESTAMP)
// --> 2025-02-21 14:50:45.123
// <-- 20250221145045.123
cast ( dip.etmstm as timestamp ) as ItemTime

// Timestamp Current (UTC)
// --> 2025-02-21 14:50:45 UTC
// <-- 20250221145045
tstmp_current_utctimestamp() as CurrentTime

// Timestamp to Date (YYYYMMDDHHMMSS -> YYYYMMDD)
// --> 20240212083000 (2024-02-12 08:30:00)
// <-- 20240212       (12 February 2024)
tstmp_to_dats( cast( dip.etmstm as abap.dec( 15, 0 )),
                     abap_system_timezone( $session.client, 'NULL' ),
                     $session.client,
                     'NULL' ) as StartDate

// Timestamp to Time (YYYYMMDDHHMMSS -> HHMMSS)
// --> 20250217153000    (2025-02-17 15:30:00)
// <-- 153000            (15:30:00)
tstmp_to_tims( cast(ftmstm as abap.dec( 15, 0 )),
                    abap_system_timezone( $session.client,'NULL' ),
                    $session.client, 'NULL' ) as StartTime
```

According to the ABAP Keyword Documentation ([date/time conversions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_date_time_conversions_v2.htm), [timestamp functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_timestamp_functions_v2.htm), [time zone functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_timezone_functions_v2.htm)), these functions have no optional parameters, `on_error` is a literal with the case-sensitive values `'FAIL'`, `'NULL'` and `'INITIAL'`, and a null argument gives a null result.

| Function | Result | Purpose |
|---|---|---|
| `dats_tims_to_tstmp(date, time, tzone, clnt, on_error)` | DEC(15,0) | Combines a date + time into a UTC timestamp, converting from the given time zone. |
| `tstmp_current_utctimestamp()` | DEC(15,0) | Returns the current UTC timestamp, without fractions of a second. |
| `tstmp_to_dats(tstmp, tzone, clnt, on_error)` | DATS | The date of a timestamp in the target time zone. |
| `tstmp_to_tims(tstmp, tzone, clnt, on_error)` | TIMS | The time of a timestamp in the target time zone. |
| `tstmp_to_dst(tstmp, tzone, clnt, on_error)` | CHAR(1) | `X` if daylight saving time applies. |
| `abap_system_timezone(clnt, on_error)` | CHAR(6) | The system time zone of the given client. |
| `abap_user_timezone(user, clnt, on_error)` | CHAR(6) | The time zone of a user; `$session.user_timezone` gives the same for the current user. |
| `fltp_to_dec(fltp_value as target_type)` | DEC, CURR or QUAN | Converts a floating-point value to a decimal type; surplus decimal places are cut off. |

> 📝 The timestamp examples pass `'NULL'` everywhere. Choose `on_error` per element as for the date functions (CDS Rule 5.5).

> ⚠️ **Corrected from the original note.** The function table called the last argument `mode`; it is `on_error`. The note annotated `tstmp_current_utctimestamp()` with fractions of a second, but it returns DEC(15,0), whole seconds.

## Activated Example

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Amount conversion'

define view entity ZSM_I_AmountConversion
  as select from zsm_t_funcdemo
{
  key doc_id                                               as DocumentId,
  key item_no                                              as ItemNo,

      cast( case unit
              when abap.unit'ST' then abap.char'X'
              else abap.char' '
            end as xfeld preserving type )                 as IsPieceUnit,

      cast( measure as abap.char( 20 ) )                   as MeasureText,
      cast( measure as abap.dec( 10, 2 ) )                 as MeasureTwoDecimals,
      fltp_to_dec( temperature as abap.dec( 13, 3 ) )      as Temperature,

      // a missing exchange rate shows as no amount instead of failing the read
      @Semantics.amount.currencyCode: 'TargetCurrency'
      currency_conversion( amount             => amount,
                           source_currency    => currency,
                           target_currency    => $projection.TargetCurrency,
                           exchange_rate_date => ref_date,
                           round              => 'X',
                           error_handling     => 'SET_TO_NULL' ) as ConvertedAmount,
      abap.cuky'USD'                                        as TargetCurrency,

      // every unit here must convert to KG; an error means broken unit data
      @Semantics.quantity.unitOfMeasure: 'TargetUnit'
      unit_conversion( quantity       => quantity,
                       source_unit    => unit,
                       target_unit    => $projection.TargetUnit,
                       error_handling => 'FAIL_ON_ERROR' )  as ConvertedQuantity,
      abap.unit'KG'                                         as TargetUnit,

      dats_tims_to_tstmp( ref_date,
                          doc_time,
                          // no system time zone: null, which makes the timestamp null too
                          abap_system_timezone( $session.client, 'NULL' ),
                          $session.client,
                          // an invalid date or time gives no timestamp; the consumer shows it empty
                          'NULL' )                          as DocumentTimestamp,

      tstmp_to_dats( created_at,
                     // no system time zone: null, which makes the date null too
                     abap_system_timezone( $session.client, 'NULL' ),
                     $session.client,
                     // an invalid timestamp gives no date; the consumer shows it empty
                     'NULL' )                               as CreatedOn
}
```

Every `error_handling` and `on_error` value carries a comment that states the decision (CDS Rules 5.5 and 5.6). They differ on purpose: a missing exchange rate gives a null amount, while a unit that cannot be converted to kilograms stops the read.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo`. The active source was read back and matched on both systems. The table holds no data, so no conversion was run. In a test on-premise, the original "Decimal - II" form, a DEC divided by `1000` with `/`, also activated; CDS Rule 5.7 still recommends `division` for decimal numbers.

## Common Mistakes

- ❌ Forgetting `@Semantics.amount.currencyCode` / `@Semantics.quantity.unitOfMeasure` on converted fields — Fiori/OData won't know how to format them (see [04-CDS-Annotations/Annotation-Local.md](../04-CDS-Annotations/Annotation-Local.md)).
- ❌ Ignoring `error_handling` in `currency_conversion()` — if no exchange rate exists for a given date/currency pair and this isn't handled deliberately, the query can fail or silently return `NULL` depending on the setting.
- ❌ Expecting `cast` to a data element to apply its conversion routine, such as leading zeros for a material number — the documented cast rules pad with blanks; use `lpad`.
- ❌ Writing `abap.default` as a cast target — the type does not exist.
- ❌ Writing `cast( 'value' as type )` for a constant — a typed literal says the same more directly (CDS Rule 5.2).
- ❌ Confusing `abap.dec` (packed decimal) with `abap.decfloat34` (decimal floating point) — they have different precision/rounding behavior for very large or very precise values.

## Performance Considerations

- `currency_conversion()`/`unit_conversion()` perform a rate/factor lookup per row (or per aggregated group, if wrapped in `SUM`) — for very large result sets, consider whether conversion can be deferred to a smaller, already-aggregated result.
- Excessive nested `cast()` calls (as in the `Decimal - II` example) are fine functionally but can make the compiled SQL harder to optimize/read — simplify where possible.

## SAP Best Practices

- Always pair currency/quantity conversion functions with the matching `@Semantics` annotation on the result field.
- Use `error_handling => 'SET_TO_NULL'` (or the appropriate mode for your scenario) deliberately, rather than relying on the default — think through what should happen when a rate is missing (CDS Rule 5.6). Avoid `'KEEP_UNCONVERTED'` in totals.
- Cast to a data element when the result should carry that element's semantics; format values (leading zeros, padding) with string functions such as `lpad` (see [String.md](String.md)).

## Interview Notes

- **Q: How does `currency_conversion()` know which exchange rate to use?**
  A: It looks up the applicable rate from the standard currency exchange rate tables (`TCURR`) based on the `exchange_rate_date`, the source/target currency pair and the exchange rate type (default `'M'`).
- **Q: What's the difference between `abap.dec` and `abap.decfloat34`?**
  A: `abap.dec` is a packed decimal with a fixed number of total digits/decimals; `abap.decfloat34` is a decimal floating-point type with 34 significant digits, better suited for very large or very precise values without fixed-scale rounding.
- **Q: Does `fltp_to_dec` round?**
  A: No. It cuts off the decimal places that the target type cannot hold.

## Related Chapters

- [Math.md](Math.md) — arithmetic functions often combined with casts
- [String.md](String.md) — `lpad` and the other string functions for formatting
- [04-CDS-Annotations/Annotation-Local.md](../04-CDS-Annotations/Annotation-Local.md) — `@Semantics.amount.currencyCode` / `@Semantics.quantity.unitOfMeasure`
- [Function.md](Function.md) — table functions and AMDP, another way to encapsulate complex conversions
