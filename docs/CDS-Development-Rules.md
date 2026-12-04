# CDS Development Rules

> 📝 **Status:** sections 0–2 adopted, sections 3–14 planned; 4 statements still to be verified, marked **[verify]**.

## 0 Purpose and Status

### 0.1 Treat this document as the team rule set for CDS sources

These rules cover what CDSGuide teaches: data definitions, access controls, metadata extensions and service definitions. They are numbered so that reviews can cite them instead of arguing from taste.

Facts about the language come from the [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_latest_index_htm/latest/en-US/index.htm). These are things like what a statement does, whether it is obsolete, and what a name may contain. When a rule and the documentation disagree on a fact, the documentation wins and the rule gets fixed. This is the same principle as [ABAPGuide Rule 0.1](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#01-treat-this-document-as-the-team-rule-set-for-abap-code).

A rule that rests on team practice rather than on the documentation says so: *This is a team rule.*

### 0.2 Apply ABAPGuide's rules to all ABAP code

ABAP code in this guide follows the [ABAP Development Rules](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md) of ABAPGuide. That applies to classes, AMDP methods, reports and the ABAP SQL that reads CDS entities. ABAPGuide Rule 0.2 names CDSGuide as in scope. This document does not repeat those rules. It cites them, as in "ABAPGuide Rule 8.3".

Clean ABAP covers ABAP, not CDS DDL. It enters this guide only through the ABAPGuide rules that build on it.

### 0.3 Cite rules by number

Rule numbers stay stable, as described in [ABAPGuide Rule 0.4](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#04-cite-rules-by-number). The same conventions hold here:

- Write `CDS Development Rules 1.2` or, inside CDSGuide, short `CDS Rule 1.2`.
- A changed rule keeps its number, and a new rule takes the next free number in its section.
- A withdrawn rule is marked *Withdrawn*, and its number is never reused.

### 0.4 Read rule examples as contextual snippets

Rule examples show the point and nothing more. Every example assumes that the tables, entities and declarations it refers to exist with suitable types, as in [ABAPGuide Rule 0.5](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#05-read-rule-examples-as-contextual-snippets). `zsm_t_` tables in examples are placeholders for your own tables.

---

## 1 Generation and Object Choice

> **Lifecycle:** `CURRENT / RECOMMENDED`. CDS has two generations of views: classic DDIC-based views and view entities. The boundary map is [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

### 1.1 Write new CDS views as view entities

The ABAP Keyword Documentation lists CDS DDIC-based views (`DEFINE VIEW`) as obsolete. It says they can still be created but are not recommended, and that SAP recommends CDS view entities (`DEFINE VIEW ENTITY`) instead. Sources: [DDIC-Based Views (Obsolete)](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v1_views.htm), [DDIC-based entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_ddic_entity.htm).

A view entity creates no SQL view in the ABAP Dictionary. The entity is the only name the reader and the database access use.

```abap
// ✅ view entity: one object, one name
define view entity ZSM_I_SalesOrder
  as select from zsm_t_sorder
{
  key order_id as SalesOrder,
      customer as Customer
}
```

> ⚠️ **VERSION-DEPENDENT: view entities.** They do not exist on older releases. Check the root README "Compatibility & Version Notes" table and the ABAP Keyword Documentation of your release.

### 1.2 Keep `DEFINE VIEW` only in existing views

A DDIC-based view stays a DDIC-based view until a planned migration changes it. Do not convert one just because you touch it. Its consumers, extensions and access controls depend on it, so a migration is a change of its own.

- A DDIC-based view must carry `@AbapCatalog.sqlViewName`, according to the ABAP Keyword Documentation ([view annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_anno_v1.htm)). The value names the generated SQL view and follows ABAPGuide Rule 2.6 (`ZSM_SQ_`, see 2.5).
- Read the CDS entity, never its generated SQL view. Details follow in section 8.
- Whether a DDIC-based view can be created in ABAP for Cloud Development is not stated on the pages checked **[verify]**. This guide verifies classic examples on-premise only.

This is a team rule, based on the obsolete status above.

### 1.3 Choose the CDS entity kind by where the data comes from

| Data comes from | Entity | Statement |
|---|---|---|
| Database tables or other CDS entities, expressible in CDS SQL | View entity | `DEFINE VIEW ENTITY` |
| Database logic that CDS SQL cannot express | Table function (1.4) | `DEFINE TABLE FUNCTION` |
| ABAP code at runtime, for example a remote call | Custom entity | `DEFINE CUSTOM ENTITY` |
| Nowhere: the entity only describes a type, for example action parameters | Abstract entity | `DEFINE ABSTRACT ENTITY` |

A custom entity defines only the interface in CDS, and an ABAP class implements the data retrieval. An abstract entity describes type properties only, and no database object is created for it. Sources: [custom entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_custom_entities.htm), [abstract entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_abstract_entities.htm). Their use inside RAP is out of scope for CDSGuide.

### 1.4 Use a table function only when a view entity cannot express the logic

A table function moves the logic into an AMDP method. The method is database-specific code outside CDS SQL, which the reader of the view cannot see. Prefer a view entity whenever CDS SQL is enough.

According to the [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_define_table_function.htm):

- `IMPLEMENTED BY METHOD` names an AMDP function method. The AMDP class declares that method `FOR TABLE FUNCTION`.
- A table function is client-dependent by default (`@ClientHandling.type: #CLIENT_DEPENDENT`). It then needs an explicit client field as its first element, and an input parameter with `@Environment.systemField: #CLIENT` ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_func_client_handling.htm)).
- It needs a database that supports AMDP.

Whether table functions are available in ABAP for Cloud Development is not stated on the pages checked **[verify]**. The AMDP class follows the ABAPGuide rules (0.2) and the class row of ABAPGuide Rule 2.6. The "only when" is a team rule.

### 1.5 Expose new services through a service definition and a binding

New OData services are built from a service definition (`DEFINE SERVICE`) and a service binding ([service definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_definitions.htm)). The classic `@OData.publish` annotation stays in the views that already use it and is not added to new ones. [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) compares both.

This is a team rule.

### 1.6 State the CDS generation where it changes what the reader sees

A reader must know whether an example is a DDIC-based view or a view entity before copying it. Chapters do this with the `CDS generation` note defined in CLAUDE.md. Generation-neutral chapters carry no such note.

This is a team rule, the CDS counterpart of ABAPGuide Rule 1.4.

---

## 2 Naming

### 2.1 Name CDS objects by ABAPGuide Rule 2.6

The object naming table of [ABAPGuide Rule 2.6](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#26-name-development-objects-by-the-object-naming-table) covers CDS objects too: view entities by view type (`ZSM_I_`, `ZSM_C_`, `ZSM_R_`, `ZSM_P_`), abstract entities (`ZSM_AE_`), view extensions (`ZSM_XV_`), table functions (`ZSM_TF_`), access controls and metadata extensions, service definitions and bindings. This section adds only what is specific to CDS.

According to the ABAP Keyword Documentation ([general syntax rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_general_syntax_rules.htm), [DEFINE VIEW ENTITY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_define_view_entity.htm)):

- A name has 2 to 30 characters: letters, digits, underscores and slashes. It starts with a letter, a slash or an underscore.
- Names are not case-sensitive.
- A view entity name is in the namespace of all global types, and the DDL source must have the same name as the entity.

### 2.2 Write element aliases in CamelCase

Give every element taken from a table an alias in CamelCase that names its meaning, such as `matnr as Material`. Consumers see the alias, not the column name.

```abap
// ✅ the consumer reads Material and MaterialType
key matnr as Material,
    mtart as MaterialType

// ❌ the column names leak into every consumer
key matnr,
    mtart
```

The ABAP Keyword Documentation does not prescribe a case style, and names are not case-sensitive, so the CamelCase is for the reader. It matches the element names of SAP's virtual data model **[verify]**. This is a team rule.

### 2.3 Start association names with an underscore

The ABAP Keyword Documentation recommends an underscore as the first character of an association name ([associations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm), [general syntax rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_general_syntax_rules.htm)). After the underscore comes the target's meaning in CamelCase, such as `_Customer` or `_Item`. Without `AS`, the association takes the name of its target, so always name it.

```abap
// ✅ named, with a leading underscore
association [0..1] to ZSM_I_Customer as _Customer
  on $projection.Customer = _Customer.Customer
```

### 2.4 Prefix parameter names with `P_`

Write input parameters as `P_` followed by CamelCase, such as `P_KeyDate`. The prefix keeps parameters apart from elements wherever both appear, for example in `$parameters.P_KeyDate` next to `KeyDate`.

The ABAP Keyword Documentation sets no naming rule for parameters ([parameter list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_parameter_list_v2.htm)). The `P_` prefix follows the parameter names of SAP's virtual data model **[verify]**. This is a team rule.

### 2.5 Keep the SQL view name of a DDIC-based view within 16 characters

`@AbapCatalog.sqlViewName` takes at most 16 characters: letters, digits and underscores, starting with a namespace prefix ([view annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_anno_v1.htm)). With the `ZSM_SQ_` prefix of ABAPGuide Rule 2.6, nine characters remain. View entities have no SQL view name (1.1).

---

## 3 Annotations

*Planned.*

## 4 Data Modelling: Associations, Joins and Path Expressions

*Planned.*

## 5 Expressions and Built-In Functions

*Planned.*

## 6 Parameters and Session Variables

*Planned.*

## 7 Aggregation and Set Operations

*Planned.*

## 8 Access Control

*Planned.*

## 9 Extensions and Metadata Extensions

*Planned.*

## 10 Service Exposure

*Planned.*

## 11 Performance

*Planned.*

## 12 Testing

*Planned.*

## 13 Comments and Formatting

*Planned.*

## 14 Quality Gates and AI Assistance

*Planned.*
