# OData & Service Consumption

> **CDS generation:** This chapter covers **both** service-exposure generations — the classic CDS OData auto-exposure annotation, and the current service definition / service binding model. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md) for the wider picture.

## What is it?

A CDS view models data; it does not, by itself, make that data reachable over HTTP. Turning a model into a consumable **business service** is a separate step, and SAP has two distinct mechanisms for it:

1. **Classic CDS auto-exposure** — a single annotation, `@OData.publish: true`, on the view itself.
2. **Service definition + service binding** — two separate artifacts that together decide *what* is exposed and *over which protocol*.

Both are covered below. The classic mechanism is retained in full because it remains widespread in existing landscapes and you will need to read it long before you need to write it.

## Why is it used?

A UI or another program reads CDS data over HTTP, not through ABAP SQL. The service decides which entities it can reach, under which names and over which protocol, while the CDS views stay the model behind it.

## When should it be used?

Build a service definition and a binding whenever a CDS model must reach a Fiori UI, an analytical client or another system. Read `@OData.publish` when you maintain a view that already uses it; do not add it to new views (CDS Rule 1.5).

---

## 1. Classic CDS Auto-Exposure

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. `@OData.publish` stays in the views that already use it and is not added to new ones (CDS Rule 1.5).

`@OData.publish: true` is the classic CDS OData auto-exposure mechanism: annotate the view, activate it, and a Gateway-registered OData service is generated from the view's structure — no separate Gateway project in `SEGW`, no redefinition of the data model.

### Example (original note)

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATODATA'
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'DDL View For OData Service'

@OData.publish: true

define view ZSM_I_MaterialOData
  as select from mara

{
  key matnr,

      mtart
}

// GW Client
// Service Name: ZSM_I_MATERIALODATA_CDS
// URI: /sap/opu/odata/sap/ZSM_I_MATERIALODATA_CDS/ZSM_I_MaterialOData
```

> ⚠️ **Corrected from the original note.** The original named the SQL view `ZSM_CDS_001` and the view `ZSM_I_001`. They are now `ZSM_SQ_MATODATA` and `ZSM_I_MaterialOData` (CDS Rules 2.1 and 2.5), and the service name and URI in the comments follow. The original had no `@AccessControl.authorizationCheck`; a view that is exposed over OData now states `#CHECK` (CDS Rule 3.1), and it needs a role (see [Security](#security)).

> 📝 **Not activated.** Activating a view with `@OData.publish: true` generates and registers Gateway service artifacts in the system. That goes beyond the local test objects this guide creates, so this example was not activated, and the steps below were not reproduced.

### What happens when you activate this

1. Activating the view with `@OData.publish: true` **generates** an OData service based on the view's structure (visible in `/IWFND/MAINT_SERVICE` and `/IWBEP/REG_SERVICE`).
2. The generated service name follows the pattern `<ViewName>_CDS` (here `ZSM_I_MATERIALODATA_CDS`).
3. The service must still be **activated** in `/IWFND/MAINT_SERVICE` (Add Service) before it is callable — annotation-driven generation does not automatically activate it in the Gateway hub.
4. Once active, the entity set is reachable at a URI like:
   `/sap/opu/odata/sap/ZSM_I_MATERIALODATA_CDS/ZSM_I_MaterialOData`

> 📝 These steps come from the original note. The ABAP Keyword Documentation lists `OData.publish` only in its table of framework-specific annotations ([framework-specific annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_frmwrk_tables.htm)); the service name pattern and the registration in `/IWFND/MAINT_SERVICE` are described in the SAP Gateway documentation, which was not checked for this guide. Verify them in your system. Whether a view entity accepts `@OData.publish` is not stated on the pages checked; CDS Rule 1.5 keeps it out of new views anyway.

### Where you will still meet it

Across existing on-premise landscapes, on views written before the service model became the standard route, and in quick read-oriented exposures that were never reworked. Encountering it is not in itself a defect to fix — but see the security note below, and treat any externally reachable service as something to check rather than assume.

### Security

Anything exposed over OData is reachable by consumers that never pass through ABAP authority-check code, so the CDS model itself has to carry the restriction. Two points, both covered in [09-Security/AccessControl.md](../09-Security/AccessControl.md):

- Set `@AccessControl.authorizationCheck: #CHECK` **and create the DCL role**. The annotation alone enforces nothing — a view annotated `#CHECK` with no role returns everything; the syntax check only warns ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)).
- Never publish a view annotated `#NOT_ALLOWED`, which switches access control off entirely: an existing role is ignored at runtime.

---

## 2. Service Definition

> **Lifecycle:** `CURRENT / RECOMMENDED`. New services are built from a service definition and a service binding (CDS Rule 1.5).

A **service definition** is a CDS artifact that selects which CDS entities become part of a business service. It is written in CDS SDL (Service Definition Language):

```abap
@EndUserText.label: 'Example CDS Service'
define service ZSM_UI_Example {
  expose ZSM_C_Example as Example;
}
```

Rules worth knowing:

| Rule | Detail |
|---|---|
| Statement | `define service <name> { ... }` (the `define` keyword is optional); an optional `provider contracts` addition follows the name (CDS Rule 10.4) |
| Exposing entities | Each entity is exposed with its own `expose` statement; CDS views, abstract entities and custom entities can be exposed |
| Statement termination | Each `expose` statement **must** be closed with a semicolon |
| Minimum content | At least one CDS entity must be exposed |
| Aliases | `expose <entity> as <alias>` is optional; when given, the **alias** is the name consumers use to access the entity |

The table follows the ABAP Keyword Documentation ([DEFINE SERVICE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_define_service.htm)).

The essential property is that a service definition is **protocol-independent**. It states *what* is exposed and nothing about *how*. It contains no mention of OData, no version, no URL. That independence is what allows the same service definition to be bound to more than one protocol through multiple service bindings.

Multiple entities, with aliases:

```abap
@EndUserText.label: 'Example Sales Service'
define service ZSM_UI_SalesOrder {
  expose ZSM_C_SalesOrder     as SalesOrder;
  expose ZSM_C_SalesOrderItem as SalesOrderItem;
}
```

> ⚠️ **Corrected from the original note.** The service definitions were called `ZUI_EXAMPLE` and `ZUI_EXAMPLE_SALES`, and the exposed view `ZSM_C_EXAMPLE`. They are now `ZSM_UI_Example`, `ZSM_UI_SalesOrder` and `ZSM_C_Example` (ABAPGuide Rule 2.6).

### Activated Example

Two consumption views on the view entities of [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md), and a UI service that exposes both under aliases (CDS Rules 10.1 and 10.2). Rule 10.1 allows consumption views or projection views for the service; this read-only service uses consumption views written `as select from`. `ZSM_C_SalesDocTotals` keeps both key elements of the view below it, document and currency:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; a service on real data needs #CHECK and a role
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document totals for a UI service'

define view entity ZSM_C_SalesDocTotals
  as select from ZSM_I_SalesDocTotals
{
  key SalesDocument,
  key Currency,
      @Semantics.amount.currencyCode: 'Currency'
      TotalAmount,
      ItemCount
}
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; a service on real data needs #CHECK and a role
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document units for a UI service'

define view entity ZSM_C_SalesDocUnit
  as select from ZSM_I_SalesDocUnit
{
  key SalesDocument,
  key BaseUnit
}
```

```abap
@EndUserText.label: 'Sales document UI service'
define service ZSM_UI_SalesDocument {
  expose ZSM_C_SalesDocTotals as SalesDocumentTotal;
  expose ZSM_C_SalesDocUnit   as SalesDocumentUnit;
}
```

> 🔐 The views read test data only, so `#NOT_REQUIRED` is stated with a reason (CDS Rule 3.1). A service on real data needs `#CHECK` and a role on every exposed view ([09-Security/AccessControl.md](../09-Security/AccessControl.md)).

> 📝 **Activation record.** The two views and the service definition were activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`. The service binding `ZSM_UI_SalesDocument_O4` (type OData V4 - UI) was created and activated on both systems. The active sources were read back and matched. The binding was **not published**, no service was called, and no preview was opened.

---

## 3. Service Binding

A **service binding** links a service definition to a concrete protocol, and it is where the abstract "what" becomes a callable endpoint.

- A service definition that is used in a business service **must** be linked to a RESTful protocol by a service binding.
- The binding determines the **protocol and version**. The ABAP Keyword Documentation lists OData V2 and V4, each for a UI or a Web API, InA for analytical queries, and ABAP SQL services ([service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)); CDS Rule 10.3 says which to choose.
- The same service definition can be used by **several** bindings, so one exposed model can be offered over more than one protocol without duplicating the definition.
- The binding object is **created and configured in ADT**. It is not written as CDS source, and there is no DDL syntax for it — which is why no code sample is shown here. In the ABAP file format it is a JSON file that records the binding type and the service definition: metadata that ADT writes, not source that you write.
- Local publishing and the service preview belong to the service binding workflow, not to the CDS view or the service definition.

> ⚠️ **Corrected from the original note.** The note said the binding offers OData V2 or V4 only. The documentation also lists InA and ABAP SQL services. When the test bindings for this guide were created, ADT offered INA - UI, OData V2 - UI, OData V2 - Web API, OData V4 - UI and OData V4 - Web API on both systems.

> ⚠️ **VERSION-DEPENDENT: binding types.** The types that ADT offers depend on the release and the system. Check the [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_latest_index_htm/latest/en-US/index.htm) for your release.

> 📝 If you are looking for "the code for a service binding", there isn't any. Trying to write one in DDL is a common early misunderstanding; the binding is an ADT artifact with a UI, and its important properties (binding type, protocol version, published state) are set there.

---

## 4. How It Fits Together with RAP

The full modern chain, from stored data to consumer:

```
CDS data model (view entity)
  └─> CDS projection view              adapts the model for one specific service
        └─> behavior definition        only where transactional behaviour is required
              └─> service definition   what is exposed
                    └─> service binding  over which protocol (OData V2 / V4)
                          └─> consumer   Fiori Elements, custom UI, API client
```

Read-only analytical or API scenarios simply omit the behavior definition — the rest of the chain is unchanged. RAP itself (managed vs. unmanaged, draft handling, behavior implementation) is beyond this chapter; the point here is only where service exposure sits in the sequence, and that CDS is the foundation of all of it.

---

## 5. Classic vs Modern Summary

| | Classic auto-exposure | Service definition + binding |
|---|---|---|
| Declared in | An annotation on the view: `@OData.publish: true` | Two separate artifacts: a CDS service definition, plus a service binding created in ADT |
| Granularity | One view, one service | Several entities selected into one service |
| Protocol choice | Fixed by the mechanism | Chosen in the binding type (OData V2 or V4, InA, ABAP SQL services, per scenario/platform) |
| Protocol independence | No | Yes — the definition names no protocol |
| Reuse | One service per published view | One definition, multiple bindings |
| Transactional behaviour | Not the mechanism for it | Behavior definition, where required |
| Typical context | Existing on-premise landscapes, read-oriented exposure | Current RAP / service-oriented and cloud-ready development |

For current RAP and service-oriented development, SAP's service model uses service definitions and service bindings.

---

## Common Mistakes

- ❌ Expecting a `@OData.publish` service to be immediately callable right after activating the CDS view — it still needs to be added/activated via `/IWFND/MAINT_SERVICE` (or the equivalent automated transport step in a CI/CD pipeline).
- ❌ Publishing every interface-level view directly — this couples low-level building-block views to external consumers. Prefer exposing a dedicated **consumption view** (`@VDM.viewType: #CONSUMPTION`, see [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md)) layered on top of interface views. This applies to both mechanisms.
- ❌ Exposing a view without access control, or with `@AccessControl.authorizationCheck: #CHECK` but no DCL role — see [09-Security/AccessControl.md](../09-Security/AccessControl.md).
- ❌ Looking for service-binding *syntax* — the binding is an ADT artifact, not CDS source.
- ❌ Treating a service definition as OData-specific — it is protocol-independent by design.

## Performance Considerations

- OData requests translate into filtered/paged `SELECT`s against the underlying CDS entity — the same performance principles apply (push filtering down, avoid `SELECT *`, use associations for optional expansions).
- `$expand` reaches only association targets that the service exposes (CDS Rule 10.2). On OData navigation properties it triggers the corresponding CDS associations — deep `$expand` chains can produce expensive multi-way joins; be deliberate about which associations are exposed for navigation.

## SAP Best Practices

- Expose only **consumption/projection views**, never raw interface views.
- Pair any exposed view with `@AccessControl.authorizationCheck: #CHECK` **and** an actual DCL role.
- For new service-oriented development, model the service with a **service definition and service binding** rather than view-level auto-exposure.
- Keep the service definition free of protocol assumptions — that is the binding's job.

## Interview Notes

- **Q: What does `@OData.publish: true` do?**
  A: It is the classic CDS OData auto-exposure mechanism — activating the annotated view generates a Gateway OData service from the view's structure, which must then be activated in `/IWFND/MAINT_SERVICE` before it is callable.
- **Q: What is the difference between a service definition and a service binding?**
  A: The service definition selects *which* CDS entities are exposed and is protocol-independent; the service binding links that definition to a concrete protocol and version (for example OData V2 or V4) and is created in ADT. One definition can serve multiple bindings.
- **Q: Where does a projection view fit in?**
  A: Between the data model and the service — it adapts a CDS view entity for one specific service, carrying the consumer-facing annotations so the underlying interface model stays reusable.

## Related Chapters

- [02-CDS-Basics/Classic-vs-Modern.md](../02-CDS-Basics/Classic-vs-Modern.md) — why both exposure generations appear in this guide
- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — `@VDM.viewType` and other view-level annotations relevant to consumption views
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — securing anything that is exposed
- [04-CDS-Annotations/Annotation-LocalEx.md](../04-CDS-Annotations/Annotation-LocalEx.md) — UI annotations that shape how exposed data renders in Fiori Elements
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#10-service-exposure) — the rules for service definitions and bindings
