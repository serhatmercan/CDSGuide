# Classic CDS vs Modern CDS

## Why Both Appear in This Guide

A real SAP landscape is rarely one generation of technology. A single customer may run an S/4HANA system whose oldest custom CDS views predate view entities entirely, a newer stack where view entities are the default, and a BTP ABAP environment where only released APIs may be used at all — sometimes all three at once, connected to each other.

The people who work in those landscapes spend most of their time somewhere in between. A technical lead is typically maintaining classic CDS artifacts that carry real business logic *while* designing new development against the modern model, and deciding which of the two a given piece of work belongs to. That decision is the skill. Knowing where the boundary runs — what can be left alone, what should be built the new way, what genuinely has to be migrated — is worth considerably more than the ability to rewrite every artifact into the newest syntax.

This guide therefore keeps both generations, side by side and clearly labelled. Classic examples are not here because they were never updated; they are here because they are still what you will open in a productive system, and because understanding them is a prerequisite for judging whether they need to change.

The rule this guide follows:

> Classic CDS is **reference knowledge**. Modern CDS is the **recommended approach for new development**. Neither statement makes the other wrong.

---

## 1. CDS DDIC-Based Views

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. The ABAP Keyword Documentation lists DDIC-based views as obsolete: they can still be created, but SAP recommends view entities instead (CDS Rule 1.1).

The original form of an ABAP CDS view, defined with `define view`. The release that introduced it is in the root README table ([README.md](../README.md#compatibility--version-notes)).

```abap
@AbapCatalog.sqlViewName: 'ZSM_SQ_MATLEGACY'
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material (DDIC-based view)'

define view ZSM_I_MaterialLegacy
  as select from zsm_t_material
{
  key material      as Material,
      material_type as MaterialType,
      base_unit     as BaseUnit
}
```

> 📝 **Activation record.** This view was activated in Standard ABAP, on the test table `zsm_t_material`. The active source was read back and matched, and the generated DDIC view `ZSM_SQ_MATLEGACY` exists. DDIC-based views are verified on-premise only (CDS Rule 14.2).

Defining characteristics:

| Aspect | Behaviour |
|---|---|
| Statement | `define view` |
| `@AbapCatalog.sqlViewName` | **Mandatory.** Names the generated artifact |
| Generated artifact | A DDIC/database view is generated *alongside* the CDS entity — two objects, two names |
| Client handling | Explicit, via `@ClientHandling.type` (default `#INHERITED`) and `@ClientHandling.algorithm` (default `#AUTOMATED`) ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_client_handling_v1.htm)) |
| Extension model | `extend view`, as far as `@AbapCatalog.viewEnhancementCategory` of the view allows ([view annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_anno_v1.htm)). `@Metadata.allowExtensions` governs metadata extensions, not view extensions |
| Buffering | Classic table buffering on the generated view, via `@AbapCatalog.buffering` |

**Where it still matters.** Enormous amounts of productive custom and SAP-standard code are built on DDIC-based views. They are not broken, and there is no general obligation to rewrite them. For exactly that reason, the original examples in [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) and [03-Data-Modeling/Association.md](../03-Data-Modeling/Association.md) use this syntax, and Union.md, Extend.md and [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) keep a few DDIC-based original examples next to their view entities; [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md) uses view entities only. [05-Filtering-and-Parameters](../05-Filtering-and-Parameters/Parameters.md) keeps one DDIC-based original example each in Parameters.md and Session.md and shows everything else as view entities.

**One thing to get right.** The generated database view is an implementation artifact, not a second way to read the data. Reading it instead of the CDS entity skips the entity's semantics *and* its access control. See [Program.md](Program.md).

> 📝 SAP recommends CDS view entities over CDS DDIC-based views for new development on releases where view entities are available ([DDIC-based views (obsolete)](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v1_views.htm)).

---

## 2. CDS View Entities

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

Defined with `define view entity`. The release from which it is available is in the root README table ([README.md](../README.md#compatibility--version-notes)).

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material'

define view entity ZSM_I_Material
  as select from zsm_t_material
{
  key material      as Material,
      material_type as MaterialType,
      base_unit     as BaseUnit
}
```

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_material`. The active source was read back and matched on both systems. It is the same source as the view entity in [Main.md](Main.md).

What changes, and why it is simpler:

| Aspect | Behaviour |
|---|---|
| Statement | `define view entity` |
| `@AbapCatalog.sqlViewName` | **Not available** — it is not among the view entity annotations ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm), CDS Rule 3.3) |
| Generated artifact | **None.** The entity is the only object, with one name |
| Client handling | **Implicit and automatic** — client handling annotations are not required and not allowed, so `@ClientHandling` is not carried over (CDS Rule 3.3) |
| Extension model | `extend view entity` (CDS Rule 9.2) |
| Buffering | A separate mechanism (CDS entity buffer), not the classic `@AbapCatalog.buffering` annotation (CDS Rule 3.4) |

The practical effect of removing the generated view is larger than it first appears: there is no second name to keep in sync, no 16-character limit to work around, no ambiguity about which object a consumer should read, and no path by which someone can accidentally bypass the model. Several of the classic-CDS pitfalls documented elsewhere in this guide simply cannot occur in a view entity.

For the detailed side-by-side, see [Main.md](Main.md).

---

## 3. CDS Projection Views and RAP Context

> **Lifecycle:** `ABAP CLOUD / MODERN CONTEXT`. Projection views are the service-specific layer of RAP and of ABAP Cloud development.

A **CDS projection view** is defined with `define view entity as projection on <entity>`. The projected entity is usually a CDS view entity; the documentation also allows a CDS transactional interface or a DDIC-based view (obsolete) ([projection views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_define_view_as_projection.htm)). Rather than modelling data from scratch, it *adapts an existing model for a specific use case* — narrowing the field list, renaming elements for a service-facing contract, and adding the UI or service annotations that belong to that consumer rather than to the underlying model.

That separation is the point. The interface layer stays reusable and consumer-agnostic; each service gets its own projection with its own annotations, and two services can project the same model differently without fighting over it.

**On `define root view entity`.** This guide uses `root` in several examples, and it is worth being precise about what it means. "Root" is not a synonym for "main view" or "the important one" — it designates the **root entity of a RAP business object's composition tree**, the entity that owns the transactional boundary and beneath which child entities are composed. Marking a view `root` when it is not the root of a business object is misleading to the next reader, even where it activates without complaint.

RAP itself — behavior definitions, behavior implementations, draft handling, managed versus unmanaged scenarios — is beyond this guide's scope. What matters here is where CDS sits in it: RAP is built **on** CDS, and every RAP business object starts as a CDS data model.

---

## 4. Service Exposure

Both generations can turn a CDS model into an OData service, by quite different routes.

**Classic — CDS OData auto-exposure:**

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. `@OData.publish` stays in the views that already use it and is not added to new ones (CDS Rule 1.5).

> 📌 **PARTIAL SNIPPET** — one annotation in the header of a DDIC-based view; the view itself is not shown.

```abap
@OData.publish: true
```

Set on the view, this is the classic CDS OData auto-exposure mechanism: activation generates a service that is then registered and activated on the Gateway side. It is a one-annotation path, oriented toward read scenarios, and you will still encounter it across existing landscapes.

**Modern — service definition and service binding:**

> **Lifecycle:** `CURRENT / RECOMMENDED`. New services are built from a service definition and a service binding (CDS Rule 1.5).

```abap
@EndUserText.label: 'Material UI service'
define service ZSM_UI_Material {
  expose ZSM_C_Material as Material;
}
```

> 📝 **Activation record.** This service definition was activated in Standard ABAP and in ABAP for Cloud Development. For the test, `ZSM_C_Material` was a view entity that selects the three elements of `ZSM_I_Material` (section 2). The active source was read back and matched on both systems. No service binding was created.

A **service definition** selects which CDS entities form a business service ([service definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_definitions.htm)). It says *what* is exposed, not *how*: the protocol comes from the binding. A **service binding** ([service binding](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenservice_binding_glosry.htm)) then links that definition to a protocol: OData V2 or V4, each for a UI or a Web API, InA for analytical queries, or ABAP SQL services ([service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)). Which types are offered depends on the release and the system; the binding is created and configured in ADT rather than written as CDS source.

For current RAP and service-oriented development, SAP's service model uses service definitions and service bindings. Chapter [08-OData-and-Consumption](../08-OData-and-Consumption/OData.md) covers both routes in full, with the classic content preserved as reference.

---

## 5. The ABAP Cloud Perspective

ABAP Cloud development is governed by a different rule than on-premise custom development: code may only use **released** APIs and artifacts. Whether something is technically possible matters less than whether it has been released for cloud development.

This reframes the classic/modern question. The distinction stops being "old versus new style" and becomes a question about which development model you are working in:

- **On-premise maintenance of existing applications** — classic constructs remain relevant and are frequently the correct thing to keep using. Direct access to underlying tables, classic reporting and Gateway-oriented exposure all still have their place here.
- **Cloud-ready / ABAP Cloud development** — the released-API rule applies, and several classic constructs used in this guide are not the right starting point, even where a similar concept exists.

This guide does not attempt an "available in ABAP Cloud / not available" matrix. Such a table would need every row individually verified against current SAP documentation for a specific release, and a stale or half-verified matrix is worse than none — it invites exactly the confident wrong decision it was meant to prevent. Where a chapter uses something with a cloud-relevant restriction, the chapter says so locally.

What this guide *does* commit to is the distinction itself: reference knowledge is labelled as reference knowledge, and the recommended approach for new cloud-ready development is labelled as such.

---

## 6. Quick Decision Table

| Scenario | Preferred CDS approach | Service exposure | Notes |
|---|---|---|---|
| **New development**, release supports view entities | `define view entity` | Service definition + service binding | SAP's recommendation for new development (CDS Rule 1.1) |
| **New development**, older release without view entities | `define view` (DDIC-based) | Whatever the release supports | Not a compromise — the modern syntax does not exist on these releases (root README table) |
| **Existing classic productive application** | Keep `define view` | Keep the existing exposure | Do not migrate for style. Migrate when there is a concrete reason: a required feature, a cloud-readiness goal, or work that rewrites the artifact anyway |
| **RAP service** | View entity → projection view; `root` only for the actual composition root | Service definition + service binding | Behavior definition where transactional behaviour is required |
| **Classic OData maintenance** | Leave the model as it is | Existing `@OData.publish` / Gateway registration | Understand it before changing it; enforce access control on anything externally reachable |
| **ABAP Cloud development** | View entity → projection view | Service definition + service binding | Released APIs only — verify each artifact against current SAP documentation |

**Migration is a decision, not a default.** A working DDIC-based view that no one is touching is not technical debt merely for being classic. The trigger for migration should be a real requirement, not the age of the syntax.

---

## Related Chapters

- [Main.md](Main.md) — `define view` and `define view entity` side by side
- [Program.md](Program.md) — CDS entity vs. generated database view, and why the difference is a security question
- [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) — classic auto-exposure and the service definition/binding model
- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — annotations whose meaning depends on the generation (client handling, buffering, `@ObjectModel` transactional flags)
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — DCL, which applies across both generations
