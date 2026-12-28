# Input Parameters — `with parameters` and `$parameters`

> **CDS generation:** Mixed by design — the original example is classic `define view`, the activated examples use `define view entity`. Parameter syntax and `$parameters` work the same way in both. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

**Input parameters** let a CDS view accept values from the caller at query time (`WITH PARAMETERS`), similar to arguments passed into a function. Parameters can be used in the `WHERE` clause, in the field list, or passed on to a nested parameterized view.

## Why is it used?

- To make a view **dynamic** without hardcoding filter values inside the view itself.
- To pass in a reference/key date, currency, or unit needed for conversions ([06-Built-In-Functions/Conversion.md](../06-Built-In-Functions/Conversion.md)).
- To let a report or Fiori app control filtering criteria that can't be expressed as a simple field filter (e.g. "as of this date").

## When should it be used?

Use input parameters when the view's logic genuinely depends on a caller-supplied value (currency for conversion, key date for time-dependent data, a business-specific selection criterion) — not as a substitute for ordinary `WHERE` filtering on exposed fields, which any consumer can already do. Use a session variable instead where the value is the session's own context (CDS Rule 6.1, [Session.md](Session.md)).

## Syntax and Example (original note)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. This example is a DDIC-based view, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

```abap
// Examples of Parameters in CDS View
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATPARAM'
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Parameters'

define view ZSM_I_MaterialByParams
  with parameters
    P_DisplayCurrency         : vdm_v_display_currency,

    @Environment.systemField: #SYSTEM_DATE
    P_KeyDate                 : vdm_v_key_date,

    P_ValidOn                 : datum,
    P_BaseUnit                : meins,
    P_MaterialType            : mtart,

    @Consumption.defaultValue: 5
    P_NumberOfYearsToMaturity : ftr_years_to_maturity

  as select from mara

{
  key matnr                                                         as Material,
      matkl                                                         as MaterialGroup,
      meins                                                         as BaseUnit,

      cast(substring($parameters.P_ValidOn, 1, 6) as abap.numc(6))   as Spmon
}

where meins  = $parameters.P_BaseUnit
  and mtart  = $parameters.P_MaterialType
  and datab <= $parameters.P_ValidOn
  and matkl  = 'AP'
```

### Explanation

| Element | Meaning |
|---|---|
| `with parameters <name> : <type>, ...` | Declares the parameter list, each with a name and an elementary type. Type parameters with a data element, not a built-in type such as `abap.dats` (CDS Rule 6.1), and name them `P_` plus CamelCase (CDS Rule 2.4). |
| `@Environment.systemField: #SYSTEM_DATE` | When an ABAP SQL `SELECT` passes no value, ABAP SQL fills the parameter with the system date. It has no effect when another CDS entity selects from this view; that view must pass the value explicitly (CDS Rules 6.2 and 6.3). |
| `@Consumption.defaultValue: 5` | A default value for consumers such as a UI. It is a framework annotation: it does not make the parameter optional in ABAP SQL ([parameters](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_param.htm)). |
| `$parameters.<name>` | References a parameter's value anywhere inside the view (field list, `WHERE`, further associations). |

> ⚠️ **Corrected from the original note.** The original parameter list did not declare `p_datab`, even though the field list and `WHERE` clause both referenced `$parameters.p_datab` — which would fail activation. The original note also left a trailing comma after the last element, which is likewise invalid. The `WHERE` condition `datbi >= $parameters.p_datab` failed activation with `The column datbi is unknown`: `MARA` has no field `DATBI`. The example now compares the valid-from date `datab` with the parameter `P_ValidOn`, typed with the data element `datum` instead of `abap.dats`. The parameter names follow CDS Rule 2.4, and the view is no longer called `ZSM_I_002`.

> 📝 **Activation record.** This view was activated in Standard ABAP. The syntax check warns that `P_DisplayCurrency`, `P_KeyDate` and `P_NumberOfYearsToMaturity` are not used; the original note declares them to show the annotations. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATPARAM` exists. As a DDIC-based view on `MARA`, it is verified on-premise only (CDS Rule 14.2).

## A Parameterized View Entity

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Materials by base unit'

define view entity ZSM_I_MaterialByUnit
  with parameters
    P_BaseUnit : meins
  as select from zsm_t_material
{
  key material  as Material,
      base_unit as BaseUnit
}
where base_unit = $parameters.P_BaseUnit
```

The parameter is typed with the data element `meins` (CDS Rule 6.1). The later examples on this page reuse this view.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_material`. The active source was read back and matched on both systems.

## Calling a Parameterized View

> 📌 **PARTIAL SNIPPET** — one `SELECT` statement. The complete, activated report is in [02-CDS-Basics/Program.md](../02-CDS-Basics/Program.md).

```abap
SELECT material, baseunit
  FROM zsm_i_materialbyunit( p_baseunit = 'ST' )
  INTO TABLE @DATA(materials_in_pieces).
```

ABAP SQL passes actual parameters with `=`, inside the CDS view with `:` (CDS Rule 6.3). There are no optional parameters: the caller passes every parameter that ABAP SQL does not fill through `@Environment.systemField` (CDS Rule 6.1).

> ⚠️ **Corrected from the original note.** The original call read `zsm_v_002`, a generated DDIC view name, which is obsolete and forbidden in strict mode (see [02-CDS-Basics/Program.md](../02-CDS-Basics/Program.md)). It also passed one of six parameters, selected `*` and named the table `lt_parameters_view`. The call now reads the CDS entity, passes its one parameter, lists its fields ([ABAPGuide Rule 7.7](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#77-list-the-fields-you-need-instead-of-select-)) and names the table by ABAPGuide Rule 2.1.

## Calling Another Parameterized View (original note)

> 📌 **PARTIAL SNIPPET** — assumes a parameterized view `ZSM_I_SalesBonus` with the parameters `P_ValidFrom` and `P_ValidTo` and the fields `vkorg`, `matnr`, `spmon`, `bonus_group` and `kbetr`, and the data elements `zsm_e_validfrom` and `zsm_e_validto`. The activated pass-through example follows below.

```abap
// Call Another Parameters View
define view entity ZSM_C_SalesBonusByPeriod
  with parameters
    P_ValidFrom : zsm_e_validfrom,
    P_ValidTo   : zsm_e_validto

  as select from ZSM_I_SalesBonus(
                   P_ValidFrom : $parameters.P_ValidFrom,
                   P_ValidTo   : $parameters.P_ValidTo )

{
  key ZSM_I_SalesBonus.vkorg      as SalesOrg,
  key ZSM_I_SalesBonus.matnr      as Material,
  key ZSM_I_SalesBonus.spmon      as Period,

      sum(ZSM_I_SalesBonus.kbetr) as NetAmount
}

group by ZSM_I_SalesBonus.bonus_group,
         ZSM_I_SalesBonus.vkorg,
         ZSM_I_SalesBonus.matnr,
         ZSM_I_SalesBonus.spmon
```

A parameterized view can pass its own parameters straight through to a *nested* parameterized view — this is how parameters propagate down a chain of layered views (interface → composite → consumption). `@Environment.systemField` does not help here: the outer view must pass every parameter explicitly (CDS Rule 6.3).

> 📝 The original note named the views after the views of one particular system and typed the parameters `p_datab` and `p_datbi` with `abap.dats`. The names follow ABAPGuide Rule 2.6 and CDS Rule 2.4 now, and the parameters are typed with data elements (CDS Rule 6.1). The original also declared a `root` view entity, which only matters for a composition; `root` has been dropped.

> ⚠️ **Teaching case — `key` does not guarantee uniqueness.** Look closely at the `GROUP BY`: it groups by `bonus_group` in addition to the three fields declared `key`, but `bonus_group` is **not** in the projection. The grouping is therefore finer than the declared key, so two rows with different bonus groups but the same `SalesOrg`/`Material`/`Period` both reach the result — two rows sharing an identical declared key.
>
> The `key` keyword in CDS is a **declaration of intent** consumed by OData, RAP and Fiori Elements to identify rows. It is not a database constraint, and CDS does not verify it against the data. When a consumer that relies on key uniqueness (an OData entity set, a RAP entity, a value help) receives duplicate keys, the failure usually shows up far from the view — as an odd UI, a wrong `$expand`, or a runtime error.
>
> This example is preserved deliberately, because the mismatch is realistic and easy to miss. Whether the fix is to expose `bonus_group` as a fourth key or to drop it from the `GROUP BY` depends on the intended business granularity — those are different results, and the view alone does not say which was meant. Whenever you group by a dimension you do not project, confirm that the declared key still identifies exactly one row.

The same pass-through, activated on `ZSM_I_MaterialByUnit`:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Materials by base unit'

define view entity ZSM_C_MaterialByUnit
  with parameters
    P_BaseUnit : meins
  as select from ZSM_I_MaterialByUnit( P_BaseUnit : $parameters.P_BaseUnit )
{
  key Material,
      BaseUnit
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on top of `ZSM_I_MaterialByUnit`. The active source was read back and matched on both systems.

## Joining a Parameterized View (original note, corrected)

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material with volume unit'

define view entity ZSM_I_MaterialVolumeUnit
  as select from ZSM_I_Material as Material

    left outer join ZSM_I_MaterialByUnit( P_BaseUnit : abap.unit'M3' ) as ByVolume
      on ByVolume.Material = Material.Material

{
  key Material.Material,
      ByVolume.BaseUnit as VolumeUnit
}
```

A parameterized view can be the **target of a join**, with its parameter values supplied as literals (or passed-through parameters) directly in the `FROM`/`JOIN` clause, exactly like calling a function.

> ⚠️ **Corrected from the original note.** The original note only fragmented this pattern ("Left Outer Join define root view entity..."). A first reconstruction selected from a view of one particular system without its parameters and joined a second such view with `p_meins : 'M3'`, although its parameters were `p_datab` and `p_datbi` — neither could activate. The example now joins `ZSM_I_MaterialByUnit` (above) to `ZSM_I_Material` from [02-CDS-Basics/Main.md](../02-CDS-Basics/Main.md), with a literal for its parameter.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on `ZSM_I_Material` and `ZSM_I_MaterialByUnit`. The active source was read back and matched on both systems. After the parameter literal was typed as `abap.unit'M3'` (CDS Rule 5.2), the three view entities of this page were activated again in both systems on a recreated test table, and their active sources were read back and matched.

## Common Mistakes

- ❌ Referencing `$parameters.<name>` for a parameter that was never declared (see the correction above) — a frequent copy-paste error when reusing a `WHERE` clause across similar views.
- ❌ Expecting a parameter to be optional. CDS has no optional parameters and no replacement values; every caller passes every parameter, except where ABAP SQL fills one through `@Environment.systemField` (CDS Rule 6.1). `@Consumption.defaultValue` does not change that.
- ❌ Relying on `@Environment.systemField` when one CDS view selects from another — it is ignored there, so pass the value explicitly (CDS Rule 6.3).
- ❌ Typing a parameter with a built-in type such as `abap.dats`. It activates, but a service binding rejects it; use a data element (CDS Rule 6.1).
- ❌ Using parameters for filtering that could simply be expressed with a `WHERE` on an exposed field — adds unnecessary complexity for callers.

> ⚠️ **Corrected from the original note.** The original list and interview answer said that a parameter becomes optional through `@Consumption.defaultValue` or `@Environment.systemField`. The ABAP Keyword Documentation says that optional input parameters cannot be defined ([parameters](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_param.htm)); `@Environment.systemField` only lets ABAP SQL fill the value, and it is ignored between CDS entities ([parameter annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_parameter_annotations.htm)).

## Performance Considerations

- A parameter is one value for the whole read. Parameters used inside a currency/unit conversion function (see [06-Built-In-Functions/Conversion.md](../06-Built-In-Functions/Conversion.md)) supply that value to every row.
- A view entity with input parameters cannot use the CDS entity buffer (CDS Rule 11.4). Do not add a parameter without a need.

## SAP Best Practices

- Use `@Environment.systemField: #SYSTEM_DATE` / `#SYSTEM_LANGUAGE` etc. so that ABAP SQL callers who don't care about the parameter get a sensible default automatically (CDS Rule 6.2).
- Prefix parameters with `P_` followed by CamelCase, such as `P_BaseUnit` (CDS Rule 2.4).
- Type every parameter with a data element that matches the field it will be compared against, to avoid implicit conversions (CDS Rule 6.1).

## Interview Notes

- **Q: How do you access a parameter's value inside a CDS view?**
  A: Via `$parameters.<parameter_name>`, usable in the field list, `WHERE` clause, or when passing to a nested parameterized view.
- **Q: Are CDS view parameters optional?**
  A: No. Every caller passes every parameter. Only ABAP SQL can fill a parameter annotated with `@Environment.systemField` when the caller leaves it out; a CDS view that selects from it must pass it explicitly.

## Related Chapters

- [Condition.md](Condition.md) — combining parameters with `WHERE`/`CASE` logic
- [Session.md](Session.md) — the related `$session` built-in variables
- [02-CDS-Basics/Program.md](../02-CDS-Basics/Program.md) — the activated report that reads `ZSM_I_MaterialByUnit`
- [06-Built-In-Functions/Conversion.md](../06-Built-In-Functions/Conversion.md) — currency/unit conversion, a common use of parameters
