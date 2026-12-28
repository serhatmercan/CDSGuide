# Associations — cardinality, filters and `$projection`

> **CDS generation:** Most examples here use classic `define view` syntax, because that is the form these patterns take in existing productive systems. The association concepts themselves apply equally to `define view entity`, where the cardinality can also be written in words. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

An **association** defines a navigable relationship between a CDS view (or table) and another CDS entity, similar to a foreign-key relationship, but lazily resolved: the joined fields are only fetched from the database when a consumer actually requests them through a **path expression** (`_Association.Field`).

## Why is it used?

- To model relationships (e.g. Material → Material Text) **without** forcing a join for every consumer — the join only happens if the associated field is actually requested (CDS Rule 4.1).
- To express **cardinality** (how many related rows can exist) so the database/RAP framework can optimize and validate the relationship.
- To enable **path expressions**, letting consumers "drill" into related entities (`_Association._NestedAssociation.Field`). Their attributes, join types and positions are covered in [Path-Expression.md](Path-Expression.md).

## When should it be used?

Use associations instead of joins when:
- The related data is **optional** for most consumers (lazy loading avoids unnecessary joins).
- You want to expose a relationship for **navigation** (e.g. Fiori Elements object pages navigating from header to items).
- You are modeling **parent/child** or **text/master-data** relationships.

Use a plain `JOIN` instead (see [Join.md](Join.md)) when the related fields are **always** required in the result set of the view.

## Syntax

> 📌 **PARTIAL SNIPPET** — the association clause on its own. It sits between the data source and the element list of a view.

```abap
// numeric cardinality, both generations
association [<min>..<max>] to <target> as _Alias on <condition>

// cardinality in words, view entities only
association of <source cardinality> to <target cardinality> <target> as _Alias on <condition>
```

> ⚠️ **VERSION-DEPENDENT: cardinality in words.** The ABAP Keyword Documentation lists the words syntax for view entities, projection views, custom entities and abstract entities only, not for DDIC-based views ([cardinality](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cardinality_v2.htm)). Older releases know only the numeric form. New view entities state the cardinality in words (CDS Rule 4.2).

## Cardinality Reference (original note)

| Cardinality | Minimum | Maximum |
|---|---|---|
| `[1]` | 0 | 1 |
| `[0..1]` | 0 | 1 |
| `[1..1]` | 1 | 1 |
| `[0..*]` | 0 | Unlimited |
| `[1..*]` | 1 | Unlimited |

> 📝 **Note:** In the numeric form the minimum can be omitted, and it is then 0 ([associations in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v1.htm)). So `[1]` means the same as `[0..1]`: zero or exactly one related row. Write `[0..1]` anyway, because it says what it means. Cardinality is a **declaration of intent/contract**, not something the database enforces at runtime; be sure the underlying data actually matches the declared cardinality, or you may get truncated or duplicated results downstream (CDS Rule 4.3).

## Examples (original notes)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The examples below, except the parent-child pair, are DDIC-based views, which the ABAP Keyword Documentation lists as obsolete; keep `define view` in existing views only (CDS Rule 1.2).

### Default Cardinality

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATTEXT'

define view ZSM_I_MaterialWithText
  as select from mara as Mara

  association [0..1] to makt as _MaterialText on  _MaterialText.matnr = Mara.matnr
                                              and _MaterialText.spras = $session.system_language

{
  key Mara.matnr          as MaterialNo,

      _MaterialText.maktx as MaterialText
}
```

Here `_MaterialText` is declared `[0..1]` — for one material there is at most one matching text row in the logon language. The language condition in the `on` clause is what makes that true. Another way is a to-many association that is filtered where it is read; see the *Filter Cardinality* example below and [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md).

> ⚠️ **Corrected from the original note.** The original association had only `_Makt.matnr = Mara.matnr`. `MAKT` holds one row per material and language, so that association could return several rows and the declared `[0..1]` was wrong (CDS Rule 4.3). The language condition has been added to the `on` clause. Read texts through a language-filtered association (CDS Rule 4.9).

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATTEXT` exists. As a DDIC-based view on the SAP tables `MARA` and `MAKT`, it is verified on-premise only (CDS Rule 14.2).

### Multi Cardinality

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_DEMOSO'

define view ZSM_I_DemoSalesOrder
  as select from snwd_so as SO

  association [1..*] to snwd_so_i as _Item  on _Item.parent_key = $projection.SalesOrder
  association [1..1] to snwd_bpa  as _Buyer on _Buyer.node_key  = SO.buyer_guid

{
  key SO.node_key         as SalesOrder,

      SO.so_id            as SalesOrderID,
      SO.currency_code    as Currency,
      SO.gross_amount     as GrossAmount,
      SO.net_amount       as NetAmount,

      _Item.tax_amount    as TaxAmount,
      _Buyer.phone_number as PhoneNumber
}
```

`_Item` (sales order items) is `[1..*]` — a sales order always has at least one item and can have many. `_Buyer` (business partner) is `[1..1]` — exactly one related row is expected.

> ⚠️ **Corrected from the original note.** Two corrections: (1) the comma after `_SOI.tax_amount` was missing — in real DDL source that is a syntax error, since every element except the last must be comma-separated. (2) The `_BPA` association joined the business-partner key to the *sales order* key (`_BPA.node_key = $projection.SalesOrder`), which is not a meaningful relationship; it now joins on the order's buyer reference instead.

> 📝 **A `[1..*]` path in the element list is allowed** — but be deliberate about it. Exposing `_Item.tax_amount` from a to-many association can **multiply the result rows** (one row per matching item), which changes the granularity of the view. That is sometimes exactly what you want; when it is not, filter the path down to a single row (see *Filter Cardinality*, below) or model the relationship as a separate item view (CDS Rule 4.5).

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_DEMOSO` exists. It reads the `SNWD_*` tables of the Enterprise Procurement Model demo, so it is verified on-premise only (CDS Rule 14.2).

### Filter Cardinality (Association with a Filter Condition)

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_DEMOPROD'

define view ZSM_I_DemoProduct
  as select from snwd_pd as Product

  association [0..*] to snwd_texts as _ProductText on _ProductText.parent_key = $projection.ProductNameGuid

{
  key Product.node_key                                       as ProductKey,

      Product.product_id                                     as ProductID,
      Product.name_guid                                      as ProductNameGuid,
      _ProductText[language = $session.system_language].text as ProductName
}
```

The `[language = $session.system_language]` filter is applied **on the association path**, restricting the `[0..*]` texts down to a single row in the current user's logon language — a very common pattern for text associations (CDS Rule 4.9). See [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md).

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_DEMOPROD` exists. It reads the `SNWD_*` demo tables, so it is verified on-premise only (CDS Rule 14.2).

### Parent-Child Cardinality

> **Lifecycle:** `ABAP CLOUD / MODERN CONTEXT`. A to-parent association belongs to a composition, the structure of a RAP business object. RAP itself is outside this guide; it is only the consumer of this model.

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Order'

define root view entity ZSM_I_Order
  as select from zsm_t_order

  composition of exact one to many ZSM_I_OrderItem as _Item

{
  key order_id    as OrderId,
      customer_id as CustomerId,

      _Item
}
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Order item'

define view entity ZSM_I_OrderItem
  as select from zsm_t_orderitem

  association to parent ZSM_I_Order as _Order
    on $projection.OrderId = _Order.OrderId

{
  key order_id as OrderId,
  key item_no  as ItemNo,
      material as Material,

      _Order
}
```

The parent defines the composition to its children, and each child points back with exactly one `association to parent`. A to-parent association has no explicit cardinality; it is always to-one ([to-parent associations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_to_parent_assoc_v2.htm)). A root entity defines no to-parent association ([compositions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_composition_v2.htm)).

> ⚠️ **Corrected from the original note.** The original note showed a single view with `association to parent ZSM_I_002 as _T2 on _T2.UUID = $projection.UUID` and described it as the way to model **hierarchical / recursive** relationships, such as an org unit and its parent org unit. That is not what a to-parent association is for. It is the child side of a composition, and its target must define the matching composition. A to-parent association also cannot point to its own entity, so it cannot model a recursive hierarchy ([to-parent associations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_to_parent_assoc_v2.htm)). The example now shows both sides of the composition, on test tables.

> 📝 **Activation record.** Both view entities were activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_order` (fields `order_id`, `customer_id`) and `zsm_t_orderitem` (fields `order_id`, `item_no`, `material`). They were activated together, because each refers to the other. The active sources were read back and matched on both systems. The customer field was renamed from `customer` to `customer_id`, the name the other chapters use for this table, and both views were activated again in both systems on recreated test tables.

### Projection Cardinality

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATTEXTAL'

define view ZSM_I_MaterialTextAlias
  as select from mara as Mara

  association [0..1] to makt as _MaterialText on  _MaterialText.matnr = $projection.MaterialNo
                                              and _MaterialText.spras = $session.system_language

{
  key Mara.matnr          as MaterialNo,
      _MaterialText.maktx as MaterialText
}
```

Notice the `on` condition references `$projection.MaterialNo` — the **exposed alias**, not the source field `Mara.matnr`. `$projection` refers to the elements of the view's own element list, under the names they have there ([associations in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v1.htm)). In a view entity, fields of the element list in an `on` condition must carry the `$projection` prefix ([associations in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm)). This is a common way to keep join conditions readable when the underlying field names differ from the exposed ones (CDS Rule 4.4).

> ⚠️ **Corrected from the original note.** The original text said `$projection` works "because the association is declared *after* the field is exposed". The association is in fact written *before* the element list, and the pages checked state no rule about the order of declaration. What matters is that the field is an element of the element list. The original association also lacked the language condition; see *Default Cardinality* above.

> 📝 **Activation record.** This view was activated in Standard ABAP. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATTEXTAL` exists. As a DDIC-based view on `MARA` and `MAKT`, it is verified on-premise only (CDS Rule 14.2).

## `$projection` vs. direct field reference

| Reference | Meaning |
|---|---|
| `Mara.matnr` | The field as it exists in the source table/alias. |
| `$projection.MaterialNo` | The field **as exposed** by this view (the aliased name). Useful when an association needs to refer to the view's own renamed output. |

> ⚠️ If `$projection` points to a path expression, a literal or an expression of the element list, the association itself can no longer be exposed in the element list ([associations in view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm), CDS Rule 4.4).

## Common Mistakes

- ❌ Declaring `[1..1]` when the relationship can actually be empty — leads to unexpected `NULL`/blank results being treated as "should always exist" (CDS Rule 4.3).
- ❌ Forgetting to filter text associations by language (`$session.system_language`), returning multiple rows per key over `[0..*]` when only one text is expected (CDS Rule 4.9).
- ❌ Declaring `[0..1]` to a text table without a language condition: the data has one row per language, so the declared cardinality is wrong (CDS Rule 4.3).
- ❌ Confusing `$projection` with the source alias — `$projection` refers only to elements of the current view's element list.
- ❌ Using `association to parent` for a recursive hierarchy. It is the child side of a composition and cannot point to its own entity.

## Performance Considerations

- Associations are **lazy** — an association that is never referenced in the field list, `WHERE`, or another association does **not** generate a join in the compiled SQL. This is the core performance advantage over always-joining (CDS Rule 4.1).
- Overusing deep association chains (`_A._B._C.field`) in filters can still generate expensive multi-way joins — check the generated SQL (`ST05`) if a view feels slow. Write a filter you repeat in several paths identically, so that the paths can share one join (CDS Rule 11.2).

## SAP Best Practices

- Prefer associations over joins for **optional** or **navigational** relationships; reserve joins for data that's always needed (see [Join.md](Join.md), CDS Rule 4.1).
- Always model the **correct cardinality** — RAP and Fiori Elements use it to decide things like whether to show a "1" vs. a table for a navigation property. In view entities, state it in words (CDS Rules 4.2 and 4.3).
- Name associations with a leading underscore (`_MaterialText`, `_Item`) — this is the SAP-wide naming convention for CDS associations (CDS Rule 2.3).

## Interview Notes

- **Q: What is the difference between an association and a join in CDS?**
  A: An association is a *declared, lazily-resolved* relationship exposed via path expressions; it only becomes a SQL join if a consumer actually uses fields from it. A join is *always* executed as part of the view's SQL, regardless of whether the joined fields are used.
- **Q: What does cardinality `[0..1]` mean?**
  A: Zero or one related row exists for each row of the source entity.
- **Q: What is `association to parent` for?**
  A: It is the child side of a composition: the child points back to the entity that defines the composition. It is always to-one and cannot point to its own entity.

## Related Chapters

- [Join.md](Join.md) — the alternative when the join must always execute
- [Path-Expression.md](Path-Expression.md) — path attributes, join types and where a path may stand
- [Extend.md](Extend.md) — adding fields/associations to an existing view
- [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md) — `$session` used in association filters
