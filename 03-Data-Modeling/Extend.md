# CDS View Extensions — `extend view`

> **CDS generation:** The original note documents the **classic** extension model — `extend view`, applied to DDIC-based views. View entities use `extend view entity`, shown in [View Entity Extension](#view-entity-extension) (CDS Rule 9.2). Do not assume the annotations of the classic form transfer unchanged. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

A **CDS view extension** adds new fields, associations, or annotations to an *existing* CDS view **without modifying its original source code**. The extension is a separate DDL source object that references the base view by name.

## Why is it used?

- To enrich a view (often a **standard SAP** view you must not modify directly) with custom (`Z`/`Y`) fields.
- To keep custom enhancements cleanly separated from standard/original code — surviving upgrades, since the original view object is untouched.
- To add fields conditionally per customer/industry without bloating the base view.

## When should it be used?

Use `extend view` whenever you need to add fields to a view you don't own (SAP standard views) or want to keep custom additions physically separate from a base view for maintainability — instead of copying and modifying the original view (CDS Rule 9.1).

> ⚠️ **Corrected from the original note.** The original note said the base view must set `@Metadata.allowExtensions: true`. That annotation is the prerequisite for **metadata extensions**, not for view extensions (CDS Rule 9.3). Which view extensions are possible is governed by `@AbapCatalog.viewEnhancementCategory`: with the default or `#PROJECTION_LIST`, a view without aggregates and without `UNION` can be extended; `#GROUP_BY` and `#UNION` open views with aggregates or unions; `#NONE` forbids extensions ([EXTEND VIEW](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_extend_view.htm)). The example below activated without `@Metadata.allowExtensions`. See [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md).

## Syntax and Example (original note)

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The ABAP Keyword Documentation recommends `EXTEND VIEW` for DDIC-based views, which it lists as obsolete. Extend a view entity with `EXTEND VIEW ENTITY` (CDS Rule 9.2).

### Base View

```abap
// base view that allows extensions of its element list
@AbapCatalog.sqlViewName: 'ZSM_SQ_ITEM'
@AbapCatalog.viewEnhancementCategory: [#PROJECTION_LIST]

define view ZSM_I_Item
  as select from zsm_t_item as T1

  association [0..1] to zsm_t_itemdesc as _ItemDesc on _ItemDesc.item_id = T1.item_id

{
  key T1.item_id            as ItemId,
      _ItemDesc.description as Description
}
```

### Extension

```abap
// extension of ZSM_I_Item
@AbapCatalog.sqlViewAppendName: 'ZSM_SQ_ITEMEXT'
@EndUserText.label: 'ZSM_I_Item Extend View'

extend view ZSM_I_Item with ZSM_XV_ItemExt
{
  T1.item_value         as ZZItemValue,
  _ItemDesc.explanation as ZZExplanation
}

// => ZSM_I_Item = ItemId, Description, ZZItemValue, ZZExplanation
```

> 📝 The original note named the base view `ZSM_I_001` and the extension `ZSM_I_EXT_001`, on the numbered tables `zsm_t_001` and `zsm_t_002` with a field called `key`. The example now uses descriptive names: `ZSM_XV_` for the extension (CDS Rule 2.1), the `ZZ` prefix for added elements (CDS Rule 9.4), and the test tables `zsm_t_item` (fields `item_id`, `item_value`) and `zsm_t_itemdesc` (fields `item_id`, `description`, `explanation`). The `@Metadata.allowExtensions: true` line of the base view has been removed, because view extensions do not need it.

> 📝 **Activation record.** The base view and the extension were activated in Standard ABAP, on the test tables above. The active sources were read back and matched, and the generated DDIC view `ZSM_SQ_ITEM` and the append view `ZSM_SQ_ITEMEXT` exist. DDIC-based views and `EXTEND VIEW` are verified on-premise only (CDS Rule 14.2).

### Keyword-by-keyword explanation

| Element | Meaning |
|---|---|
| `@AbapCatalog.sqlViewAppendName` | The name of the DDIC append view generated for this extension (analogous to `sqlViewName` for a base view). It is mandatory ([EXTEND VIEW](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_extend_view.htm)). |
| `extend view <base> with <extension-name>` | Declares this DDL source as an extension of `<base>`, identified by `<extension-name>`. |
| `{ ... }` | The **additional** elements contributed by this extension — added to the base view's result set. The extension can read all fields of all data sources of the base view and follow its associations. |

After activation, consumers selecting from `ZSM_I_Item` automatically see all four fields: `ItemId`, `Description` (from the base view) plus `ZZItemValue`, `ZZExplanation` (from the extension) — as if they had always been part of the original view.

## View Entity Extension

> **Lifecycle:** `CURRENT / RECOMMENDED`. Extend a view entity with `extend view entity` ([EXTEND VIEW ENTITY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_extend_view_entity.htm)).

The base view entity allows extensions of its element list:

```abap
// the element list may be extended
@AbapCatalog.viewEnhancementCategory: [#PROJECTION_LIST]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document items, extensible'

define view entity ZSM_I_SalesDocExtensible
  as select from zsm_t_salesdoc as Item
{
  key Item.vbeln as SalesDocument,
  key Item.posnr as SalesDocumentItem,
      Item.auart as SalesDocumentType
}
```

The extension `ZSM_XV_SalesDocExt` (ABAPGuide Rule 2.6) adds two fields of the same table:

```abap
// adds the material and the creation date to the base view
extend view entity ZSM_I_SalesDocExtensible with
{
  Item.matnr as ZZMaterial,
  Item.ersda as ZZCreatedOn
}
```

Compared with the classic form:

- The statement names only the base view. The extension is identified by the name of its data definition, `ZSM_XV_SalesDocExt`; there is no `with <extension-name>` and no `sqlViewAppendName`, because a view entity has no DDIC view.
- The extension reads the data source through the alias of the base view (`Item`), as the classic form does.
- Added elements start with `ZZ` (CDS Rule 9.4).

> 📝 **Activation record.** The base view entity and the extension were activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`, and passed the syntax check without messages. The active sources were read back and matched on both systems. No read was run.

## Common Mistakes

- ❌ Setting `@AbapCatalog.viewEnhancementCategory: [#NONE]` on a view that is meant to be extended, or forgetting `#GROUP_BY` or `#UNION` on an aggregating or union view (CDS Rule 9.3).
- ❌ Expecting `@Metadata.allowExtensions: true` to allow a view extension — it allows metadata extensions only (CDS Rule 9.3).
- ❌ Referencing an alias (`T1`, `_ItemDesc`) from the base view's `FROM`/association clause that isn't actually exposed the same way — the extension shares the base view's data sources, so aliases must match.
- ❌ Adding fields with names that collide with existing fields in the base view. Start every added element with `ZZ` (CDS Rule 9.4).

## Performance Considerations

- An extension adds fields to the same underlying SQL statement — it does not introduce a separate round trip, but any additional joins/associations it brings in do add to the query cost like any other field.
- Multiple extensions on the same base view are all merged at activation; keep them lean to avoid an ever-growing, hard-to-trace field list.

## SAP Best Practices

- Use an extension (rather than copying/modifying) whenever extending **standard SAP** CDS views, to remain upgrade-safe (CDS Rule 9.1): `extend view entity` for a view entity, `extend view` for a DDIC-based view (CDS Rule 9.2).
- Keep custom extensions in a dedicated package/namespace, clearly separated from standard objects.
- Document, in the extension's `@EndUserText.label` or a comment, *why* the extension exists and what it adds — this context is easy to lose once the extension lives in a separate object from the base view.

## Interview Notes

- **Q: Why would you use an extension (`extend view entity`, or `extend view` for a DDIC-based view) instead of directly modifying a CDS view?**
  A: To add custom fields to a standard SAP view without modifying SAP's original object — keeping the customization upgrade-safe and cleanly separated (also required, since standard objects usually cannot be modified directly).
- **Q: What must the base view declare for an extension to be possible?**
  A: An `@AbapCatalog.viewEnhancementCategory` that allows it: `#PROJECTION_LIST`, the default, for a plain view, plus `#GROUP_BY` or `#UNION` for views with aggregates or unions. `#NONE` forbids extensions. `@Metadata.allowExtensions` is not needed; it is for metadata extensions.

> ⚠️ **Corrected from the original note.** The original answer named `@Metadata.allowExtensions: true` as the prerequisite; see the correction under *When should it be used?*.

## Related Chapters

- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — `allowExtensions` and `viewEnhancementCategory` details
- [Association.md](Association.md) — associations referenced from within an extension
- [Union.md](Union.md) — union views need `#UNION` to be extensible
- [CDS-Cookbook Extension/](https://github.com/serhatmercan/CDS-Cookbook/tree/master/Extension) — 22 extension recipes on SAP standard views
