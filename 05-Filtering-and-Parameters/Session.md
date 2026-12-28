# Session Variables — `$session`

> **CDS generation:** Both generations know the same six session variables with the same types ([DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_session_variable_v1.htm), [view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_session_var_builtin_v2.htm)). What differs is client handling: `$session.client` only *reads* the client, while client handling itself is configured with `@ClientHandling` in DDIC-based views and is implicit in view entities (CDS Rule 3.3). The path filter `to one:` used below exists in view entities only. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

`$session` gives a CDS view access to **client-session context** — the current client, system date, user date and time zone, logon language, and user — without needing to pass them in explicitly as parameters.

## Why is it used?

- To filter data relative to "today," the current user, or the current logon language directly in the view.
- To keep views client-aware and language-aware without requiring every caller to supply that context manually.

## When should it be used?

Use `$session` for context that is implicitly true for *any* caller in the current session (today's date, the logged-on user, the client). Use [input parameters](Parameters.md) instead when the caller needs to supply an explicit, overridable value (e.g. "as of this specific date," which might not be today) — a parameter with `@Environment.systemField` gives both (CDS Rules 6.1 and 6.2).

## Available Session Variables (original note)

> 📌 **PARTIAL SNIPPET** — element list entries only; they need a `define view` or `define view entity` around them.

```abap
// Definition
$session.client          as CurrentClient,  // => the logon client
$session.system_date     as SystemDate,     // => 20241114
$session.system_language as SystemLanguage, // => E
$session.user            as Username,       // => the logon user
$session.user_date       as UserDate,       // => the user's local date
$session.user_timezone   as UserTimeZone    // => the user's time zone
```

| Variable | Returns | Type |
|---|---|---|
| `$session.client` | The current logon client, `sy-mandt`, or the client set with `USING CLIENT`. | `CLNT(3)` |
| `$session.system_date` | The system date, `sy-datum`. | `DATS(8)` |
| `$session.system_language` | The logon language, `sy-langu`, as the one-character internal key (`E`, `D`), not the two-letter ISO code. | `LANG(1)` |
| `$session.user` | The current logged-on user name, `sy-uname`. | `CHAR` |
| `$session.user_date` | The user's local date, `sy-datlo`. | `DATS(8)` |
| `$session.user_timezone` | The user's time zone, `sy-zonlo`. | `CHAR(6)` |

ABAP SQL sets the variables when it reads the view. Without ABAP SQL their content is undefined, except on SAP HANA (CDS Rule 6.4).

> ⚠️ **Corrected from the original note.** The original note showed the system language as `EN` and the logon language key as `'EN'`/`'DE'`. `$session.system_language` has the type `LANG(1)` and holds the internal key, such as `E` or `D`. The note also listed only four variables; `user_date` and `user_timezone` have been added (CDS Rule 6.4). The example values for the client and the user were replaced by descriptions.

## Basic Example (original note)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. This example is a DDIC-based view, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

```abap
// Example
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATTODAY'

define view ZSM_I_MaterialCreatedToday
  as select from mara
{
  key matnr           as Material,
      $session.client as CurrentClient
}
where ersda = $session.system_date
```

Filters `mara` to only rows created **today**, and additionally exposes the current client as a field.

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATTODAY` exists. As a DDIC-based view on `MARA`, it is verified on-premise only (CDS Rule 14.2).

## `$session.system_date` in an Association Filter (original note)

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales item with commodity code'

define view entity ZSM_I_SalesItemCommodity
  as select from zsm_t_salesitem as Item

  association of many to one zsm_t_matcomcode as _CommodityCode
    on  _CommodityCode.material   =  $projection.Material
    and _CommodityCode.valid_from <= $session.system_date
    and _CommodityCode.valid_to   >= $session.system_date

{
  key Item.sales_order                 as SalesOrder,
  key Item.item_no                     as ItemNo,
      Item.material                    as Material,
      _CommodityCode.commodity_code    as CommodityCode
}
```

This is the classic **time-dependent master data** pattern: the association's `ON` condition restricts the related row to the one whose validity period (`valid_from`/`valid_to`) contains today's date, so exactly one "current" record is picked for each material — which is why the association can be declared *many to one* (CDS Rules 4.2 and 4.3).

> ⚠️ **Corrected from the original note.** The original read the billing view `I_BillingDocumentItem` and the foreign trade table `/sapsll/maritc`, an SAP table rather than a released view (CDS Rule 1.7), and filtered on a Customizing value. View entity examples in this guide read `zsm_t_` test tables or released views, so the example now reads `zsm_t_salesitem` and a validity table `zsm_t_matcomcode` (fields `material`, `valid_from`, `valid_to`, `commodity_code`). The Customizing filter was dropped, and the cardinality is stated in words.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_salesitem` and `zsm_t_matcomcode`. The active source was read back and matched on both systems.

> 💡 `$session.system_date` is the system date. Where the user's local date is meant, use `$session.user_date`; where a caller must choose the date, use a key-date parameter (CDS Rules 6.1 and 6.4).

## `$session.system_language` in a Path Expression (original note)

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales item with material text'

define view entity ZSM_I_SalesItemMatText
  as select from zsm_t_salesitem as Item

  association of many to one ZSM_I_MaterialWithTexts as _Material
    on _Material.Material = $projection.Material

{
  key Item.sales_order as SalesOrder,
  key Item.item_no     as ItemNo,
      Item.material    as Material,
      _Material._Text[to one: language = $session.system_language].material_name as MaterialName
}
```

The path `_Material._Text` reaches through two associations, and the last step is filtered on `$session.system_language` and declared to-one — the standard way to fetch a description in the current user's logon language (CDS Rule 4.9). It relies on this view entity, which exposes the text association:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material with texts'

define view entity ZSM_I_MaterialWithTexts
  as select from zsm_t_material

  association of one to many zsm_t_mattext as _Text
    on _Text.material = $projection.Material

{
  key material as Material,

      _Text
}
```

> ⚠️ **Corrected from the original note.** The original drilled three levels deep from the billing view `I_BillingDocumentItem` into the sales organization text, starting from an undefined view of one particular system. The billing views are not available on both test systems, and the view's prefix is not allowed by ABAPGuide Rule 2.6. The example now uses test tables and two association levels: `zsm_t_salesitem` → `ZSM_I_MaterialWithTexts` → the text table `zsm_t_mattext` (fields `material`, `language`, `material_name`). Write a language filter you use in several paths the same way each time, so that the paths share one join (CDS Rule 11.2).

> 📝 **Activation record.** Both view entities were activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_salesitem`, `zsm_t_material` and `zsm_t_mattext`. The active sources were read back and matched on both systems.

## `$session.system_language` with Cardinality Hint (original note)

> 📌 **PARTIAL SNIPPET** — one element; assumes an association `_Equipment` whose target exposes a text association `_EquipmentText`.

```abap
// Ex: System Language w/ Parameter
@Semantics.text: true
_Equipment._EquipmentText[ 1:Language = $session.system_language ].EquipmentName
```

The `1:` prefix inside the filter declares the target cardinality of this path step as **to-one**, whatever cardinality the association declares. A to-one path can then also be used in `WHERE` or `HAVING`. In DDIC-based views `1:` is the only form; in view entities the documentation recommends the words form `to one:` (or `to exact one:`), as in the example above ([path cardinality in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_card_v2.htm)).

> ⚠️ The declaration is not checked at runtime. If the filter can match several rows, the path still repeats rows (CDS Rules 4.3 and 4.5).

## Common Mistakes

- ❌ Using `$session.system_date` when the business logic actually needs a **caller-supplied** key date (e.g. simulating "as of a past date") — use a [parameter](Parameters.md) instead (CDS Rule 6.1).
- ❌ Using `$session.system_date` where the user's local date is meant, or the other way round — they come from different system fields (CDS Rule 6.4).
- ❌ Comparing `$session.system_language` with a two-letter ISO code such as `'EN'` — it holds the one-character internal key.
- ❌ Forgetting to filter time-dependent associations by `$session.system_date` (or a key-date parameter) and ending up with multiple/ambiguous rows from a `[0..*]` association that was only supposed to yield one "current" record.
- ❌ Filtering on `$session.client` in a view entity — client handling there is implicit (CDS Rules 3.3 and 6.4). Expose the client as a value only when it is genuinely required.

> ⚠️ **Corrected from the original note.** The last item pointed to `@ClientHandling.algorithm` as the reason why the client is usually handled automatically. That annotation is not allowed in a view entity, where client handling is implicit; it applies to DDIC-based views and table functions ([04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md)).

## Performance Considerations

- Filtering time-dependent associations by `$session.system_date` inside the `ON` condition restricts the rows where they enter the join; an identical filter written the same way in several paths can share one join (CDS Rule 11.2). Measure before you rely on it (CDS Rule 11.1).

## SAP Best Practices

- Prefer `$session.system_language` over hardcoding a language key for any text association — this is what makes views usable across all logon languages without modification (CDS Rule 4.9).
- Document explicitly, in a comment, when a view depends on `$session.system_date`/`$session.system_language`, since this makes its output context-dependent (same query returns different values depending on who runs it and when).
- Where a caller or a test must be able to set the value, use a parameter with `@Environment.systemField` instead of reading `$session` directly (CDS Rule 6.2).

## Interview Notes

- **Q: What is `$session.system_language` typically used for?**
  A: Filtering text associations to return the description in the current user's logon language.
- **Q: What's the difference between `$session.system_date` and a key-date parameter?**
  A: `$session.system_date` always reflects "now" for the current session; a parameter lets the caller override the reference date explicitly (e.g. to simulate a historical point in time).
- **Q: What is the difference between `$session.system_date` and `$session.user_date`?**
  A: The first is the system date, `sy-datum`; the second is the user's local date, `sy-datlo`.

## Related Chapters

- [Parameters.md](Parameters.md) — the explicit, caller-supplied alternative to `$session`
- [03-Data-Modeling/Association.md](../03-Data-Modeling/Association.md) — associations and path expressions used alongside `$session`
- [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md) — path filters, cardinality and join types in detail
- [06-Built-In-Functions/Date.md](../06-Built-In-Functions/Date.md) — date arithmetic often combined with `$session.system_date`
