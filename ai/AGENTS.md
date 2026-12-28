# CDS Development Rules — compact

One line per rule. Cite rules by number (CDS Rule 3.1). Apply them to new and changed CDS sources: data definitions, access controls, metadata extensions and service definitions. ABAP code follows ABAPGuide's rules.

Generated from `docs/CDS-Development-Rules.md` and the "Chapter Reference" table of `README.md` of CDSGuide (https://github.com/serhatmercan/CDSGuide) by `tools/build_compact_rules.py`; do not edit by hand. The rules document holds the binding text and the reasons, the chapters the examples. "(verify)" marks a rule with a statement that is not yet confirmed. Not covered yet: see the README Scope note.

Generations: the guide covers DDIC-based `define view` and `define view entity`; view entities are the default for new work.

Names (`zsm` stands for your namespace; full table: ABAPGuide Rule 2.6, https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#26-name-development-objects-by-the-object-naming-table): `ZSM_I_` interface view, `ZSM_C_` consumption or projection view, `ZSM_R_` restricted reuse view, `ZSM_P_` private view, `ZSM_AE_` abstract entity, `ZSM_CE_` custom entity, `ZSM_XV_` view extension, `ZSM_TF_` table function, `ZSM_SQ_` SQL view of an existing DDIC-based view, `ZSM_UI_`/`ZSM_API_` service definition, binding = definition + `_O4`/`_O2`; access control and metadata extension take the entity's name; tables `zsm_t_`, classes `zcl_zsm_`.

## 1 Generation and Object Choice
- 1.1 Write new CDS views as view entities
- 1.2 Keep `DEFINE VIEW` only in existing views
- 1.3 Choose the CDS entity kind by where the data comes from
- 1.4 Use a table function only when a view entity cannot express the logic (verify)
- 1.5 Expose new services through a service definition and a binding
- 1.6 State the CDS generation where it changes what the reader sees
- 1.7 Build on released SAP views, not on SAP tables

## 2 Naming
- 2.1 Name CDS objects by ABAPGuide Rule 2.6
- 2.2 Write element aliases in CamelCase (verify)
- 2.3 Start association names with an underscore
- 2.4 Prefix parameter names with `P_` (verify)
- 2.5 Keep the SQL view name of a DDIC-based view within 16 characters

## 3 Annotations
- 3.1 Set `@AccessControl.authorizationCheck` explicitly on every entity
- 3.2 Give every entity an `@EndUserText.label`
- 3.3 Leave the DDIC-view annotations out of view entities
- 3.4 Buffer a view entity through an entity buffer
- 3.5 Link every amount to its currency and every quantity to its unit
- 3.6 Put presentation annotations into metadata extensions
- 3.7 Use only annotations that SAP defines
- 3.8 Leave the pre-RAP transactional `@ObjectModel` annotations out of new views (verify)
- 3.9 Classify every view of a layered model with `@VDM.viewType`

## 4 Data Modelling: Associations, Joins and Path Expressions
- 4.1 Model relationships as associations; join only what every row needs
- 4.2 Always state the cardinality, and state it in words
- 4.3 Declare the cardinality that the data really has
- 4.4 Expose associations for navigation, and keep their ON fields in the element list
- 4.5 Use a to-many path only where repeated rows are intended
- 4.6 Know the join type of each path expression
- 4.7 Combine result sets with `UNION ALL` unless duplicates must go
- 4.8 Write explicit ON conditions; use `CROSS JOIN` only on purpose
- 4.9 Read texts through an association, filtered on the language

## 5 Expressions and Built-In Functions
- 5.1 Cast to a data element when the result needs meaning, to a built-in type otherwise
- 5.2 Write typed literals
- 5.3 Use `COALESCE` for a fallback value and `CASE` for a decision; give `CASE` an `ELSE`
- 5.4 Plan for null values
- 5.5 Choose the error behaviour of date functions deliberately
- 5.6 Choose the error handling of currency and unit conversion deliberately
- 5.7 Divide decimal numbers with `DIVISION` and keep zero out of every divisor (verify)

## 6 Parameters and Session Variables
- 6.1 Use a parameter for a value the caller chooses, a session variable for the caller's context
- 6.2 Fill context parameters with `@Environment.systemField` (verify)
- 6.3 Pass every parameter explicitly when a CDS entity reads a parameterized entity
- 6.4 Pick the session variable by its meaning

## 7 Aggregation and Set Operations
- 7.1 Name every aggregate, and group by every other element
- 7.2 Write `AVG` with `AS`, and keep the reference annotation on aggregated amounts and quantities
- 7.3 Filter rows in `WHERE` and groups in `HAVING`
- 7.4 Remove duplicates only on purpose: `DISTINCT`, `INTERSECT` and `EXCEPT` compare all columns

## 8 Access Control
- 8.1 Write a role for every entity that ABAP SQL reads and that holds restricted data
- 8.2 Never switch access control off for data that users may not all see
- 8.3 Tie restrictions to authorization objects with `aspect pfcg_auth`
- 8.4 Write `=` in PFCG and user conditions; ignore empty values with `BYPASS WHEN`, not with `?=`
- 8.5 Reuse conditions with `inheriting conditions from entity`, not with inherited access rules
- 8.6 Remember that access rules add up
- 8.7 Bypass access control only with a written justification, and never through the generated SQL view
- 8.8 Write conditions on elements of the protected entity

## 9 Extensions and Metadata Extensions
- 9.1 Extend a view you do not own; never copy it to change it
- 9.2 Extend a view entity with `EXTEND VIEW ENTITY`, a DDIC-based view with `EXTEND VIEW`
- 9.3 Decide in every view how it may be extended
- 9.4 Give added elements names that cannot clash
- 9.5 Write one metadata extension per entity and layer

## 10 Service Exposure
- 10.1 Expose consumption views, and only entities that belong together
- 10.2 Give every exposed entity an alias, and expose the targets of its associations
- 10.3 Choose the binding type by the consumer
- 10.4 Meet the binding's checks in the views, not in the service

## 11 Performance
- 11.1 Measure on the database before you change a view
- 11.2 Restrict data where it enters, and write the same path filter the same way
- 11.3 Declare the expected size and service quality with `@ObjectModel.usageType`
- 11.4 Buffer a view entity only when it meets every condition and is read far more often than changed
- 11.5 Keep virtual elements few, and never rely on them in ABAP SQL (verify)

## 12 Testing
- 12.1 Test a view with the CDS test environment and data the test brings
- 12.2 Test what the view decides, one case per test
- 12.3 Test every role with a user that has the authorization and one that has not

## 13 Comments and Formatting
- 13.1 Comment with `//`
- 13.2 Explain why, not what, and delete instead of commenting out
- 13.3 Write keywords in lower case
- 13.4 Write one element per line, and order the element list

## 14 Quality Gates and AI Assistance
- 14.1 Release no CDS source that fails activation, ABAP Unit or ATC
- 14.2 Claim activation only after it ran, and record it per generation and system
- 14.3 Let an assistant work only in a sandbox, and review generated CDS against this checklist

## Where to look

The chapter files for a topic. Paths are relative to the root of CDSGuide. In a project that copied this file, read them under `../CDSGuide/` when the guide is cloned next to the project, or under https://github.com/serhatmercan/CDSGuide/blob/master/.

- What CDS is, prerequisites: 01-Introduction/README.md
- First CDS view, consuming views from ABAP, classic vs modern, VDM layers: 02-CDS-Basics/Main.md, 02-CDS-Basics/Program.md, 02-CDS-Basics/Classic-vs-Modern.md, 02-CDS-Basics/VDM.md
- Associations, joins, unions and set operators, extensions: 03-Data-Modeling/Association.md, 03-Data-Modeling/Path-Expression.md, 03-Data-Modeling/Join.md, 03-Data-Modeling/Union.md, 03-Data-Modeling/Extend.md
- Global & element-level annotations, UI/OData metadata: 04-CDS-Annotations/Annotation-Global.md, 04-CDS-Annotations/Annotation-Local.md, 04-CDS-Annotations/Annotation-LocalEx.md
- Input parameters, conditions, session variables: 05-Filtering-and-Parameters/Parameters.md, 05-Filtering-and-Parameters/Condition.md, 05-Filtering-and-Parameters/Session.md
- String, math, date, time, conversion, table functions & AMDP: 06-Built-In-Functions/String.md, 06-Built-In-Functions/Math.md, 06-Built-In-Functions/Date.md, 06-Built-In-Functions/Time.md, 06-Built-In-Functions/Conversion.md, 06-Built-In-Functions/Function.md
- Aggregation, grouping, filtering, ALV reporting: 07-Query-and-Reporting/Query.md, 07-Query-and-Reporting/Report.md
- Classic auto-exposure, service definition & binding: 08-OData-and-Consumption/OData.md
- Access control (DCL), authorization checks: 09-Security/AccessControl.md
- Worked ABAP example — virtual element exit class: 10-Examples/Class.md
- ABAP Unit tests of CDS views with test doubles, role tests: 11-Testing/CDS-Test-Double.md
- ADT tips, comment syntax, transaction codes: Appendix/Tips-and-Tcodes.md
