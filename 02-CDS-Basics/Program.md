# CDS Views in ABAP Programs — reading the CDS entity

> **CDS generation:** Reading the CDS entity works the same way for both generations. Only a DDIC-based view has a generated DDIC view, and that view must not be read. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

Once a CDS view is activated, it behaves like any other DDIC entity — you can `SELECT` from it in a classic ABAP `REPORT`, class, or function module, exactly as you would from a table ([SELECT data source](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_data_source.htm)).

## Why is it used?

CDS views are meant to be **consumed**. Reading them from ABAP is the most direct way to reuse the modeling, filtering, and calculation logic that already lives in the view, instead of re-implementing joins/aggregations in ABAP.

## When should it be used?

- When a report or program needs data that a CDS view already models (joins, associations, calculated fields).
- When you want to benefit from **code push-down** — the database does the join/aggregation work, and only the final result set is transferred to the application server.

## Syntax (original note)

```abap
" Description: ABAP Program to Demonstrate the Usage of CDS Views in ABAP
REPORT zsm_r_read_cds_entity.

START-OF-SELECTION.
  " Read the CDS entity — this is the correct, supported way
  SELECT matnr FROM zsm_i_materialtemplate
    INTO TABLE @DATA(materials).

  " Parameterized CDS entity
  SELECT material, baseunit
    FROM zsm_i_materialbyunit( p_baseunit = 'ST' )
    INTO TABLE @DATA(materials_in_pieces).
```

> 📝 The original note selected `*`. The example lists the fields it uses ([ABAPGuide Rule 7.7](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#77-list-the-fields-you-need-instead-of-select-)) and names its variables by ABAPGuide Rule 2.1.

> 📝 **Activation record.** This program was activated in Standard ABAP, together with the views it reads: `ZSM_I_MaterialTemplate` from [Main.md](Main.md) and `ZSM_I_MaterialByUnit`, a view entity on the test table `zsm_t_material` with the parameter `P_BaseUnit : meins`. The active source was read back and matched. It reads a DDIC-based view, so it is verified on-premise only (CDS Rule 14.2).

### Explanation

| Line | What it does |
|---|---|
| `SELECT matnr FROM zsm_i_materialtemplate` | Reads the **CDS entity** by its name (`ZSM_I_MaterialTemplate`). Client handling is implicit: the elements of a client-dependent DDIC-based view contain no client column ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_client_handling_v1.htm)). This is the name RAP, OData and analytics tooling expect. |
| `SELECT … FROM zsm_i_materialbyunit( p_baseunit = 'ST' )` | Reads a **parameterized** CDS entity, passing input parameter values in parentheses. See [05-Filtering-and-Parameters/Parameters.md](../05-Filtering-and-Parameters/Parameters.md). |
| `@DATA(materials)` | Inline declaration — creates the internal table on the fly with the exact structure of the selected fields. |

## Three Names, One Model — and Only One Consumption API

This is a very common interview and real-world question, and the original version of these notes treated the two names as interchangeable read paths. They are not.

| What | What it is | Use it to read data? |
|---|---|---|
| **CDS entity** (`ZSM_I_MaterialTemplate`) | The CDS artifact itself — the DDL source name. Carries the full model: annotations, associations, client handling, access control. | ✅ **Yes — this is the consumption API.** |
| **Generated DDIC view** (`ZSM_SQ_MATTMPL`) | For a *classic* `define view`, `@AbapCatalog.sqlViewName` generates a DDIC view alongside the entity. It exposes the raw columns only — including the client field as an ordinary column. | ❌ **No.** |
| **CDS view entity** (`define view entity`) | Has **no** generated DDIC view at all — `@AbapCatalog.sqlViewName` does not exist for view entities, so there is nothing else to select from. | — (only the entity exists) |

> ⚠️ **Do not read the generated DDIC view from ABAP.** SAP documents access to it as **obsolete** ([obsolete CDS access](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_obsolete.htm)), and the strict mode of the ABAP SQL syntax check forbids it ([CDS in ABAP SQL, obsolete](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenabap_sql_cds_obsolete.htm)). The release of that strict mode is in the root README table ([README.md](../README.md#compatibility--version-notes)). Read only the CDS entity, because only the entity covers all properties of the model (CDS Rule 1.2).

> 🔐 **Security implication.** Implicit CDS access control (DCL) applies only when the **CDS entity** is read directly with ABAP SQL ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)). When the generated DDIC view is read, no implicit access control takes place ([SELECT data source](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_data_source.htm)). Native SQL (ADBC, `EXEC SQL`) is not ABAP SQL, so it does not evaluate the entity's DCL role either. Every row-level restriction is then silently skipped. The difference between the two names is therefore not cosmetic and not primarily about `MANDT`: one path is access-controlled and one is not (CDS Rule 8.7). See [09-Security/AccessControl.md](../09-Security/AccessControl.md).

The generated view remains visible in `SE11` and is useful for *inspecting* what was activated. Browsing it is fine; consuming it from application code is not.

## Additional Example — Filtering and Field List

```abap
REPORT zsm_r_cds_field_list.

SELECT material, materialtype, baseunit
  FROM zsm_i_material
  WHERE materialtype = 'FERT'
  INTO TABLE @DATA(materials).

IF sy-subrc = 0.
  cl_demo_output=>display( materials ).
ENDIF.
```

> 📝 The example reads the view entity `ZSM_I_Material` from [Main.md](Main.md). The template view `ZSM_I_MaterialTemplate` exposes only `matnr`, so it cannot serve a three-field list.

> 📝 **Activation record.** This program was activated in Standard ABAP. The active source was read back and matched. Programs are verified on-premise only.

Selecting only the fields you need (rather than `*`) reduces transferred data and is closer to how CDS views are consumed by frameworks such as OData (ABAPGuide Rule 7.7).

## Common Mistakes

- ❌ Selecting from the generated DDIC view instead of the CDS entity — obsolete, forbidden in the ABAP SQL strict mode, bypasses CDS access control, and drops the entity's semantics (client handling, associations, annotations). The stray `MANDT` column is the least of the problems (CDS Rule 8.7).
- ❌ Not checking `sy-subrc` after the `SELECT`.
- ❌ Selecting the entire view (`*`) when only a handful of fields are actually used (ABAPGuide Rule 7.7).

## Performance Considerations

- Filtering (`WHERE`) should be pushed as close to the CDS `SELECT` as possible rather than filtering the internal table afterward in a `LOOP` — this keeps the filter logic on the database side.
- Avoid nested `SELECT`s inside loops (`SELECT ... FOR ALL ENTRIES` is the classic mass-fetch pattern) — see [10-Examples/Class.md](../10-Examples/Class.md) for a worked example.

## SAP Best Practices

- Always read CDS views through their **CDS entity name**. The generated DDIC view is not an alternative consumption API — it is an implementation artifact of classic `define view`, and it does not exist at all for view entities (CDS Rule 1.2).
- Keep ABAP `SELECT`s thin — let the CDS view do the joining/aggregation.

## Interview Notes

- **Q: Can you use a CDS view in an ABAP SQL `SELECT` just like a table?**
  A: Yes — a CDS entity can be the data source of a `SELECT`, and it can take part in joins like any other data source ([SELECT data source](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_data_source.htm)). Abstract and custom entities are the exceptions: ABAP SQL cannot read either of them ([abstract entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_abstract_entities.htm), [custom entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_custom_entities.htm)). A custom entity has no SQL object on the database; its data comes from the ABAP class that implements its query.
- **Q: What is the difference between reading the CDS entity and reading its generated DDIC view?**
  A: The CDS entity is the consumption API — it applies client handling, associations, annotations and CDS access control. The generated DDIC view exposes raw columns (including `MANDT`), evaluates **no** DCL role, is obsolete in ABAP SQL, and is forbidden in the ABAP SQL strict mode. CDS view entities have no generated view at all.

## Related Chapters

- [Main.md](Main.md) — defining the views being consumed here
- [05-Filtering-and-Parameters/Parameters.md](../05-Filtering-and-Parameters/Parameters.md) — passing parameters into a view from ABAP
- [07-Query-and-Reporting/Report.md](../07-Query-and-Reporting/Report.md) — displaying CDS view data via ALV
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md) — the CDS rules cited in this chapter
