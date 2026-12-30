# CDS Development Rules

> 📝 **Status:** all sections adopted; 7 statements still to be verified, marked **[verify]**.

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

Examples also leave out the header annotations that 3.1 and 3.2 require on every entity, `@AccessControl.authorizationCheck` and `@EndUserText.label`, unless the rule is about them. A complete source carries both.

---

## 1 Generation and Object Choice

CDS has two generations of views: classic DDIC-based views and view entities. The boundary map is [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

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
- In a test, a DDIC-based view activated both in Standard ABAP and in ABAP for Cloud Development, without an error. The tool used does not show warnings. Activation does not make it a recommended choice: the construct remains obsolete, so this guide still creates no new one. This guide verifies classic examples on-premise only.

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
- A table function is client-dependent by default (`@ClientHandling.type: #CLIENT_DEPENDENT`). Its element list must then start with an explicit client field of type `CLNT`. In Standard ABAP, the documentation advises an input parameter of type `CLNT` annotated with `@Environment.systemField: #CLIENT` for the client value ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_func_client_handling.htm)).
- It can only be used in a database system that supports AMDP ([table functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_table_functions.htm)).

Table functions are also available in ABAP for Cloud Development, with different client handling. There, a client-dependent table function:

- must set `@ClientHandling.algorithm: #SESSION_VARIABLE`;
- must not have a parameter of type `CLNT`;
- reads the session's client in its AMDP method, as the test did with `WHERE client = SESSION_CONTEXT( 'CDS_CLIENT' )`. Whether the filter is needed or applied automatically in ABAP for Cloud Development was not tested **[verify]**.

For Standard ABAP the documentation settles it: when ABAP SQL reads a client-dependent table function without the obsolete `CLIENT SPECIFIED`, only the rows of the current client (or of the client named in `USING CLIENT`) are selected implicitly from the function's result ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_func_client_handling.htm)). The same page recommends restricting the function's result to the required client for performance reasons. Joins inside the function must still compare the client columns in their ON conditions; otherwise rows of different clients are combined.

The [annotation definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_abap_ddla.htm) list `@ClientHandling.algorithm` with the values `#NONE`, `#AUTOMATED` and `#SESSION_VARIABLE`, without explaining them. On a table function, the syntax check permits only `#SESSION_VARIABLE` and `#NONE` (`Permitted values for @ClientHandling.algorithm are #SESSION_VARIABLE and #NONE`, activation test in Standard ABAP). The [client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_func_client_handling.htm) page reads `session_context('CDS_CLIENT')` in its AMDP example. The first two requirements are the syntax check messages of an activation test in ABAP for Cloud Development; a table function written this way activated there.

Standard ABAP requires the opposite. In an activation test there, a client-dependent table function with `@ClientHandling.algorithm: #SESSION_VARIABLE` and no CLNT parameter failed with `No annotation "@Environment.systemField: #CLIENT" for client parameter`. With an input parameter of type CLNT annotated `@Environment.systemField: #CLIENT` it activated, and its AMDP method read the client from that parameter. A consumer view passes the client explicitly, because the annotation is ignored between CDS entities (6.3).

> ⚠️ **VERSION-DEPENDENT: client handling of table functions.** The requirements differ between Standard ABAP and ABAP for Cloud Development. Check the ABAP Keyword Documentation of your release.

The AMDP class follows the ABAPGuide rules (0.2) and the class row of ABAPGuide Rule 2.6. The "only when" is a team rule.

### 1.5 Expose new services through a service definition and a binding

New OData services are built from a service definition (`DEFINE SERVICE`) and a service binding ([service definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_definitions.htm)). The classic `@OData.publish` annotation stays in the views that already use it and is not added to new ones. [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) compares both.

This is a team rule.

### 1.6 State the CDS generation where it changes what the reader sees

A reader must know whether an example is a DDIC-based view or a view entity before copying it. Chapters do this with the `CDS generation` note defined in CLAUDE.md. Generation-neutral chapters carry no such note.

This is a team rule, the CDS counterpart of ABAPGuide Rule 1.4.

### 1.7 Build on released SAP views, not on SAP tables

A released API is a repository object, or part of one, that SAP releases for access in ABAP Cloud. The release combines a release contract with the visibility for a restricted ABAP language version ([released API](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenreleased_api_glosry.htm)). The C1 contract ensures a stable public interface of released APIs for system-internal use ([C1 contract](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenc1_contract_glosry.htm), [release contracts](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenrelease_contract_glosry.htm)).

Read SAP data in your own views through the released `I_` views where they exist, not through SAP's tables. A released view keeps its interface stable, while a table layout can change. [ABAPGuide Rule 7.2](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#72-read-through-released-cds-views-where-they-exist) sets the same rule for ABAP SQL. Check the release state of a view in your system before you build on it, and never assume that a view is released because its name starts with `I_`. In Standard ABAP, this is a team rule.

> 💡 A view built on a released view can reuse the released view's access control through inheritance (8.5).

---

## 2 Naming

### 2.1 Name CDS objects by ABAPGuide Rule 2.6

The object naming table of [ABAPGuide Rule 2.6](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#26-name-development-objects-by-the-object-naming-table) covers CDS objects too: view entities by view type (`ZSM_I_`, `ZSM_C_`, `ZSM_R_`, `ZSM_P_`), abstract entities (`ZSM_AE_`), custom entities (`ZSM_CE_`, for example `ZSM_CE_PurchaseOrder`), view extensions (`ZSM_XV_`), table functions (`ZSM_TF_`), access controls and metadata extensions, service definitions and bindings. This section adds only what is specific to CDS.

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
association of many to one ZSM_I_Customer as _Customer
  on $projection.Customer = _Customer.Customer
```

### 2.4 Prefix parameter names with `P_`

Write input parameters as `P_` followed by CamelCase, such as `P_KeyDate`. The prefix keeps parameters apart from elements wherever both appear, for example in `$parameters.P_KeyDate` next to `KeyDate`.

The ABAP Keyword Documentation sets no naming rule for parameters ([parameter list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_parameter_list_v2.htm)). The `P_` prefix follows the parameter names of SAP's virtual data model **[verify]**. This is a team rule.

### 2.5 Keep the SQL view name of a DDIC-based view within 16 characters

`@AbapCatalog.sqlViewName` takes at most 16 characters: letters, digits and underscores, starting with a namespace prefix ([view annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_anno_v1.htm)). With the `ZSM_SQ_` prefix of ABAPGuide Rule 2.6, nine characters remain. View entities have no SQL view name (1.1).

The same applies to `@AbapCatalog.sqlViewAppendName`, the name of the DDIC append view that an `EXTEND VIEW` generates: at most 16 characters with the same character rules, and it is mandatory in every such extension ([extension annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_extend_view_annotations.htm)). Give it the `ZSM_SQ_` prefix as well, for example `ZSM_SQ_ITEMEXT` for the extension `ZSM_XV_ItemExt` (9.2). A view entity extension generates no append view and has no such name.

---

## 3 Annotations

The ABAP Keyword Documentation separates two kinds of SAP annotation ([SAP annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_sap.htm)):

- **ABAP annotations** are evaluated by the ABAP runtime framework, for example `@AbapCatalog`, `@AccessControl`, `@EndUserText` and `@ObjectModel.usageType`.
- **Framework-specific annotations** are evaluated by other SAP frameworks, for example `@UI`, `@OData` and `@Analytics`.

`@ObjectModel` belongs to both: the [view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm) list it among the ABAP annotations and add that it has further framework-specific subannotations.

### 3.1 Set `@AccessControl.authorizationCheck` explicitly on every entity

Without the annotation, a view entity behaves as if `#NOT_REQUIRED` were set ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm)). Writing the value down shows that someone decided. The values, according to the documentation:

| Value | Effect |
|---|---|
| `#CHECK` | Implicit access control applies when a CDS role exists; without a role, the syntax check warns |
| `#NOT_REQUIRED` | Like `#CHECK`, but without the warning |
| `#MANDATORY` | A role must exist; without one, ABAP SQL access ends in a runtime error |
| `#NOT_ALLOWED` | No access control; a role defined for the entity gives a syntax warning |
| `#PRIVILEGED_ONLY` | Evaluated only by dedicated frameworks such as SADL; for ABAP SQL the same as `#CHECK`. Customers should not use it unless the documentation asks for it ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)) |

Use `#CHECK` for every entity that returns data a user may not be allowed to see, and write its role. Use `#NOT_REQUIRED` only with a comment that says why no restriction is needed. Section 8 covers the roles, and [ABAPGuide Rule 8.3](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#83-use-with-privileged-access-only-with-a-written-justification) covers bypassing them.

```abap
// ✅ the decision is visible, and a role exists for the entity
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Sales Order'
define view entity ZSM_I_SalesOrder
```

"Explicitly on every entity" is a team rule.

### 3.2 Give every entity an `@EndUserText.label`

`@EndUserText.label` holds a translatable short text of up to 60 characters, and its translation is limited to 40 characters (`@LanguageDependency.maxLength: 40`) ([ABAP annotation definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_abap_ddla.htm)). Tools and consumers show it where a reader looks for the entity's meaning. Keep labels within 40 characters, so that a translation can say as much as the original. On elements, set it only where the label of the data element does not fit. These are team rules.

### 3.3 Leave the DDIC-view annotations out of view entities

According to the ABAP Keyword Documentation, several annotations of DDIC-based views have no place in a view entity:

- `@AbapCatalog.compiler.compareFilter` and `@AbapCatalog.preserveKey` are not required and not allowed ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm)).
- `@AbapCatalog.dbHints` is not supported; `@Consumption.dbHints` takes its place.
- `@ClientHandling.type` and `@ClientHandling.algorithm` are not allowed. Client handling in a view entity is implicit ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v2_view_client_handling.htm)).
- `@AbapCatalog.buffering` is not supported (3.4).
- `@AbapCatalog.sqlViewName` belongs to DDIC-based views only (2.5).

When you migrate a DDIC-based view, remove them instead of carrying them over.

### 3.4 Buffer a view entity through an entity buffer

A view entity is not buffered through `@AbapCatalog.buffering`. Instead, `@AbapCatalog.entityBuffer.definitionAllowed: true` in the view allows a separate `DEFINE VIEW ENTITY BUFFER` statement. That statement sets the layer and the buffering type ([view entity buffering](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v2_view_buffering.htm), [DEFINE VIEW ENTITY BUFFER](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_define_view_entity_buffer.htm)).

The documentation restricts which views can be buffered. Among other things, the data sources must be tables or buffer-enabled view entities, and the view has no input parameters and no session variables other than `$session.client`. Section 11 covers when buffering pays off.

### 3.5 Link every amount to its currency and every quantity to its unit

Annotate an amount element with `@Semantics.amount.currencyCode` and a quantity element with `@Semantics.quantity.unitOfMeasure`. Each points to the element that holds the currency key or the unit ([ABAP annotation definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_abap_ddla.htm)). Without the reference, a consumer cannot format or convert the value correctly. A `CAST` to the types `CURR` or `QUAN` needs this reference too (5.1).

```abap
@Semantics.amount.currencyCode: 'Currency'
net_amount as NetAmount,
currency   as Currency
```

The documentation calls the annotation mandatory for `abap.curr` and `abap.quan` elements of a view entity ([element annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_element_annotation.htm)). Activation tests in Standard ABAP and ABAP for Cloud Development showed what the syntax check enforces for an amount; quantities were not tested:

- A table field whose DDIC definition already names its currency field activated without the annotation, as long as the view also selected that currency field.
- The same view without the currency field was rejected: `Reference field CURRENCY does not exist locally`.
- A calculated `abap.curr` element without the annotation was rejected: `Element NETAMOUNT: missing CUKY-reference annotation Semantics.amount.currencyCode`.

Write the annotation on every amount and quantity anyway, so that the reference is visible in the view and survives a later change of the expression.

### 3.6 Put presentation annotations into metadata extensions

UI annotations change more often than the data model, and different layers may need different ones. Keep them in a metadata extension (`ANNOTATE ENTITY`) instead of the data definition. This is a team rule.

According to the ABAP Keyword Documentation ([metadata extensions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_meta_data_extensions.htm), [ANNOTATE ENTITY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_annotate_view.htm)):

- The extended entity must allow it with `@Metadata.allowExtensions: true`.
- The metadata extension must name its layer with `@Metadata.layer`.
- Only annotations whose definition allows use in metadata extensions may appear there; others give a syntax error.

Section 9 covers layers and priorities.

### 3.7 Use only annotations that SAP defines

An annotation that no CDS annotation definition defines is a syntax error in a view entity ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm)). Apart from the SAP annotations, no annotations should currently be specified in CDS source code ([SAP annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_sap.htm)).

The CDS syntax check does not evaluate what a framework-specific annotation means. Errors in that meaning show up only in the framework's own checks. So check a `@UI` or `@OData` annotation in the consumer that reads it, for example the service preview. That last step is a team rule.

### 3.8 Leave the pre-RAP transactional `@ObjectModel` annotations out of new views

Annotations such as `@ObjectModel.transactionalProcessingEnabled` and `@ObjectModel.writeActivePersistence` belong to the transactional model that came before RAP **[verify]**. New transactional applications describe behaviour in RAP, which is outside the scope of CDSGuide. Keep these annotations in existing views only. This is a team rule.

### 3.9 Classify every view of a layered model with `@VDM.viewType`

Give every view entity that is part of a layered model (interface, consumption and helper views that build on each other) a view type: `#BASIC` or `#COMPOSITE` for a `ZSM_I_` view, `#CONSUMPTION` for a `ZSM_C_` consumption view, and `@VDM.private: true` for a `ZSM_P_` helper view. The annotation has no influence on runtime ([framework-specific annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_frmwrk_tables.htm); annotation documentation `VDM` in ADT). It tells readers and VDM-based tools which layer a view belongs to, and the syntax check accepts only the values of the annotation definition. A view reads only views of a lower layer. A stand-alone view outside such a model, for example a single example view or a one-off read, needs no view type. These are team rules. [02-CDS-Basics/VDM.md](../02-CDS-Basics/VDM.md) describes the layers.

---

## 4 Data Modelling: Associations, Joins and Path Expressions

### 4.1 Model relationships as associations; join only what every row needs

An association becomes a join on the database only when a path expression uses it. Exposing an association in the element list without using it generates no join ([associations and joins](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_assoc_join_v2.htm)). So a view can offer many relationships and pay only for those a consumer follows.

Use a join where every row of the view needs the joined data, and an association where data is optional or needed only by some consumers. The ABAP Keyword Documentation states no preference between the two, so this is a team rule.

### 4.2 Always state the cardinality, and state it in words

A cardinality can be written in words (`association of many to one`) or in numbers (`association [0..1]`). The ABAP Keyword Documentation recommends the words syntax and recommends always stating the cardinality. The two forms must not be mixed ([cardinality](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cardinality_v2.htm)). Without a cardinality, the default is *many to one*. The numeric form also defaults to `[0..1]`.

```abap
// ✅ cardinality stated, in words
association of many to one ZSM_I_Customer as _Customer
  on $projection.Customer = _Customer.Customer

// ❌ cardinality left to the default
association to ZSM_I_Customer as _Customer
  on $projection.Customer = _Customer.Customer
```

> ⚠️ **VERSION-DEPENDENT: cardinality in words.** Older releases know only the numeric form. Check the ABAP Keyword Documentation of your release.

Joins can carry a cardinality too: for an inner join or a left outer join, one can optionally be specified ([joins](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_joined_data_source_v2.htm)). Where you know it, state it there as well, under the same conditions as 4.3. This is a team rule.

> ⚠️ **VERSION-DEPENDENT: join cardinality.** Check the ABAP Keyword Documentation of your release before you use it.

### 4.3 Declare the cardinality that the data really has

The database optimizer relies on the declared cardinality. If the data does not match it, the result can be undefined, and the documentation shows an example where a wrong cardinality changes the number of rows ([cardinality](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cardinality_v2.htm)). The syntax check usually only warns. Derive the cardinality from the keys of both sides, not from the data you see today.

### 4.4 Expose associations for navigation, and keep their ON fields in the element list

A consumer can follow an association only when the view lists it in its element list. The documentation sets two conditions for that ([associations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm)):

- The source fields of the ON condition must be in the element list.
- If the ON condition uses `$projection` for a path expression, a literal or an expression of the element list, the association cannot be exposed.

Write ON conditions on plain fields of the element list (`$projection.Customer`), and list the association after the fields.

### 4.5 Use a to-many path only where repeated rows are intended

The documentation requires a unique path result only in the places listed below ([path expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_v2.htm)). It states no such restriction for the element list of a view without aggregates, and an element reached through a path there becomes a left outer join by default. So a to-many path in the element list repeats every source row once for each target row. This is our reading of those statements, not a sentence of the documentation.

In `WHERE`, `HAVING`, and for non-aggregated elements next to aggregates, the documentation requires a unique result. The path must be *to one*, or the filter must make it unique with `1:` in the path attributes.

Use a to-many path in the element list only in an aggregating or deliberately row-multiplying view. Otherwise filter the path down to one row. This is a team rule.

### 4.6 Know the join type of each path expression

A path expression in `FROM` becomes an inner join. Everywhere else it becomes a left outer join by default: the element list, `WHERE`, `HAVING`, `GROUP BY`, `CASE`, `CAST`, aggregates and functions ([path expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_v2.htm)). The attribute `[inner]` changes the default for one path step.

A filter in the path expression replaces any `WITH DEFAULT FILTER` of the association. A left outer path delivers null values where no target row exists. Plan for them (5.4).

```abap
// left outer by default: orders without a customer keep their row
_Customer.CustomerName,

// inner: orders without a customer drop out
_Customer[inner].CustomerName
```

### 4.7 Combine result sets with `UNION ALL` unless duplicates must go

`UNION` removes duplicate rows across all columns, while `UNION ALL` keeps every row ([UNION](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v2.htm)). Removing duplicates costs a comparison of every row. Use `UNION` only when duplicates can occur and must not. This last point is a team rule.

The documentation sets these rules for a union in a view entity:

- `@Metadata.ignorePropagatedAnnotations: true` must be set.
- Every branch has the same number of elements, with compatible types. The element names, or their aliases, must match in every branch. The first branch determines the data types ([UNION](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_union_v2.htm)).
- Key elements must match in every branch.
- Element annotations are allowed only in the first branch.
- An exposed association must appear in every branch with the same cardinality, position and ON logic.

> ⚠️ **VERSION-DEPENDENT: `INTERSECT` and `EXCEPT`.** The documentation lists both set operators for view entities ([set operators](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_set_operators.htm)). Check the ABAP Keyword Documentation of your release before you use them.

### 4.8 Write explicit ON conditions; use `CROSS JOIN` only on purpose

Inner and outer joins need an ON condition, and a cross join must not have one ([joins](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_joined_data_source_v2.htm)). Path expressions and other CDS DDL expressions are not allowed in a join's ON condition. On the right-hand side, compare with a field of one of the two data sources, a literal, a parameter, a session variable, a built-in function or a CDS scalar function.

Write a built-in function on the right-hand side only. In activation tests in Standard ABAP and ABAP for Cloud Development, `on Demo.category = left( Code.commodity_code, 4 )` activated, while `on left( Code.commodity_code, 4 ) = Demo.category` failed with `Expression type FUNCTION not allowed in expression context COMPARISON, clause type COMP_LEFT`.

A cross join combines every row with every row. Use it only when that combination is the point, for example with a one-row settings table, and say so in a comment. This is a team rule.

### 4.9 Read texts through an association, filtered on the language

A text table holds one row per key and language. According to the ABAP Keyword Documentation:

- An association can carry a default filter, `WITH DEFAULT FILTER cds_cond`. A filter written in a path expression replaces the default filter instead of adding to it ([associations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_association_v2.htm)).
- A path filter compares a field of the target with a field, a literal, a parameter, a session variable or a function. Without an explicit join type, the filter is written without `WHERE` ([path filters](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_filter_v2.htm)).
- A path attribute can declare the filtered path as to-one, as in `_Items[to one: currency <> 'EUR']` ([path attributes](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_attr_v2.htm)).
- `$session.system_language` holds the text environment language, `sy-langu` (6.4).

Model the text table as a to-many association and filter it on the language where you read the text, declared as to-one. Use a language parameter with `@Environment.systemField: #SYSTEM_LANGUAGE` (6.2) where a caller must be able to choose the language. Never join a text table without a language condition: every row of the view would repeat once per language. These are team rules.

```abap
association of one to many ZSM_I_MaterialText as _Text
  on $projection.Material = _Text.Material
...
_Text[to one: Language = $session.system_language].MaterialName as MaterialName,
_Text
```

Annotations that mark text elements for frameworks, such as `@ObjectModel.text.association`, are not on the pages checked for this rule.

---

## 5 Expressions and Built-In Functions

### 5.1 Cast to a data element when the result needs meaning, to a built-in type otherwise

`CAST` accepts a CDS type, a data element or a built-in dictionary type (`abap.xxx`) as its target ([CAST](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cast_expression_v2.htm)). The documentation gives these rules:

- A cast to a data element or CDS type takes over its semantic properties, such as the field labels.
- `PRESERVING TYPE` changes only those semantic properties. It requires that the built-in type, length and decimals match exactly.
- A cast to the same type and length without `PRESERVING TYPE` gives a syntax warning.
- `FLTP` cannot be cast to other numeric types.
- A target of type `CURR` or `QUAN` needs a currency or unit reference (3.5).

```abap
// ✅ result carries the labels of the data element
cast( order_type as zsm_e_order_type preserving type ) as OrderType,

// ✅ technical result, no labels needed
cast( quantity as abap.dec( 13, 3 ) ) as QuantityDecimal
```

### 5.2 Write typed literals

The ABAP Keyword Documentation says that typed literals (`abap.char'A'`, `abap.int4'10'`) should be used instead of untyped ones in view entities. The type is then visible and checked ([typed literals](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_typed_literal_v2.htm)). They are allowed wherever untyped literals are, except in the ON condition of an association.

This includes function arguments that must be literals. In activation tests in Standard ABAP and ABAP for Cloud Development, `instr`, `lpad`, `rpad`, `ltrim` and `rtrim` accepted typed character literals such as `abap.char'0'` in their literal-only arguments.

```abap
// ✅ the literal's type is explicit
where order_status = abap.char'C'

// ❌ untyped literal
where order_status = 'C'
```

> ⚠️ **VERSION-DEPENDENT: typed literals.** Check the ABAP Keyword Documentation of your release before using them.

### 5.3 Use `COALESCE` for a fallback value and `CASE` for a decision; give `CASE` an `ELSE`

`COALESCE( arg1, arg2 )` takes exactly two arguments and returns `arg2` when `arg1` is null ([COALESCE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_coalesce_expression_v2.htm)). Use it where a missing value only needs a replacement. Use `CASE` where the value depends on conditions.

A `CASE` whose `WHEN` branches all fail and that has no `ELSE` returns null ([simple CASE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_simple_case_expression_v2.htm), [searched CASE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_searched_case_expr_v2.htm)). Write the `ELSE`, even as `else null`, so that the reader sees the fallback was intended. That last point is a team rule.

The [CASE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_case_expression_v2.htm) syntax names `ELSE NULL` as a branch of its own. In activation tests in Standard ABAP and ABAP for Cloud Development, `else null` activated, while `null` in a `THEN` branch and `cast( null as … )` were rejected with `Unexpected keyword "null"`. Write `null` only as `else null`.

### 5.4 Plan for null values

Null values reach a view through left outer joins and path expressions (4.6). According to the ABAP Keyword Documentation:

- An arithmetic expression with a null operand is null ([arithmetic expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_arithmetic_expression_v2.htm)).
- SQL functions return null for a null argument, except `COALESCE` ([SQL functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_v2.htm)).
- `IS NULL` and `IS NOT NULL` test for it ([IS NULL](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_cond_expr_null_v2.htm)).

Decide for each element that can become null whether the consumer should see null or a replacement. Replace it with `COALESCE` where null has no meaning. Note that ABAP SQL places the initial value in the target when it reads a null value: a test with the CDS test environment read a null date as initial in Standard ABAP and in ABAP for Cloud Development ([11-Testing/CDS-Test-Double.md](../11-Testing/CDS-Test-Double.md)). This is a team rule.

### 5.5 Choose the error behaviour of date functions deliberately

`DATS_ADD_DAYS` and `DATS_ADD_MONTHS` take a third parameter, `on_error`, as a case-sensitive literal ([date functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_date_functions_v2.htm)):

| Value | On an invalid date |
|---|---|
| `'FAIL'` | Raises an exception |
| `'NULL'` | Returns null |
| `'INITIAL'` | Returns the initial value |
| `'UNCHANGED'` | Returns the date unchanged |

Choose `'FAIL'` where an invalid date means broken data that must stop the read. Choose `'NULL'` where the consumer can handle a missing result. `'INITIAL'` hides the error behind a valid-looking value, so use it only when the consumer treats the initial date as "none".

The same page documents `DATN_*` functions for the type `DATN`. Use them for that type. The choice between the values is a team rule.

### 5.6 Choose the error handling of currency and unit conversion deliberately

`CURRENCY_CONVERSION` needs `amount`, `source_currency`, `target_currency` and `exchange_rate_date`. `UNIT_CONVERSION` needs `quantity`, `source_unit` and `target_unit`. Both take an optional `error_handling` with the values below ([unit and currency conversion](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_conv_func_unit_curr_v2.htm)):

| Value | Behaviour |
|---|---|
| `'FAIL_ON_ERROR'` | Default; the read fails |
| `'SET_TO_NULL'` | The result is null |
| `'KEEP_UNCONVERTED'` | The unconverted value is returned |

State `error_handling` even when you want the default, so the reader sees the decision. Avoid `'KEEP_UNCONVERTED'` in totals: it adds values in different currencies or units without warning. Pass the exchange rate date as a parameter or a document date, not `$session.system_date`, unless the current rate is really meant (section 6). The parameter `client` must not be a field of the data source.

These choices are team rules. The facts are from the documentation.

### 5.7 Divide decimal numbers with `DIVISION` and keep zero out of every divisor

According to the ABAP Keyword Documentation ([arithmetic expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_arithmetic_expression_v2.htm), [numeric functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_numeric_v2.htm)):

- The operator `/` with two integers returns `DECFLOAT34`.
- `DIVISION( arg1, arg2, dec )` is available for operands of the types `INT1`, `INT2`, `INT4`, `INT8` and `DEC`. It returns a `DEC` result rounded to `dec` decimal places. `CURR` and `QUAN` are not among its argument types.
- `DIV( arg1, arg2 )` returns an integer. Its sign rules differ from ABAP's `DIV`.
- The right operand of `/`, and the second argument of `DIV`, must not be 0.

What happens at runtime when a divisor is 0 is not described on the pages checked **[verify]**. Guard every divisor that can be 0 with `CASE`.

Cast amounts and quantities to `DEC` before you divide them, and give the result its currency reference again (3.5). The guard and the casts are team rules.

In the example, the guard returns null when the quantity is initial. Whether the consumer should see null or a replacement value is decided per element (5.4); `null` is written only as `else null` (5.3).

```abap
@Semantics.amount.currencyCode: 'Currency'
cast( case when quantity is not initial
           then division( cast( net_amount as abap.dec( 15, 2 ) ),
                          cast( quantity   as abap.dec( 13, 3 ) ), abap.int1'2' )
           else null
      end as abap.curr( 15, 2 ) ) as NetPricePerUnit,
currency as Currency
```

A full view entity with this element list, on a test table, activated in Standard ABAP and ABAP for Cloud Development, at that time with the untyped scale `2`. The typed scale `abap.int1'2'` shown here activated in both systems in the view entity of [06-Built-In-Functions/Math.md](../06-Built-In-Functions/Math.md); `abap.int4'2'` was tried only in Standard ABAP, where it was rejected with an error that names `INT1` as the supported type.

---

## 6 Parameters and Session Variables

### 6.1 Use a parameter for a value the caller chooses, a session variable for the caller's context

An input parameter is declared after `WITH PARAMETERS` and read inside the view as `$parameters.pname` ([parameter list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_parameter_list_v2.htm)). A session variable such as `$session.user` or `$session.system_date` holds the context of the current session ([session variables](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_session_variable_v2.htm)).

According to the ABAP Keyword Documentation ([parameters](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_param.htm)):

- A parameter has an elementary type.
- A service binding accepts only parameters typed with a data element or a simple type, not with a built-in dictionary type such as `abap.dats` (10.4). Type parameters with a data element, such as `zsm_e_keydate`. That typing is a team rule for all views.
- Optional input parameters and replacement values cannot be defined. Every caller must supply every parameter, unless ABAP SQL fills it implicitly (6.2).

Use a parameter where the caller decides the value, for example a key date that may lie in the past. Use a session variable only where the value is the session's own context and no caller should change it. A parameter also blocks the entity buffer (3.4), so do not add one without a need. The choice is a team rule.

```abap
// ✅ the caller chooses the key date
define view entity ZSM_I_PriceAtDate
  with parameters
    P_KeyDate : zsm_e_keydate
  as select from zsm_t_price
{
  key material   as Material,
      @Semantics.amount.currencyCode: 'Currency'
      net_price  as NetPrice,
      currency   as Currency
}
where valid_from <= $parameters.P_KeyDate
  and valid_to   >= $parameters.P_KeyDate
```

### 6.2 Fill context parameters with `@Environment.systemField`

`@Environment.systemField` on a parameter names the system field whose value ABAP SQL passes when the caller gives no actual parameter ([parameter annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_parameter_annotations.htm)):

| Value | Filled from |
|---|---|
| `#CLIENT` | `sy-mandt`; an explicit actual parameter is not allowed |
| `#SYSTEM_DATE` | `sy-datum` |
| `#SYSTEM_TIME` | `sy-uzeit` |
| `#SYSTEM_LANGUAGE` | `sy-langu` |
| `#USER` | `sy-uname` |
| `#USER_DATE` | not stated; see below |
| `#USER_TIMEZONE` | not stated; see below |

The page says that in a view entity, a missing or wrong value is a syntax error. It lists only the first five values. The [ABAP annotation definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_annotations_abap_ddla.htm) add `#USER_DATE` and `#USER_TIMEZONE`, without naming a system field. A view entity with one parameter for each activated in Standard ABAP and ABAP for Cloud Development. The [system fields](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensystem_fields.htm) page describes `sy-datlo` as the user date and `sy-zonlo` as the user time zone; that these fill the two parameters is an inference **[verify]**.

The documentation calls such a parameter generally preferable to reading the session variable directly ([built-in session variables](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_session_var_builtin_v2.htm)). The caller can then override the value, and a test can pass a fixed one.

```abap
// ✅ defaults to today in ABAP SQL, yet a caller or a test can pass another date
with parameters
  @Environment.systemField: #SYSTEM_DATE
  P_KeyDate : zsm_e_keydate
```

### 6.3 Pass every parameter explicitly when a CDS entity reads a parameterized entity

`@Environment.systemField` acts only in ABAP SQL. When one CDS entity selects from another, the annotation has no effect, and actual parameters must be specified explicitly ([parameter annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_parameter_annotations.htm)).

The actual parameters follow the entity name with a colon, `entity( pname : value )`, while ABAP SQL writes `entity( pname = value )`. Literals, parameters, session variables and enumerated constants are allowed, and the types should match exactly ([parameters in SELECT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_parameters_v2.htm)).

```abap
// ✅ the outer view hands its own key date down
define view entity ZSM_C_PriceAtDate
  with parameters
    P_KeyDate : zsm_e_keydate
  as select from ZSM_I_PriceAtDate( P_KeyDate : $parameters.P_KeyDate )
{
  key Material,
      NetPrice,
      Currency
}
```

Pass a parameter of the outer view rather than a session variable. Otherwise the outer view loses the override that 6.2 gives. This is a team rule.

### 6.4 Pick the session variable by its meaning

The built-in session variables in a view entity are these ([built-in session variables](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_session_var_builtin_v2.htm)):

| Variable | Value of | Type |
|---|---|---|
| `$session.user` | `sy-uname` | `CHAR` |
| `$session.client` | `sy-mandt`, or the client of `USING CLIENT` | `CLNT(3)` |
| `$session.system_language` | `sy-langu` | `LANG(1)` |
| `$session.system_date` | `sy-datum` | `DATS(8)` |
| `$session.user_timezone` | `sy-zonlo` | `CHAR(6)` |
| `$session.user_date` | `sy-datlo` | `DATS(8)` |

ABAP SQL sets them when it reads the view entity. Without ABAP SQL, their content is undefined, except on SAP HANA.

`system_date` and `user_date` come from different system fields, the system date and the user's local date. Decide which one the business meaning needs, and use a parameter (6.1) where neither fits. `system_language` holds the one-character internal language key, not the two-letter ISO code. These choices are team rules.

> 💡 Client handling in a view entity is implicit through `$session.client` (3.3). Do not filter on the client yourself.

---

## 7 Aggregation and Set Operations

### 7.1 Name every aggregate, and group by every other element

According to the ABAP Keyword Documentation ([aggregate expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_aggregate_functions_v2.htm), [GROUP BY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_group_by_v2.htm)):

- An aggregate expression in the element list needs an alias with `AS`, and the view needs a `GROUP BY` clause.
- `GROUP BY` lists every element that is not aggregated.
- `GROUP BY` takes the field names of the data source, not the aliases. With a join, each field carries its data source prefix.
- Only fields and path expressions that are in the element list can be grouped.

```abap
// ✅ one row per customer; grouped by the source field, not the alias
define view entity ZSM_I_CustomerOrderTotal
  as select from zsm_t_sorder
{
  key customer          as Customer,
  key currency          as Currency,
      @Semantics.amount.currencyCode: 'Currency'
      sum( net_amount ) as TotalNetAmount,
      count(*)          as NumberOfOrders
}
group by customer, currency
```

Group an amount together with its currency, and a quantity with its unit. Summing across currencies or units gives a number without meaning. This last point is a team rule.

Group only by elements that are in the element list. In an activation test in Standard ABAP and in ABAP for Cloud Development, `group by vbeln, waers, auart` with `auart` not in the element list activated, although the ABAP Keyword Documentation checked allows only element-list fields. Keep to the documented form as a team rule: a field that is grouped but not shown splits the groups, and the result then has rows that look like duplicates.

### 7.2 Write `AVG` with `AS`, and keep the reference annotation on aggregated amounts and quantities

According to the ABAP Keyword Documentation ([aggregate expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_aggregate_functions_v2.htm), [AVG AS](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_avg_as_v2.htm)):

- `AVG` must always be written as `AVG( [DISTINCT] arg AS dtype )`. The target type is `DEC`, `CURR`, `QUAN`, `DECFLOAT16`, `DECFLOAT34` or `FLTP`, never an integer type, and its value range must cover the argument.
- An amount of type `CURR` needs the target type `CURR` with the same number of decimals.
- If the argument carries `@Semantics.amount.currencyCode` or `@Semantics.quantity.unitOfMeasure`, the `AVG` result must carry the same annotation.
- `MAX`, `MIN` and `SUM` keep the type of the argument, so an aggregated amount or quantity can need its reference annotation too (3.5). `COUNT` returns `INT4`.
- Aggregates ignore null values. `COUNT` never returns null.

```abap
@Semantics.amount.currencyCode: 'Currency'
avg( net_amount as abap.curr( 15, 2 ) ) as AverageNetAmount
```

### 7.3 Filter rows in `WHERE` and groups in `HAVING`

`WHERE` is evaluated before grouping ([GROUP BY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_group_by_v2.htm)). `HAVING` filters the grouped result. It is allowed only together with `GROUP BY`, and only `HAVING` can contain aggregates ([HAVING](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_having_clause_v2.htm)). `HAVING` supports neither `BETWEEN` nor `IS INITIAL`, and its path expressions must be to-one.

Put every condition that does not depend on an aggregate into `WHERE`. Fewer rows then reach the grouping. Section 11 covers performance in general. This is a team rule.

```abap
// ✅ row filter before grouping, group filter after it
where order_status = abap.char'C'
group by customer, currency
having sum( net_amount ) > $parameters.P_MinAmount
```

### 7.4 Remove duplicates only on purpose: `DISTINCT`, `INTERSECT` and `EXCEPT` compare all columns

According to the ABAP Keyword Documentation:

- `SELECT DISTINCT` removes duplicate rows, and all columns count, not just the key fields ([SELECT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_statement_v2.htm)).
- `INTERSECT` returns the distinct rows that are in every result set. `INTERSECT` and `EXCEPT` have no `ALL` variant ([INTERSECT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_intersect_v2.htm), [EXCEPT](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_except_v2.htm)).
- `EXCEPT` returns the rows of the first result set that are not in the others. The [set operators](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_set_operators.htm) page says *distinct* rows. The definition on the `EXCEPT` page says *all* rows, while its example says that only unique rows are returned. A test with the CDS test environment returned each row once, although the first branch held it twice, in Standard ABAP and in ABAP for Cloud Development ([11-Testing/CDS-Test-Double.md](../11-Testing/CDS-Test-Double.md)).
- Both need `@Metadata.ignorePropagatedAnnotations: true` and follow the branch rules of `UNION` (4.7). `INTERSECT` loses the reference annotations; the first branch must state them again, and they are mandatory for `CURR` and `QUAN`.
- The maximum number of branches depends on the database. Exceeding it prevents activation.

Duplicates in a view usually come from a to-many path or join (4.5). Fix that cause instead of hiding it with `DISTINCT`. Use `INTERSECT` and `EXCEPT` only where the requirement is a set comparison of whole rows. These are team rules. The version callout of 4.7 applies.

---

## 8 Access Control

CDS access control restricts the rows that ABAP SQL reads from a CDS entity. A CDS role, written in a DCL source, holds access rules. When ABAP SQL reads an entity that has a role, the conditions of the role are added to the read as an extra selection condition ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)). Rule 3.1 covers `@AccessControl.authorizationCheck`. ABAPGuide Rules 8.1 to 8.3 cover authorization checks in ABAP.

### 8.1 Write a role for every entity that ABAP SQL reads and that holds restricted data

According to the ABAP Keyword Documentation ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm), [DEFINE ROLE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_define_role.htm)):

- Access control applies only to the entry-level entity that ABAP SQL reads. The roles of an entity that serves as a data source of another entity are not considered when the wrapping entity is read.
- Access control is not inherited automatically to higher layers of a data model.
- Each role needs its own DCL source, and `DEFINE ROLE` needs `@MappingRole: true`. A role applies to every user implicitly; it is not assigned per user.

So every view that consumers read directly needs its own role, even when the views below it are protected. Name the DCL source after its entity (2.1), mark the entity `#CHECK` (3.1), and write the role in the same change as the view. These are team rules.

```abap
@EndUserText.label: 'Sales orders by sales organization'
@MappingRole: true
define role ZSM_C_SalesOrder {
  grant select on ZSM_C_SalesOrder
    where ( SalesOrganization ) = aspect pfcg_auth( <auth_object>, <auth_field>, actvt = '03' );
}
```

`<auth_object>` and `<auth_field>` stand for the authorization object and field of your application. Do not invent one ([ABAPGuide Rule 8.2](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#82-in-guide-examples-mark-where-the-check-belongs-never-invent-an-authorization-object)).

### 8.2 Never switch access control off for data that users may not all see

`#NOT_ALLOWED` makes ABAP SQL ignore every role of the entity at runtime (3.1). Despite its name, it restricts nothing. Use it only for technical data that no user restriction can apply to, and say why in a comment.

Where a missing role must not mean open access, use `#MANDATORY`. Without a role, ABAP SQL access then ends in a runtime error instead of returning all rows ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm)). The choice is a team rule.

> 🔐 An entity without a role and with the default `#NOT_REQUIRED` returns all rows to every user.

### 8.3 Tie restrictions to authorization objects with `aspect pfcg_auth`

A PFCG condition compares elements of the entity with the user's authorizations for an authorization object ([PFCG conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_pfcg.htm)):

- The number of elements on the left must match the number of mapped authorization fields.
- Further fields can be given fixed values, such as `actvt = '03'`, to consider only matching authorizations.
- Several authorizations of a user are combined with OR, the fields within one authorization with AND.
- With empty parentheses, `( ) = aspect pfcg_auth( ... )` only asks whether the user has any matching authorization at all.

A literal condition such as `where Status = 'C'` applies to every user alike. Use it for a fixed business scope, never as a substitute for a user-dependent check. This is a team rule.

### 8.4 Write `=` in PFCG and user conditions; ignore empty values with `BYPASS WHEN`, not with `?=`

With the operator `?=`, a PFCG condition is also true when all its elements are null or initial, even for a user without the authorization ([PFCG conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_pfcg.htm)). A user condition such as `CreatedBy ?= aspect user` behaves the same way ([user conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_user.htm)).

A full authorization (`*`) for a field creates no condition for that element, so all values pass, including null. Add `and <element> is not null` where null rows must stay hidden.

The operator `?=` applies to all elements in the parentheses and cannot be restricted to one of them. The documentation calls `BYPASS WHEN` the better alternative ([PFCG conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_pfcg.htm)):

- `element BYPASS WHEN IS INITIAL`, `IS NULL` or `IS INITIAL OR NULL` excludes that one element from the authorization filter when its value matches.
- A user without the authorization still sees nothing, even for rows whose elements all have bypass values.

Use `=`. Where an empty value means "not restricted" by design, write `BYPASS WHEN` on that element and say why in a comment. In a user condition such as `CreatedBy ?= aspect user`, write `?=` only by design, with a comment. These are team rules.

> 🔐 Rows with an empty organizational field are visible to every user under `?=`. Check whether such rows exist before you choose it.

### 8.5 Reuse conditions with `inheriting conditions from entity`, not with inherited access rules

A role can take over the conditions of another entity's roles with `INHERITING CONDITIONS FROM ENTITY` ([inheritance](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_inherit.htm)). The ABAP Keyword Documentation lists the inherited access rule (`INHERIT ... FOR GRANT SELECT ON`) as obsolete and says that inheritance conditions should be used instead ([access rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_dcl_role_rules.htm)).

The documentation also states:

- `DEFAULT TRUE` or `DEFAULT FALSE` sets the result when the source entity has no role.
- The source entity's `#NOT_ALLOWED` is ignored by the inheritance.
- If the inherited conditions do not match the current entity, the parent's rules are ignored. The role cannot be activated then, unless it has a full access rule.

Write `default false`, so that a source entity without a role grants nothing. This is a team rule. It is the usual way to protect a view built on a released view (ABAPGuide Rule 7.2) with the released view's own roles.

```abap
grant select on ZSM_C_SalesOrder
  where inheriting conditions from entity ZSM_I_SalesOrder default false;
```

### 8.6 Remember that access rules add up

According to the ABAP Keyword Documentation ([access rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_dcl_role_rules.htm), [conditional rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_dcl_role_cond_rule.htm), [full access rule](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_dcl_role_grant_rule.htm)):

- The rules for one entity are combined with OR, within one role and across roles.
- A rule with `COMBINATION MODE AND` is combined with AND onto the result of the OR rules.
- A full access rule, `grant select on <entity>;` without a condition, gives unrestricted access and overrides all other rules.
- `COMBINATION MODE OR` is the default. The documentation recommends writing it for consistency.
- `REDEFINITION` makes a conditional rule the only access rule for the entity: every other rule, full access rules included, is ignored. It is meant for replacing the rules SAP delivers, works in customer systems only, for at most one rule per entity, and not in `SWITCHABLE` roles.

So a second role, or a delivered role, can only widen access unless it uses `COMBINATION MODE AND` or `REDEFINITION`. Use `REDEFINITION` only to replace delivered rules on purpose, and say so in a comment. Before adding a role, read every role that exists for the entity. Never write a full access rule for data that users may not all see. These are team rules.

### 8.7 Bypass access control only with a written justification, and never through the generated SQL view

ABAP SQL can switch access control off ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm), [SELECT data source](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_data_source.htm)):

- `WITH PRIVILEGED ACCESS` after a data source affects only that entity, not the entities reached through its associations.
- `PRIVILEGED ACCESS` at the last position of the statement switches it off for the whole statement, including association traversal in path expressions. The two cannot be combined.

The SQL view that a DDIC-based view generates has no implicit access control ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)). `WITH PRIVILEGED ACCESS` is currently ignored for DDIC database tables and DDIC views ([SELECT data source](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_data_source.htm)). Reading the SQL view therefore bypasses the roles of the CDS entity without any visible addition.

Apply [ABAPGuide Rule 8.3](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#83-use-with-privileged-access-only-with-a-written-justification): a privileged read carries a comment that says why the restriction does not apply and which check replaces it. Read the CDS entity, never its generated SQL view (1.2).

```abap
" ✅ access-controlled read: the roles of the entity apply
SELECT FROM zsm_c_salesorder
  FIELDS salesorder, netamount
  INTO TABLE @DATA(orders).

" ✅ privileged read with its justification
" Privileged: the totals job aggregates across all sales organizations and
" outputs no single document; access is limited by the job's own role.
SELECT FROM zsm_c_salesorder WITH PRIVILEGED ACCESS
  FIELDS salesorganization, currency, SUM( netamount ) AS total
  GROUP BY salesorganization, currency
  INTO TABLE @DATA(totals).

" The DDIC-based view ZSM_I_SalesOrderLegacy generates the SQL view
" ZSM_SQ_SORDER (@AbapCatalog.sqlViewName).

" ✅ access-controlled read: the CDS entity of the DDIC-based view
SELECT FROM zsm_i_salesorderlegacy
  FIELDS salesorder, netamount
  INTO TABLE @DATA(legacy_orders).

" ❌ its generated SQL view: no access control, no trace of the bypass
SELECT FROM zsm_sq_sorder
  FIELDS salesorder, netamount
  INTO TABLE @DATA(all_orders).
```

> ⚠️ **VERSION-DEPENDENT: `WITH PRIVILEGED ACCESS` and `PRIVILEGED ACCESS`.** Check the ABAP Keyword Documentation of your release.

CDS access control also does not apply in these cases ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm), [PFCG conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_cond_pfcg.htm)):

- Client-independent access. ABAP SQL allows `USING` only for entities whose access control is disabled.
- Code in the update task. There, PFCG conditions behave like full authorization.
- Emergency mode with the user SAP*. Access control is then disabled, literal and user conditions included.

> 🔐 In update task code and in client-independent reads, a role restricts nothing. Check the authorization in ABAP before such a read ([ABAPGuide Rule 8.1](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#81-check-authorization-wherever-business-data-is-read-or-changed-and-evaluate-sy-subrc)).

### 8.8 Write conditions on elements of the protected entity

Path expressions are allowed in access conditions. The ABAP Keyword Documentation advises specifying elements of the entity directly and using path expressions only in exceptional cases, because path expressions with several values can slow the query ([access conditions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_dcl_role_conditions.htm)).

Expose the fields that the roles need, such as the sales organization or the company code, as elements of the entity. A condition on an element is also easier to review than one on a path. The last point is a team rule.

---

## 9 Extensions and Metadata Extensions

### 9.1 Extend a view you do not own; never copy it to change it

A CDS view extension adds to an existing view. It cannot change, overwrite or delete the view's elements, and it lives in a DDL source of its own ([CDS entity extensions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_extension.htm)). The original view stays SAP's or its owner's, and an upgrade does not overwrite the addition.

A copy, by contrast, stops receiving the owner's corrections. Extend the view instead, as long as the extension can express the change. This is a team rule.

In a restricted ABAP language version, such as ABAP for Cloud Development, only views released under the C0 contract for extensions can be extended ([CDS entity extensions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_extension.htm)).

### 9.2 Extend a view entity with `EXTEND VIEW ENTITY`, a DDIC-based view with `EXTEND VIEW`

According to the ABAP Keyword Documentation ([view extensions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_extend.htm)):

- `EXTEND VIEW` creates a DDIC append view and is the statement for DDIC-based views. On a view entity it activates for compatibility, but the syntax specific to view entities is not supported there.
- `EXTEND VIEW ENTITY` is recommended for view entities and projection views. It creates no append view, has a single name, which is also its repository name, and allows no header annotations.

Name a view entity extension with `ZSM_XV_` (2.1). An existing `EXTEND VIEW` on a DDIC-based view stays as it is (1.2).

> ⚠️ **VERSION-DEPENDENT: `EXTEND VIEW ENTITY`.** Check the ABAP Keyword Documentation of your release.

### 9.3 Decide in every view how it may be extended

`@AbapCatalog.viewEnhancementCategory` states which extensions a view entity allows ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm)):

| Value | Allows |
|---|---|
| `#PROJECTION_LIST` | Elements and associations added to the element list. The default. Not for views with aggregates or set operators |
| `#GROUP_BY` | Extensions of a view with aggregates; only together with `#PROJECTION_LIST` |
| `#UNION` | Extensions of a view with `UNION`, `INTERSECT` or `EXCEPT`; only together with `#PROJECTION_LIST` |
| `#NONE` | No extension; cannot be combined. Required for views with `LRAW` or `LCHR` elements |

The same page documents `@AbapCatalog.extensibility.dataSources`, an allowlist of data sources and associations that extensions may use. Their targets must have a maximum cardinality of one, and the list is not allowed in union views.

Write the category in every view. Use `#NONE` unless the view is meant to be extended, as ABAPGuide Rule 7.23 asks for tables. Without the annotation, the default `#PROJECTION_LIST` applies. This is a team rule.

```abap
// ✅ an aggregating view that partners may extend
@AbapCatalog.viewEnhancementCategory: [#PROJECTION_LIST, #GROUP_BY]

// ✅ a view that no one should extend
@AbapCatalog.viewEnhancementCategory: [#NONE]
```

> ⚠️ `@Metadata.allowExtensions` is the prerequisite for metadata extensions (3.6). The pages checked do not connect it with view extensions, which the enhancement category above governs. A test confirmed this: an `EXTEND VIEW` on a DDIC-based view without `@Metadata.allowExtensions` activated in Standard ABAP.

### 9.4 Give added elements names that cannot clash

An extension shares the element namespace of the view it extends. SAP can add elements to its own view later, and a second extension can add elements too. Start the alias of every added element and association with `ZZ`, followed by CamelCase, such as `ZZPriority` or `_ZZPriorityText`. The table fields behind them come from append structures or extension includes. [ABAPGuide Rule 7.23](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#723-give-every-custom-table-and-structure-a-deliberate-enhancement-category) covers the enhancement category that allows them.

The pages checked state no naming rule for extension elements. This is a team rule.

### 9.5 Write one metadata extension per entity and layer

According to the ABAP Keyword Documentation ([evaluation of metadata extensions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_meta_data_extension_eval.htm), [ANNOTATE ENTITY](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_annotate_view.htm)):

- The layers rank from highest to lowest: `#CUSTOMER`, `#PARTNER`, `#INDUSTRY`, `#LOCALIZATION`, `#CORE`. An annotation in a higher layer overrides the same annotation in a lower one.
- Annotations of a metadata extension override those of the data definition. The data definition's annotations count only where no metadata extension sets the same annotation.
- With several metadata extensions in the same layer, the annotations of the first one found are used. The order is undefined but stable.
- If several metadata extensions of the entity specify the same annotation, the syntax check warns, and the annotation of the first metadata extension found is used.
- `ANNOTATE ENTITY` works for every entity except table functions.
- Annotations in metadata extensions have no effect on activation or on ABAP runtime behaviour. Frameworks read them through an API.

Never write two metadata extensions for one entity in the same layer: which one wins is not defined. Treat the warning as an error (14.1). Use `#CORE` for the views you own and `#CUSTOMER` to adjust views you do not own. Name the metadata extension after its entity (2.1). 3.6 covers what goes into a metadata extension. These are team rules.

```abap
@Metadata.layer: #CORE
annotate entity ZSM_C_SalesOrder with
{
  @UI.lineItem: [{ position: 10 }]
  SalesOrder;
}
```

---

## 10 Service Exposure

A service definition (`DEFINE SERVICE`) names the CDS entities that a business service exposes. A service binding binds it to a protocol and publishes it ([service definitions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_definitions.htm), [service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)). The behaviour of a RAP business object is out of scope here (1.5).

### 10.1 Expose consumption views, and only entities that belong together

`DEFINE SERVICE` exposes CDS views, abstract entities and custom entities. The ABAP Keyword Documentation says that the entities of one service definition should be semantically related ([DEFINE SERVICE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_define_service.htm)).

Expose the consumption views (`ZSM_C_`) or projection views made for the service, never the interface views (`ZSM_I_`) or tables below them. A consumption view fixes what the service shows, while the interface view stays free to serve other consumers. Write one service definition per business purpose, named by ABAPGuide Rule 2.6 (`ZSM_UI_` or `ZSM_API_`). These are team rules.

### 10.2 Give every exposed entity an alias, and expose the targets of its associations

An entity exposed with `AS alias` is reached under the alias, and the alias must be used when the service is accessed ([DEFINE SERVICE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_define_service.htm)). The documentation recommends exposing the targets of the entities' associations too. A service navigates with `$expand` only to association targets that it exposes ([service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)).

Write an alias for every entity, in CamelCase and named after the business object, such as `SalesOrder`. The alias keeps the service stable when a view is renamed or replaced. The alias style is a team rule.

```abap
define service ZSM_UI_SalesOrder {
  expose ZSM_C_SalesOrder     as SalesOrder;
  expose ZSM_C_SalesOrderItem as SalesOrderItem;
  expose ZSM_C_Customer       as Customer;
}
```

### 10.3 Choose the binding type by the consumer

A service binding has one of these types ([service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)):

| Binding type | For |
|---|---|
| OData V2 or V4, UI | UI technologies such as SAPUI5; carries the UI annotations |
| OData V2 or V4, Web API | Other programs; limited to the data |
| InA | Analytical queries |
| SQL | ABAP SQL services |

One service definition can be bound in several service bindings with different protocols ([DEFINE SERVICE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_define_service.htm)). Bind a UI service as UI and an interface for other programs as Web API, each with its own service definition (10.1). Use OData V4 unless the consumer needs V2. Name the binding by ABAPGuide Rule 2.6 (`_O4`, `_O2`). These are team rules.

> ⚠️ **VERSION-DEPENDENT: binding types and OData versions.** The types offered depend on the release and the system. Check the ABAP Keyword Documentation of your release.

### 10.4 Meet the binding's checks in the views, not in the service

Activating a service binding checks, among other things, that every exposed entity has at least one key element and that the association cardinalities are correct. Abstract entities cannot be bound. Input parameters must be typed with a data element or a simple type; a direct typing with a built-in dictionary type is not allowed ([service bindings](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_service_bindings.htm)). The relationships between exposed entities are not checked when the service definition is activated ([DEFINE SERVICE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_define_service.htm)).

So keys, cardinalities and parameter types belong in the views (4.2, 4.3, 6.1) before the service exists. A binding that fails activation points to the view, not to the service definition.

A provider contract (`PROVIDER CONTRACTS`) makes the syntax check of a service definition stricter for one scenario. It must match the binding type, and the C0 release of a service definition requires one ([provider contracts](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abensrvd_provider_contract.htm)). State it where the documentation of your release offers one for your scenario. This last point is a team rule.

---

## 11 Performance

### 11.1 Measure on the database before you change a view

A CDS view runs as SQL on the database, and its cost shows only there. Apply [ABAPGuide Rule 9.1](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#91-measure-before-you-optimise): trace the read with the SQL trace (`ST05`) on realistic data volumes before and after a change, and keep the change only if the measurement shows a gain. This is a team rule.

### 11.2 Restrict data where it enters, and write the same path filter the same way

`WHERE` reduces the rows before grouping (7.3), and a restriction in a lower view reaches every consumer. Put a condition that always holds for the data into the lowest view where it is true, not into each consumer. This is a team rule.

Associations that a view uses as joins are mapped to as few joins as possible. Path expressions with semantically identical filter conditions share one join ([path expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_v2.htm)). Write a filter that you repeat in several path expressions identically, so that it can share the join. Keep to-many paths out of the element list unless the rule of 4.5 allows them.

### 11.3 Declare the expected size and service quality with `@ObjectModel.usageType`

The ABAP Keyword Documentation defines three annotations for this ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm), [entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_entity_annotations.htm)):

- `sizeCategory` states the expected number of rows the read scans: `#S` under 1,000, `#M` under 100,000, `#L` under 10,000,000, `#XL` under 100,000,000, `#XXL` 100,000,000 or more. The default is `#S`.
- `serviceQuality` sets a performance class. Classes `#A` to `#D` limit, among other things, the number of tables (3, 5, 15, 100) and the time for reading a single row. For `#D` the documentation says performance should be checked and monitored with realistic data. The default is `#X`.
- `dataClass` states the kind of data. The default is `#MIXED`.

The documentation adds that a view entity used in an application should not access more than 100 database tables, and that ATC can check these rules.

Set the three annotations in every view that an application reads, with values that you have measured (11.1). This is a team rule.

```abap
@ObjectModel.usageType: {
  sizeCategory:   #L,
  serviceQuality: #C,
  dataClass:      #MIXED
}
```

### 11.4 Buffer a view entity only when it meets every condition and is read far more often than changed

The entity buffer (3.4) has strict conditions ([view entity buffering](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_v2_view_buffering.htm)):

- Every data source is a table or a view entity that allows buffering itself, down to the last layer.
- The view has at least one key element, with at most 900 bytes for the combined key.
- No input parameters, no session variables other than `$session.client`, and no calculations that depend on something other than the database content.
- No tables with data aging, and no customer extensions.
- A union gives a warning, because duplicate key values can make the buffer behave unexpectedly.
- Several buffered layers store the same data more than once.

A view that allows a buffer cannot be extended by customers, so decide between 9.3 and buffering. Buffer small, read-mostly data such as settings and texts, and only after a measurement (11.1). These are team rules.

### 11.5 Keep virtual elements few, and never rely on them in ABAP SQL

A virtual element of a projection view is not stored on the database. It is calculated at runtime, usually in ABAP classes, and ABAP SQL reads it as an initial value ([virtual elements](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_proj_view_virtual_element.htm), [glossary](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_virtual_element_glosry.htm)).

Calculate a value in the view wherever CDS SQL can express it (section 5). Use a virtual element only for what the database cannot compute. The database cannot filter or sort on a value it does not hold, so filters on virtual elements run after the read **[verify]**. The rule is a team rule.

---

## 12 Testing

### 12.1 Test a view with the CDS test environment and data the test brings

[ABAPGuide Rule 10.8](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#108-isolate-database-access-with-the-abap-sql-and-cds-test-double-frameworks-never-use-real-data) applies to CDS as it does to ABAP SQL: the test replaces the data sources of the view with doubles and fills them itself. Real data changes, and a test that depends on it fails for reasons that have nothing to do with the view.

The CDS test environment `cl_cds_test_environment` is a test-only class (`CREATE PRIVATE FOR TESTING`). Its factory `create( i_for_entity = … )` returns `if_cds_test_environment` and creates doubles for the first-level dependencies of the entity under test. The interface offers `insert_test_data( i_data = … )`, `clear_doubles` for `setup` and `destroy` for `class_teardown`. `insert_test_data` also takes `i_parameter_values` for dependencies with parameters and `i_null_values` for null values (12.2).

The ABAP Keyword Documentation pages checked do not describe the framework. These signatures were read in the class sources in Standard ABAP and in ABAP for Cloud Development, and they are the same in both. One difference: in ABAP for Cloud Development, the documentation of `clear_doubles` says that it also clears the session variables set with `set_session_variables`.

```abap
METHOD class_setup.
  cds_environment = cl_cds_test_environment=>create(
                        i_for_entity = 'ZSM_I_CUSTOMERORDERTOTAL' ).
ENDMETHOD.

METHOD setup.
  cds_environment->clear_doubles( ).
  cds_environment->insert_test_data( i_data = test_orders ).
ENDMETHOD.

METHOD class_teardown.
  cds_environment->destroy( ).
ENDMETHOD.
```

The test class follows ABAPGuide section 10, for example Rule 10.2 for its risk level and duration. This is a team rule.

> ⚠️ **VERSION-DEPENDENT: CDS test environment.** Availability and API depend on the release. Check the ABAP Keyword Documentation of your release.

### 12.2 Test what the view decides, one case per test

The database computes joins and sums correctly. What can be wrong is the logic in the view. Write a test for each of these where the view contains them:

- every branch of a `CASE`, including `ELSE` (5.3);
- a null value from a left outer path or join (4.6, 5.4), inserted with `i_null_values`;
- a zero divisor (5.7) and an invalid date (5.5);
- the grouping: rows that must land in the same group and rows that must not (7.1);
- the filters of `WHERE` and `HAVING` at their boundaries (7.3).

One case per test and a name that states the case follow ABAPGuide Rules 10.3 and 10.4. This is a team rule.

### 12.3 Test every role with a user that has the authorization and one that has not

A role is code that decides which rows a user sees (section 8). An error in it shows up as missing data or as data that should not be visible, and neither raises an error. Test each condition of a role in both directions.

The CDS test environment switches access control **off** by default, so a test of the view's data is not influenced by roles. To test a role, switch it on for the entity under test with authorizations that the test supplies:

- `get_access_control_double( )` returns `if_cds_access_control_double`.
- Its `enable_access_control( i_access_control_data = … )` takes a container from `cl_cds_test_data=>create_access_control_data( i_role_authorizations = … )`. The container's authorizations replace the tester's own for `aspect pfcg_auth`. An empty table stands for a user without any authorization.
- After any use of `enable_access_control`, the documentation makes a call of `disable_access_control( )` in `setup` obligatory. Otherwise the test methods depend on each other's order.

These signatures were read in Standard ABAP and in ABAP for Cloud Development.

```abap
METHOD setup.
  cds_environment->clear_doubles( ).
  cds_environment->get_access_control_double( )->disable_access_control( ).
ENDMETHOD.

METHOD user_without_authorization.
  cds_environment->insert_test_data( i_data = test_orders ).
  cds_environment->get_access_control_double( )->enable_access_control(
      cl_cds_test_data=>create_access_control_data( i_role_authorizations = VALUE #( ) ) ).

  SELECT FROM zsm_c_salesorder FIELDS salesorder INTO TABLE @DATA(orders).

  cl_abap_unit_assert=>assert_initial( orders ).
ENDMETHOD.
```

`cl_osql_replace` behaves differently. When it redirects a read of a CDS entity, the entity's access conditions are still evaluated, and roles of the redirection target are ignored ([CL_OSQL_REPLACE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencl_osql_replace.htm)).

The ABAP code that checks authorizations itself follows [ABAPGuide Rule 8.17](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#817-put-authorization-checks-behind-an-interface-test-the-business-logic-with-a-double-and-the-check-with-the-abap-unit-authorization-test-environment). A test that switches access control off says why in a comment, as a privileged read does (8.7). These are team rules.

---

## 13 Comments and Formatting

### 13.1 Comment with `//`

According to the ABAP Keyword Documentation ([general syntax rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_general_syntax_rules.htm)):

- `//` starts a comment that runs to the end of the line.
- `/* ... */` encloses a comment inside a line or across several lines.
- In data definitions and access controls, `--` also starts a comment, but `//` is the recommended form. Annotation definitions and metadata extensions do not accept `--`.

Write `//` in every CDS source, also for several lines in a row. `/* ... */` is easy to leave unclosed and hides code in a review. ABAP's `"` belongs only in ABAP code, as CLAUDE.md requires for examples. These are team rules.

### 13.2 Explain why, not what, and delete instead of commenting out

ABAPGuide Rules 11.2, 11.3 and 11.6 apply to CDS sources as they do to ABAP:

- A comment explains a decision that the source cannot show, such as why a cardinality or a `#NOT_REQUIRED` was chosen (3.1, 4.3).
- Code that is no longer needed is deleted. Version management keeps it.
- Open work carries a ticket reference, not a personal ID.

```abap
// ✅ the reason, not a repetition of the code
// Archived orders (X) are left out: the archive report reads them separately.
where order_status <> abap.char'X'

// ❌ repeats the code
// select where status not X
where order_status <> abap.char'X'
```

### 13.3 Write keywords in lower case

A keyword may be written entirely in upper case, entirely in lower case, or in lower case with an upper-case first letter. Other mixtures, such as `seLect`, are syntax errors ([general syntax rules](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_general_syntax_rules.htm)). The documentation recommends none of the three.

Write keywords in lower case, as the examples of this guide do. Element aliases are CamelCase (2.2), and entity names follow 2.1, so lower-case keywords keep the names easy to spot. Note that ABAP code follows [ABAPGuide Rule 12.1](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#121-write-keywords-in-upper-case-and-identifiers-in-lower-case) instead, with upper-case keywords. This is a team rule.

### 13.4 Write one element per line, and order the element list

The ABAP Keyword Documentation sets no layout rules beyond the syntax. For the reader:

- One element per line, with the keys first, marked `key` (CLAUDE.md).
- Aliases aligned in one column, so that the list reads as a table.
- Associations listed after the fields (4.4).
- Annotations of an element on the lines directly above it.
- Lines within 120 characters, as [ABAPGuide Rule 12.5](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#125-keep-lines-within-120-characters) sets for ABAP.

These are team rules.

```abap
// ✅ keys first, aliases aligned, associations last
{
  key order_id   as SalesOrder,
      customer   as Customer,
      @Semantics.amount.currencyCode: 'Currency'
      net_amount as NetAmount,
      currency   as Currency,

      _Customer
}
```

---

## 14 Quality Gates and AI Assistance

### 14.1 Release no CDS source that fails activation, ABAP Unit or ATC

[ABAPGuide Rules 13.1 and 13.2](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#131-release-nothing-that-fails-the-syntax-check-abap-unit-or-atc-with-the-team-check-variant) apply to CDS sources too. A data definition, an access control or a service definition leaves the development system only after:

- it activates without errors, and its warnings are fixed or explained;
- the tests of section 12 pass;
- ATC with the team check variant shows no unexplained finding. ATC can check the usage type rules of 11.3.

Syntax warnings deserve the same attention as errors here. Several rules of this document rest on them: an unprotected `#CHECK` entity (3.1), a wrong cardinality (4.3), a union with an entity buffer (11.4). This is a team rule.

### 14.2 Claim activation only after it ran, and record it per generation and system

"Activated" is a claim about one run on one system, as [ABAPGuide Rule 13.5](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#135-claim-a-check-in-the-guides-only-after-it-ran-and-record-it) says for checks. For CDSGuide:

- Record the result with the language version only: "activated in Standard ABAP" or "activated in ABAP for Cloud Development". The releases of the verification systems are stated once, in the root README "Compatibility & Version Notes" table. Never record system IDs, clients or users.
- Record DDIC-based views as verified on-premise only. They are obsolete (1.1), and this guide does not verify them in ABAP for Cloud Development (1.2).
- Never claim a snippet as activated. It is not a complete source (0.4).
- Read back the active source, the generated object or the test result before recording anything. A success message is a claim, not a result ([ABAPGuide Rule 15.7](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#157-treat-a-tools-success-message-as-a-claim-read-back-the-result)).

This is a team rule.

### 14.3 Let an assistant work only in a sandbox, and review generated CDS against this checklist

An assistant connected to a system works under [ABAPGuide Rule 15.6](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#156-connect-an-assistant-only-to-your-own-sandbox-and-restrict-what-it-may-write): only your own development or sandbox systems, only local test objects with placeholder names, and no transport requests. In addition, the assistant deletes its test objects when the task is done and lists what it deleted. This last point is a team rule.

Generated CDS sources look plausible even where they are wrong. Review them for the failures below before accepting them:

| Check | Rule |
|---|---|
| View entity for new views; no new `DEFINE VIEW` | 1.1, 1.2 |
| Names by the object naming table; CamelCase aliases | 2.1, 2.2 |
| Every annotation exists; framework annotations checked in their consumer | 3.7 |
| Cardinality stated, in words, and true to the keys | 4.2, 4.3 |
| No invented released views, authorization objects or API methods | 1.7, 8.1, 12.1 |
| A role for every `#CHECK` entity; no unexplained bypass | 8.1, 8.7 |
| Release-dependent content labelled `VERSION-DEPENDENT` | CLAUDE.md, Labels |
| Activation claimed only after it ran and was read back, recorded with the language version only | 14.2 |

These are team rules, the CDS counterpart of ABAPGuide Rule 15.2.
