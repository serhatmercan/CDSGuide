# Global Annotations — annotations on the whole entity

> **CDS generation:** Several annotations below are **specific to DDIC-based views** and are not allowed in view entities — notably `@AbapCatalog.sqlViewName`, `@AbapCatalog.buffering`, `@AbapCatalog.compiler.compareFilter` and `@AbapCatalog.preserveKey`. `@ClientHandling.*` is not allowed in view entities either; it applies to DDIC-based views and table functions. Others belong to the pre-RAP transactional model rather than RAP. The three notes after the reference table spell out which is which; see also [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

**Global annotations** are applied at the **view level** (placed before `define view`), affecting the CDS view as a whole — buffering, access control, OData exposure, view type, analytics behavior, and more.

## Why is it used?

Global annotations turn a plain SQL view definition into a rich, semantically described artifact that SAP tools (Fiori Elements, Gateway, Analytics, RAP) can interpret automatically, without additional manual configuration.

## When should it be used?

Apply global annotations whenever the *view as a whole* needs a behavior or piece of metadata — as opposed to **local (element-level) annotations**, which describe individual fields (see [Annotation-Local.md](Annotation-Local.md)).

## Reference List (original note, explained)

> ⚠️ **CONCEPTUAL CATALOGUE — one list of many annotations, not a source that activates.** It mixes DDIC-only annotations, pre-RAP transactional flags, an analytical query and UI annotations that point to elements no view here defines. Every annotation in it exists in the annotation definitions (checked against the definitions of an on-premise system); the complete, activated example is in [Annotation-LocalEx.md](Annotation-LocalEx.md#activated-example).

```abap
// Global Annotations for CDS Views
@AbapCatalog:

{
  buffering: {
    // View Buffer Property Status: ACTIVE || SWITCHED_OFF || NOT_ALLOWED
    status: #ACTIVE,

    // View Buffer Property Type: SINGLE || GENERIC || FULL || NONE
    type: #FULL
  },

  compiler: {
    // Compare Filter Behavior: true || false
    compareFilter : true
  },

  // Key Derivation - > true: From CDS Key || false: From Tables (obsolete)
  preserveKey : true,

  // View Name(SE11)
  sqlViewName : 'ZSM_SQ_SALESORD',

  // View Enhancement Category: GROUP_BY || NONE || UNION || PROJECTION_LIST
  viewEnhancementCategory :[#NONE]
}

// Check Access Control = #CHECK || #MANDATORY || #NOT_ALLOWED || #NOT_REQUIRED || #PRIVILEGED_ONLY
@AccessControl.authorizationCheck: #NOT_REQUIRED

// Analytics Query
@Analytics.query : true

// Client Handling Algorithm: AUTOMATED || NONE || SESSION_VARIABLE
@ClientHandling.algorithm : #SESSION_VARIABLE

// Consumption Ranking
@Consumption.ranked : true

// CDS Description
@EndUserText.label : 'CDS Description'

// Allow Metadata Extensions: true || false
@Metadata.allowExtensions : true

@ObjectModel:

{
  createEnabled: true,
  deleteEnabled: true,
  updateEnabled: true,

  usageType: {
    // Data Class: CUSTOMIZING || MASTER || META || MIXED || ORGANIZATIONAL || TRANSACTIONAL
    dataClass: #MIXED,

    // Service Quality: A || B || C || D || X || P
    serviceQuality: #X,

    // Size Category: S || M || L || XL || XXL
    sizeCategory: #S
  },

  query: {
    // Implemented By: Class Name
    implementedBy: 'ABAP:ZCL_ZSM_SALESORDER_QUERY'
  }
}

// Display OData Service
@OData.publish: true

// Searchable
@Search.searchable: true

@UI:

{
  chart:[{
    chartType: #COLUMN,
    dimensionAttributes: {
        dimension: 'SalesDocument',
        role: #SERIES
    },
    dimensions :['SalesDocument'],
    measureAttributes:[{
        measure: 'NetAmount',
        role: #AXIS_1
    },
    {
        measure: 'NetPriceAmount',
        role: #AXIS_1
    }],
    measures:['NetAmount', 'NetPriceAmount'],
    title: 'Order Net Amount',
    qualifier: 'ChartLineItem'
  }],

  headerInfo: {
    description: {
        type: #STANDARD,
        value: 'CustomerName'
    },
    title: {
        type: #STANDARD,
        value: 'SalesOrderID'
    },
    typeName: 'Purchase Order',
    typeNamePlural: 'Purchase Orders'
  },

  presentationVariant:[{
    maxItems: 5,
    sortOrder:[{
        by: 'Matnr',
        direction: #DESC
    }],
    qualifier: 'Top5Changed',
    visualizations:[{
        type: #AS_LINEITEM
    }]
  }]
}

// View Types: BASIC || COMPOSITE || CONSUMPTION || EXTENSION || DERIVATION_FUNCTION || TRANSACTIONAL
@VDM.viewType: #CONSUMPTION
```

> ⚠️ **Corrected from the original note.** Four details were fixed: `maxItems` is an integer in the annotation definition, so `'5'` became `5`; the value lists in the comments of `buffering` and `authorizationCheck` were incomplete; the comment on `@Metadata.allowExtensions` now says *metadata* extensions; and the names follow the naming rules (`ZSM_SQ_` for the SQL view name, CDS Rule 2.5; `zcl_zsm_` for the class, ABAPGuide Rule 2.6). The original names were `ZSM_CDS_001` and `ZSM_CL_IM_QUERY`.

## Annotation-by-Annotation Reference

| Annotation | Purpose |
|---|---|
| `@AbapCatalog.sqlViewName` | **DDIC-based views only.** Name of the generated DDIC view: at most 16 characters, prefix `ZSM_SQ_` (CDS Rule 2.5). |
| `@AbapCatalog.buffering` | **DDIC-based views only.** Enables classic table buffering on the *generated database view* — `status: #ACTIVE/#SWITCHED_OFF/#NOT_ALLOWED` (default `#SWITCHED_OFF`), `type: #SINGLE/#GENERIC/#FULL/#NONE`. View entities have no generated view and use a separate mechanism (see the buffering note below). |
| `@AbapCatalog.compiler.compareFilter` | **DDIC-based views only.** With `true`, identical filter conditions of an association used in several path expressions are compared, and the join is created only once. Without the annotation the value is `false`. In a view entity the annotation is not allowed, because the filters are always compared ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm), CDS Rule 11.2). |
| `@AbapCatalog.preserveKey` | **DDIC-based views only, obsolete.** With `true`, the key of the generated DDIC view comes from the `key` elements of the CDS view; with `false`, it came from the base tables ([obsolete annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotation_obsolete.htm)). |
| `@AbapCatalog.viewEnhancementCategory` | Declares **how** the view may be extended: `#NONE`, `#PROJECTION_LIST` (fields only, the default), `#UNION` (union views), `#GROUP_BY` (aggregation). It alone governs [view extensions](../03-Data-Modeling/Extend.md); `@Metadata.allowExtensions` is not needed for them (CDS Rule 9.3). |
| `@AccessControl.authorizationCheck` | Declares whether a DCL role is evaluated on read (see [09-Security/AccessControl.md](../09-Security/AccessControl.md)). `#CHECK` — evaluated *if* a role exists, syntax warning if none. `#NOT_REQUIRED` — same runtime behaviour, no warning. `#MANDATORY` — a role must exist, or ABAP SQL access ends in a runtime error. `#NOT_ALLOWED` — access control is **switched off**; any role is ignored at runtime. `#PRIVILEGED_ONLY` — for dedicated frameworks only. Note that `#NOT_ALLOWED` is the least protective value, not the most (CDS Rule 3.1). |
| `@Analytics.query` | Marks the view as an analytical query, consumable by SAP Analytics tools / `RSRT`. |
| `@ClientHandling.algorithm` | **DDIC-based views and table functions; not allowed in view entities.** Selects *how* client handling is implemented internally. In a DDIC-based view: `#AUTOMATED` (the default), `#SESSION_VARIABLE`, or `#NONE`, which is allowed only with `@ClientHandling.type: #CLIENT_INDEPENDENT`. `#AUTOMATED` and `#SESSION_VARIABLE` produce the same result for a client-specific view; `#SESSION_VARIABLE` can improve performance by concentrating on a single client. Client dependency itself is determined by the **data sources** the view uses. In a table function, the syntax check permits only `#SESSION_VARIABLE` and `#NONE` (`Permitted values for @ClientHandling.algorithm are #SESSION_VARIABLE and #NONE`). In Standard ABAP, `#SESSION_VARIABLE` activated only together with an input parameter of type CLNT annotated with `@Environment.systemField: #CLIENT`; ABAP for Cloud Development does not allow that parameter ([06-Built-In-Functions/Function.md](../06-Built-In-Functions/Function.md), CDS Rule 1.4). See the client-handling note below. |
| `@Consumption.ranked` | Marks the entity for automatic ranking/sorting of search results in value-help scenarios, where the required search prerequisites are in place. |
| `@EndUserText.label` | Human-readable description, at most 60 characters (CDS Rule 3.2). |
| `@Metadata.allowExtensions` | Allows **metadata extensions** (`annotate entity`) for this entity (CDS Rule 3.6). It has nothing to do with [`extend view`](../03-Data-Modeling/Extend.md). |
| `@ObjectModel.createEnabled` / `updateEnabled` / `deleteEnabled` | Transactional capability flags evaluated by **SADL / BOPF** in the classic ABAP Programming Model for SAP Fiori. They are *not* how RAP declares capabilities — see the programming-model note below. |
| `@ObjectModel.usageType` | Declares the expected size and service quality — `sizeCategory` (expected number of rows the read scans), `serviceQuality` (performance class), `dataClass` (kind of data) (CDS Rule 11.3). |
| `@ObjectModel.query.implementedBy` | The ABAP class that implements the read, for example a query provider. Mandatory for a **custom entity** when working in ABAP Cloud; optional in other environments and in other entities, and not supported in abstract entities ([entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_entity_annotations.htm)). |
| `@OData.publish` | Auto-generates and exposes an OData service for this view (classic Gateway; see [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md)). Kept in existing views only; new services use a service definition and binding (CDS Rule 1.5). |
| `@Search.searchable` | Enables the view for SAP Enterprise Search / Fiori search. |
| `@UI.chart` / `headerInfo` / `presentationVariant` | UI metadata driving Fiori Elements list reports and analytical apps: chart definitions, object-page header, top-N presentation variants. Put them in a metadata extension (CDS Rule 3.6). |
| `@VDM.viewType` | Classifies the view's role in the Virtual Data Model. The annotation definition provides `#BASIC` (interface view), `#COMPOSITE`, `#CONSUMPTION`, `#EXTENSION`, `#DERIVATION_FUNCTION` and `#TRANSACTIONAL`. The layers and what the annotation does are described in [02-CDS-Basics/VDM.md](../02-CDS-Basics/VDM.md). |

> ⚠️ **Corrected from the original note.** The table said that `@AbapCatalog.viewEnhancementCategory` is "required alongside `@Metadata.allowExtensions`" for view extensions, and that `@Metadata.allowExtensions` allows `extend view`. `@Metadata.allowExtensions` allows metadata extensions only; view extensions depend on the enhancement category alone. A test confirmed it: an `extend view` activated on a base view without `@Metadata.allowExtensions` ([03-Data-Modeling/Extend.md](../03-Data-Modeling/Extend.md)). The rows for `compareFilter` ("optimizes filter comparisons at compile time") and `preserveKey` ("keeps the key definition stable") did not say what the annotations do; they now follow the ABAP Keyword Documentation.

> ⚠️ **VERSION-DEPENDENT: `@AbapCatalog.preserveKey`.** The ABAP Keyword Documentation lists it as obsolete: in current releases the key always comes from the `key` elements, and the annotation only leads to a syntax warning. Check the documentation of your release.

> 📝 The `@UI` annotations here show how UI metadata is attached to a CDS entity. The UI annotation vocabulary and what Fiori Elements makes of it are covered in [UIGuide](https://github.com/serhatmercan/UIGuide).

## Three Context Notes Worth Reading Once

These three annotations are the ones most often carried over from a classic view into a view entity, or from a pre-RAP model into a RAP one, where they no longer mean what the author expects.

### Client handling: classic vs. view entity

| | DDIC-based `define view` | `define view entity` / projection view |
|---|---|---|
| How it is configured | Explicitly, via `@ClientHandling.type` and `@ClientHandling.algorithm` | **Implicit and automatic** — client handling annotations are not required and not allowed |
| Default algorithm | `#AUTOMATED` (with `@ClientHandling.type` defaulting to `#INHERITED`) | n/a |
| What makes a view cross-client | The **data sources** it selects from, not the annotation | Same — determined by the data sources |

`#AUTOMATED` and `#SESSION_VARIABLE` produce the **same result** for a client-specific view; they differ only in how client handling is implemented internally, with `#SESSION_VARIABLE` able to improve performance by concentrating on a single client. Neither value turns a client-specific view into a cross-client one.

Do **not** carry `@ClientHandling` annotations into a view entity — client handling there is handled by the framework (CDS Rule 3.3). See [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md) for `$session.client`, and [02-CDS-Basics/Classic-vs-Modern.md](../02-CDS-Basics/Classic-vs-Modern.md) for the wider generational picture.

### `@ObjectModel` transactional flags belong to the pre-RAP model

> **Lifecycle:** `LEGACY / HISTORICAL REFERENCE`. `createEnabled`, `updateEnabled`, `deleteEnabled` and the other transactional `@ObjectModel` annotations belong to the model that came before RAP. Keep them in existing views only and leave them out of new ones (CDS Rule 3.8).

| Model | How create/update/delete capability is declared |
|---|---|
| Classic / pre-RAP (ABAP Programming Model for SAP Fiori) | `@ObjectModel.createEnabled` / `updateEnabled` / `deleteEnabled`, evaluated by **SADL / BOPF** |
| **RAP** | A **behavior definition** for the entity: `define behavior for <entity> { create; update; delete; ... }` |

The annotations are still evaluated in the SADL/BOPF scenarios they were designed for — the point is that they are *not* the RAP mechanism. Writing them on a RAP root or projection view does not give it transactional behaviour; a behavior definition does.

### Buffering: classic annotation vs. CDS entity buffer

`@AbapCatalog.buffering` configures classic table buffering on the **generated database view** of a DDIC-based CDS view, with the same prerequisites as buffering a classic database view. A view entity has no generated database view, so that annotation does not apply to it (CDS Rule 3.4).

Buffering for view entities is a separate mechanism: a **CDS entity buffer**, declared with the statement `define view entity buffer on <cds_view_entity>`, with the entity itself opting in via `@AbapCatalog.entityBuffer.definitionAllowed`. Two documented consequences are worth knowing: an entity that allows a buffer definition cannot be extended, and setting the annotation on a union view raises a syntax check warning, because a union may produce duplicate key records while the buffer needs a unique key in some scenarios (CDS Rule 11.4).

> ⚠️ **VERSION-DEPENDENT: CDS entity buffer.** Availability of the entity buffer depends on the release. Check the ABAP Keyword Documentation of your release before relying on it.

## Common Mistakes

- ❌ Enabling `@AbapCatalog.buffering` on a view with volatile/frequently-changing data — stale buffered data is a common, hard-to-diagnose production bug.
- ❌ Copying `@AbapCatalog.buffering`, `compiler.compareFilter`, `preserveKey` or `@ClientHandling.*` from a classic view into a view entity — none of them is allowed there (CDS Rule 3.3).
- ❌ Expecting `@ObjectModel.createEnabled`/`updateEnabled`/`deleteEnabled` to give a RAP entity transactional behaviour — that is what a behavior definition does (CDS Rule 3.8).
- ❌ Setting `@OData.publish: true` on internal/technical views not meant for external consumption.
- ❌ Setting `@Metadata.allowExtensions: true` to allow `extend view` — it allows metadata extensions only; the enhancement category governs view extensions (CDS Rule 9.3).
- ❌ Guessing `@ObjectModel.usageType.sizeCategory` instead of deriving it from the number of rows the read scans — ATC can check the declared values (CDS Rule 11.3).

> ⚠️ **Corrected from the original note.** The original list said that a missing `@Metadata.allowExtensions: true` makes `extend view` fail, and that `sizeCategory` changes how consuming tools such as Fiori Elements page their data. The first is wrong (see above); the pages checked say nothing about paging, so the second has been reduced to what CDS Rule 11.3 states.

## Performance Considerations

- **Buffering** is powerful but only appropriate for master/customizing data that rarely changes — never buffer transactional data.
- `@Analytics.query: true` is meant for the analytic engine. It is a framework-specific annotation, which the ABAP runtime does not evaluate ([entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_entity_annotations.htm)), so an ABAP SQL read of the view runs exactly as it would without it; the annotation matters only to analytical consumers.
- `@ObjectModel.usageType.serviceQuality` sets limits such as the number of tables a read may access; ATC can check them (CDS Rule 11.3).

## SAP Best Practices

- Set `@AccessControl.authorizationCheck` explicitly on every entity — `#CHECK` for consumption/root views, with the DCL role, since the annotation on its own enforces nothing. Use `#NOT_REQUIRED` only with a comment that says why no restriction is needed (CDS Rule 3.1).
- Classify every view of a layered model with `@VDM.viewType` (CDS Rule 3.9); [02-CDS-Basics/VDM.md](../02-CDS-Basics/VDM.md) describes the layers.
- Set `@ObjectModel.usageType` in every view an application reads, with measured values (CDS Rule 11.3).
- Put `@UI` annotations into a metadata extension, not into the data definition (CDS Rule 3.6); the [activated example](Annotation-LocalEx.md#activated-example) shows both objects.

## Interview Notes

- **Q: What is the difference between `@AccessControl.authorizationCheck: #CHECK` and `#NOT_REQUIRED`?**
  A: Runtime behaviour is effectively the same — a DCL role defined for the entity is evaluated, and nothing is enforced if no role exists. The difference is design-time: `#CHECK` raises a syntax check warning when the role is missing, `#NOT_REQUIRED` does not.
- **Q: What does `@AbapCatalog.viewEnhancementCategory` control?**
  A: Which kind of `extend view` enhancement is allowed on this view (field list, union branch, or group-by change), or `#NONE` for none.
- **Q: What does `@Metadata.allowExtensions` allow?**
  A: Metadata extensions, which add annotations in a separate object. It is not needed for `extend view`.

## Related Chapters

- [Annotation-Local.md](Annotation-Local.md) — element-level annotations
- [Annotation-LocalEx.md](Annotation-LocalEx.md) — the activated example with entity, element and metadata extension annotations
- [03-Data-Modeling/Extend.md](../03-Data-Modeling/Extend.md) — view extensions and the enhancement category
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — DCL roles referenced by `@AccessControl.authorizationCheck`
- [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) — `@OData.publish` in context
