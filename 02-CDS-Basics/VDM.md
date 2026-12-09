# Virtual Data Model — interface, composite and consumption views

> **CDS generation:** The `@VDM` annotations have entity scope and are written the same way in both generations. The examples are view entities and were activated as such. The annotation documentation (KTD) `VDM` was found only in ABAP for Cloud Development. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

The virtual data model (VDM) is SAP's way of arranging CDS views in layers. Each view has a type. Interface views are the reusable base, and consumption views serve one application. The `@VDM` annotations record which layer a view belongs to.

The ABAP Keyword Documentation lists the `@VDM` annotations with their values, but it describes none of them ([framework-specific annotation syntax](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_frmwrk_tables.htm)). The same page says that the documentation of an annotation can also be found in its knowledge transfer document (KTD) in ADT. This chapter states what the annotation definition `VDM` and its KTD say. It adds nothing that these sources do not support.

> 📝 The SAP Help Portal page that the annotation table links to for the `VDM` annotations could not be read as text. Neither could the glossary entries for the VDM. Open the annotation in ADT to see what your system offers.

## Why is it used?

- **A reusable base.** An interface view is meant for reuse, so many consumers can read the same model instead of each joining the tables again.
- **A clear boundary.** A consumption view serves one application. It can change with that application while the interface views below it stay stable.
- **Tools can tell the layers apart.** The KTD says the annotations let VDM-based functions, such as view browsers, interpret the views correctly.

## When should it be used?

- When you build several views on the same data: put the shared model into interface views and the application-specific part into a consumption view.
- When a service, an analytical query or a UI reads the data: let it read a consumption view (CDS Rule 10.1).
- When SAP already delivers a released interface view for the data: build on it instead of on SAP's tables (CDS Rule 1.7).

## The View Types

`@VDM.viewType` takes one of six values, each listed in the annotation definition. Its KTD describes them as follows (paraphrased):

| Value | What the KTD says it is |
|---|---|
| `#BASIC` | An interface view for reuse. Basic views form the core data basis and hold no redundant data. |
| `#COMPOSITE` | A reusable interface view whose data is derived from basic views or composed of them. |
| `#CONSUMPTION` | A view for a specific application purpose, based on basic, composite or transactional views. |
| `#TRANSACTIONAL` | A special composite view that defines the transactional runtime of an object, draft included. |
| `#EXTENSION` | A technical carrier view for key user field extensibility, also called an extension include view. |
| `#DERIVATION_FUNCTION` | A view that defines derivations for parameter and filter values, used together with `@Consumption.derivation` and `@Consumption.filter`. |

The other `@VDM` annotations:

| Annotation | Values | What the KTD says |
|---|---|---|
| `@VDM.private` | Boolean, `true` when written without a value | A private view is a technical helper view. Only those who define it may use it. |
| `@VDM.lifecycle.contract.type` | `#PUBLIC_LOCAL_API`, `#PUBLIC_REMOTE_API`, `#SAP_INTERNAL_API`, `#NONE` | The intended publication or use of the view as an API. Without the annotation, basic and composite views count as system-internal APIs, transactional views as SAP-internal, and private and consumption views have no stability contract. |
| `@VDM.lifecycle.status` | `#DEPRECATED` | SAP-internal lifecycle information, not the deprecation that customers must act on. That is the API state of the entity, and `@API.releaseState` on elements. |
| `@VDM.lifecycle.successor` | name | The successor of a deprecated entity or element. |
| `@VDM.usage.type` | `#ACTION_PARAMETER_STRUCTURE`, `#ACTION_RESULT_STRUCTURE`, `#EVENT_SIGNATURE`, `#TRANSACTIONAL_PROCESSING_SERVICE` | The usage scenario that the view supports. |
| `@VDM.viewExtension` | Boolean | Marks an extension of a VDM view. It is not combined with `@VDM.viewType`, `@VDM.private` or `@VDM.lifecycle`, which the extension takes over from the extended view. |

> ⚠️ **VERSION-DEPENDENT: `@VDM` annotation definition.** In ABAP for Cloud Development, the definition also offers `#DECOMMISSIONED` and `decommissioningPlannedForYearMonth` under `@VDM.lifecycle`. There, `@VDM.private` is released for cloud development too. In Standard ABAP, the definition matches the ABAP Keyword Documentation table. Check the annotation definition `VDM` in your system.

## Which Layer Reads Which

The KTD states the direction of the layers. Composite views build on basic views; consumption views build on basic, composite or transactional views. It names no data source for basic views, and it does not forbid other directions.

```
consumption view   (#CONSUMPTION)   ZSM_C_
        │ reads
composite view     (#COMPOSITE)     ZSM_I_
        │ reads
basic view         (#BASIC)         ZSM_I_
        │ reads
table or released SAP view
```

This guide follows that direction: a view reads views of a lower layer, and only its application reads a consumption view. That is a team convention, not a check.

> ⚠️ The annotation does not enforce the direction. The KTD says that VDM annotations have no influence on runtime. Whether the syntax check rejects a basic view that reads a consumption view was not tested; this chapter tests only the values of `@VDM.viewType`.

## Prefixes and Annotations in This Guide

The sources say nothing about name prefixes. The prefixes are the guide's own, from the naming table of ABAPGuide Rule 2.6 (CDS Rule 2.1):

| Prefix | Layer | Annotation |
|---|---|---|
| `ZSM_I_` | Basic and composite interface views | `@VDM.viewType: #BASIC` or `#COMPOSITE` |
| `ZSM_C_` | Consumption and projection views | `@VDM.viewType: #CONSUMPTION` for a consumption view |
| `ZSM_R_` | Restricted reuse view, the base of a RAP business object | No VDM view type matches it; the RAP model consuming it is out of scope here. |
| `ZSM_P_` | Private helper views | `@VDM.private: true` |

> 📝 ABAPGuide Rule 2.6 links its CDS prefixes to the VDM view types. The VDM sources used here name no prefixes at all, so that link is unconfirmed: it carries a **[verify]** in ABAPGuide.

## A Three-Layer Chain

The chain reads the test table `zsm_t_order` (key `order_id`, plus `customer_id`, `order_date` and `status`), the same table as [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md).

> **Lifecycle:** `CURRENT / RECOMMENDED`. New views are built in layers: interface views for reuse, a consumption view for each application.

The basic view renames the columns and adds nothing else:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'VDM chain: basic interface view of orders'
@VDM.viewType: #BASIC

define view entity ZSM_I_VdmOrder
  as select from zsm_t_order
{
  key order_id    as OrderId,
      customer_id as CustomerId,
      order_date  as OrderDate,
      status      as Status
}
```

The composite view derives new data from the basic view:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'VDM chain: composite view of orders'
@VDM.viewType: #COMPOSITE

define view entity ZSM_I_VdmCustomerOrders
  as select from ZSM_I_VdmOrder
{
  key CustomerId,
      count( * )       as OrderCount,
      max( OrderDate ) as LastOrderDate
}
group by
  CustomerId
```

The consumption view shapes the data for one application, here customers with more than one order:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'VDM chain: consumption view of orders'
@VDM.viewType: #CONSUMPTION

define view entity ZSM_C_VdmCustomerOrders
  as select from ZSM_I_VdmCustomerOrders
{
  key CustomerId,
      OrderCount,
      LastOrderDate
}
where
  OrderCount > abap.int4'1'
```

> 🔐 The chain reads test data and so has no role. A real chain that holds restricted data needs a role on every view that ABAP SQL reads (CDS Rule 8.1), and the consumption view can take over the conditions of the interface view (CDS Rule 8.5).

> 📝 **Activation record.** `ZSM_I_VdmOrder`, `ZSM_I_VdmCustomerOrders` and `ZSM_C_VdmCustomerOrders` were activated in Standard ABAP and in ABAP for Cloud Development, and passed the syntax check without messages. The active sources were read back and matched on both systems. No read was run.

> 📝 **Negative test.** On both systems, a view entity with `@VDM.viewType: #INTERFACE` failed the syntax check with `Invalid annotation enum value '#INTERFACE'`. The check accepts only the values of the annotation definition (CDS Rule 3.7).

## What the Annotation Does and Does Not Do

- **It classifies.** The view type records the role of a view for readers and for VDM-based tools.
- **It has no runtime effect.** The KTD says so directly: no runtime engine depends on the VDM annotations. A view reads the same data with or without them.
- **It is checked for its values.** The syntax check rejects a value that the annotation definition does not list, as the negative test shows.
- **It is not a release.** `@VDM.lifecycle.contract.type` states an intention. Whether you may build on a SAP view is decided by its release state ([released API](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenreleased_api_glosry.htm), CDS Rule 1.7), not by its `@VDM` annotations or its `I_` prefix.

## Building on Released SAP Views

SAP's interface views are the natural base for your own basic and composite views. Read SAP data through a released `I_` view where one exists, not through SAP's tables (CDS Rule 1.7). A released view keeps its interface stable under the C1 contract, while a table layout can change.

> ⚠️ `@VDM.lifecycle.status: #DEPRECATED` is SAP-internal information. The deprecation a customer must act on is the API state of the view, shown in its properties in ADT. Check the API state before you build on a SAP view.

## Common Mistakes

- ❌ Treating `@VDM.viewType` as a technical setting — it changes nothing at runtime; a wrong value only misleads readers and tools.
- ❌ Inventing a value such as `#INTERFACE` — the syntax check rejects it; an interface view is `#BASIC` or `#COMPOSITE`.
- ❌ Exposing a basic or composite view in a service — expose a consumption or projection view (CDS Rule 10.1).
- ❌ Building an interface view on a consumption view — the dependency then points the wrong way, and the annotation does not stop it.
- ❌ Taking an `I_` prefix or a `@VDM.lifecycle.contract.type` value as proof that a SAP view is released — check its release state (CDS Rule 1.7).

## Performance Considerations

- Every read of a view above an aggregating layer includes that aggregation. How the database handles the stacked views was not measured here (CDS Rule 11.1).
- Keep aggregations such as the one in `ZSM_I_VdmCustomerOrders` where every consumer needs them. A consumer that needs single orders should read the basic view, not undo an aggregate.
- Filter in the layer where the data enters (CDS Rule 11.2); the consumption view's `WHERE` above an aggregate filters groups only after they are built.

## SAP Best Practices

- Give every view its layer: a `ZSM_I_` view with `#BASIC` or `#COMPOSITE`, a `ZSM_C_` consumption view with `#CONSUMPTION`, a helper view with `@VDM.private: true` (CDS Rules 2.1 and 3.9).
- Build basic views on your tables or on released SAP views (CDS Rule 1.7), composite views on basic views, and consumption views on the interface layer.
- Keep application-specific filters, texts and UI annotations in the consumption view or its metadata extension (CDS Rule 3.6), so the interface views stay reusable.
- Leave `@VDM.lifecycle` and `@VDM.usage` to the frameworks that need them; their values describe API contracts and usage scenarios.

## Interview Notes

- **Q: What are the main VDM view types?**
  A: Basic and composite views are reusable interface views. Consumption views serve one application and build on the interface views. There are also transactional, extension and derivation-function views.
- **Q: Does `@VDM.viewType: #CONSUMPTION` change how the view runs?**
  A: No. The VDM annotations only classify the view for readers and tools; SAP's annotation documentation says they have no influence on runtime.
- **Q: Which views should a service expose?**
  A: Consumption or projection views made for it, not the interface views below them (CDS Rule 10.1).
- **Q: Is a SAP view released because its name starts with `I_`?**
  A: No. The release state decides, not the prefix or a VDM annotation.

## Related Chapters

- [Main.md](Main.md) — the first CDS view
- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — `@VDM.viewType` among the other entity annotations
- [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) — exposing consumption views in a service
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — roles on each layer
- [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md) — the test table `zsm_t_order`
