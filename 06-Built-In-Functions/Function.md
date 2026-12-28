# Table Functions — CDS entities implemented by AMDP

> 📝 Table functions implemented in AMDP are database-specific SQLScript and step outside declarative CDS SQL. Their client handling differs between Standard ABAP and ABAP for Cloud Development, and CDS access control does not reach into the SQLScript (see Common Mistakes). Treat a table function as a deliberate escape hatch (CDS Rule 1.4).

## What is it?

A **CDS table function** is a CDS artifact whose result set is **not** computed by declarative DDL, but by a custom **AMDP (ABAP Managed Database Procedure)** method written in SQLScript. It behaves like a regular CDS entity to consumers (can be selected from, joined, exposed via OData), but its actual logic is imperative SQLScript running inside SAP HANA.

## Why is it used?

- To implement logic that's difficult or impossible to express in plain declarative CDS (window functions such as running totals, recursive calculations, complex procedural steps, calling other HANA-native functions).
- To still get a proper CDS "shape" (typed result, associable, exposable) for logic that needs a procedural implementation.

## When should it be used?

Reach for a table function only when a view entity cannot express the needed logic (CDS Rule 1.4) — for example, a running total, which needs a window function that the element list of a view entity does not offer ([element list of view entities](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_entry_v2.htm)), or factory-calendar-based working-day calculations. Prefer plain CDS views whenever possible; table functions add implementation and maintenance complexity (SQLScript + AMDP class).

## Syntax and Example (original note)

> 📌 **PARTIAL SNIPPET** — assumes a view `ZSM_I_PriceCondition` with the price fields used below and a data element `zsm_e_factorycalendar`. `WORKDAYS_BETWEEN` is a SAP HANA function whose signature depends on the database release. The [activated example](#activated-example) below is complete.

```abap
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED

@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT

@EndUserText.label: 'Price validity in working days'

@ObjectModel.usageType: { dataClass: #TRANSACTIONAL, serviceQuality: #A, sizeCategory: #L }

define table function ZSM_TF_PriceWorkingDays
  with parameters
    @Environment.systemField: #CLIENT
    P_Client          : mandt,
    P_FactoryCalendar : zsm_e_factorycalendar

returns

{
  Client         : abap.clnt;
  DocNo          : knumv;
  DocItemNo      : kposn;
  DocItemGuid    : guid;
  PriceBeginTime : cpet_firsttimestamp;
  PriceBeginDate : datum;
  PriceEndTime   : cpet_firsttimestamp;
  PriceEndDate   : datum;
  WorkingDay     : int4;
}

implemented by method
  zcl_zsm_price_workdays=>get_data;
```

### The Implementing AMDP Class

```abap
CLASS zcl_zsm_price_workdays DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.

    CLASS-METHODS get_data FOR TABLE FUNCTION zsm_tf_priceworkingdays.
ENDCLASS.


CLASS zcl_zsm_price_workdays IMPLEMENTATION.

  METHOD get_data BY DATABASE FUNCTION FOR HDB LANGUAGE SQLSCRIPT
                  OPTIONS READ-ONLY
                  USING zsm_i_pricecondition.
    RETURN SELECT DISTINCT
      :p_client                                                                as Client,
      docno                                                                    as DocNo,
      docitemno                                                                as DocItemNo,
      docitemguid                                                              as DocItemGuid,
      pricebegintime                                                           as PriceBeginTime,
      pricebegindate                                                           as PriceBeginDate,
      priceendtime                                                             as PriceEndTime,
      priceenddate                                                             as PriceEndDate,
      workdays_between( :p_factorycalendar, pricebegindate, priceenddate ) + 1 as WorkingDay
    FROM zsm_i_pricecondition
    WHERE mandt = :p_client;
  ENDMETHOD.

ENDCLASS.
```

> ⚠️ **Corrected from the original note.** The original named the table function `zsm_f_amdp`, the class `ZSM_CL_AMDP` and the source view `zsm_i_amdp`; the names follow ABAPGuide Rule 2.6 now (`ZSM_TF_`, `zcl_zsm_`). It passed the factory calendar as a fixed ID, which is a Customizing value; the calendar is now a parameter. It read the client parameter as `p_client` without the colon that SQLScript needs for a parameter. The `SELECT` read every client of the source. ABAP SQL keeps only the current client's rows of the result anyway, so the extra rows were computed for nothing; the documentation recommends restricting the result to the required client for performance ([client handling](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_func_client_handling.htm)). The read is now restricted to `:p_client`.

> 📝 **Activation record.** The table function and the class were activated in Standard ABAP, with stand-ins for the assumed objects: a view entity `ZSM_I_PriceCondition` on a test table `zsm_t_pricecond` with the fields used above, and a data element `zsm_e_factorycalendar` on the factory calendar domain. The active sources were read back and matched. The AMDP check accepted `workdays_between` with three arguments, and it found the client column of the view entity under the name `mandt`, although the test table calls its field `client`. With an unknown column instead of `mandt`, activation failed with `invalid column name`. Nothing was read. The example was not activated in ABAP for Cloud Development, which rejects its CLNT parameter.

> 📝 This is the Standard ABAP form: a client-dependent table function with `#SESSION_VARIABLE` and a CLNT parameter annotated with `@Environment.systemField: #CLIENT`. ABAP for Cloud Development rejects the CLNT parameter; see the next section.

### Explanation

| Element | Meaning |
|---|---|
| `define table function <name> with parameters ... returns { ... }` | Declares the table function's signature — parameters in, a typed result structure out (note the **semicolon**-separated field list, unlike the comma-separated list of a regular view). |
| `implemented by method <class>=>get_data` | Points to the AMDP method providing the actual result. One method serves exactly one table function. |
| `INTERFACES if_amdp_marker_hdb` | Marks the class as an AMDP class for SAP HANA. |
| `CLASS-METHODS ... FOR TABLE FUNCTION` | The method is static and public; its parameters and its result table `result` are generated from the table function. |
| `METHOD ... BY DATABASE FUNCTION FOR HDB LANGUAGE SQLSCRIPT OPTIONS READ-ONLY USING <entity>` | The AMDP method body is written in **SQLScript**, not ABAP. `OPTIONS READ-ONLY` is mandatory for an AMDP function. `USING` lists every table, view and CDS entity that the SQLScript reads — no more and no fewer ([AMDP methods](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapmethod_by_db_proc.htm)). |
| `workdays_between(...)` | A **SAP HANA factory calendar** function — this kind of calendar-aware calculation is a classic reason to reach for a table function/AMDP instead of plain CDS. ⚠️ **Verify the signature for your SAP HANA version** before reusing this call: its argument list (factory calendar, start date, end date, and a schema argument in some versions) differs between releases. |

## Client Handling in Standard ABAP and ABAP for Cloud Development

> ⚠️ **VERSION-DEPENDENT: client handling of table functions.** The requirements differ between Standard ABAP and ABAP for Cloud Development (CDS Rule 1.4). Check the ABAP Keyword Documentation of your release.

A client-dependent table function (the default) starts its element list with a CLNT field. The two language versions pass the client differently:

| | Standard ABAP | ABAP for Cloud Development |
|---|---|---|
| Annotations | `@ClientHandling.type: #CLIENT_DEPENDENT`, `@ClientHandling.algorithm: #SESSION_VARIABLE` | the same |
| CLNT parameter | required, with `@Environment.systemField: #CLIENT` | not allowed |
| Client in the SQLScript | `:p_client` | `SESSION_CONTEXT( 'CDS_CLIENT' )` |
| Consumer view | passes `P_Client : $session.client` explicitly (CDS Rule 6.3) | passes nothing |

In Standard ABAP, the same table function without the CLNT parameter failed activation with `No annotation "@Environment.systemField: #CLIENT" for client parameter`. The ABAP for Cloud Development side is recorded in CDS Rule 1.4.

## Activated Example

A running total of pieces per document. View entities have no window function, so this is a case for a table function (CDS Rule 1.4). The example below is the ABAP for Cloud Development form.

> 📝 **Evidence for "no window function".** The element list of a view entity in the ABAP Keyword Documentation checked names no window expression ([element list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_entry_v2.htm)); ABAP SQL has one ([window expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapselect_over.htm)). The same page of the ABAP Cloud documentation could not be read for this guide. In activation tests in Standard ABAP and ABAP for Cloud Development, `sum( pieces ) over( partition by doc_id order by item_no )` in a view entity failed with `Syntax error in "over"; the following element was expected: "','"`. Check again in later releases.

```abap
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@ClientHandling.type: #CLIENT_DEPENDENT
@ClientHandling.algorithm: #SESSION_VARIABLE
@EndUserText.label: 'Running total of pieces'

define table function ZSM_TF_RunningPieces
  returns
  {
    key Client        : abap.clnt;
    key DocumentId    : abap.char(10);
    key ItemNo        : abap.numc(4);
        Pieces        : abap.int4;
        RunningPieces : abap.int4;
  }
  implemented by method
    zcl_zsm_running_pieces=>get_running_pieces;
```

```abap
CLASS zcl_zsm_running_pieces DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.

    CLASS-METHODS get_running_pieces FOR TABLE FUNCTION zsm_tf_runningpieces.
ENDCLASS.


CLASS zcl_zsm_running_pieces IMPLEMENTATION.

  METHOD get_running_pieces BY DATABASE FUNCTION FOR HDB LANGUAGE SQLSCRIPT
                            OPTIONS READ-ONLY
                            USING zsm_t_funcdemo.
    -- a window function: CDS view entities have no running total
    RETURN SELECT client,
                  doc_id  AS documentid,
                  item_no AS itemno,
                  pieces,
                  SUM( pieces ) OVER ( PARTITION BY client, doc_id
                                       ORDER BY item_no ) AS runningpieces
             FROM zsm_t_funcdemo
            WHERE client = SESSION_CONTEXT( 'CDS_CLIENT' );
  ENDMETHOD.

ENDCLASS.
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Running total of pieces'

define view entity ZSM_I_RunningPieces
  as select from ZSM_TF_RunningPieces
{
  key DocumentId,
  key ItemNo,
      Pieces,
      RunningPieces
}
where RunningPieces > abap.int4'0'
```

> 📌 **PARTIAL SNIPPET** — the Standard ABAP form differs from the sources above in three places only:

```abap
// table function: add the client parameter before RETURNS
define table function ZSM_TF_RunningPieces
  with parameters
    @Environment.systemField: #CLIENT
    P_Client : mandt
  returns

// consumer view: pass the client explicitly (CDS Rule 6.3)
  as select from ZSM_TF_RunningPieces( P_Client : $session.client )
```

```abap
" AMDP method: restrict to the client parameter
            WHERE client = :p_client;
```

> 📝 **Activation record.** The table function, the class `zcl_zsm_running_pieces` and the view entity `ZSM_I_RunningPieces` were activated in ABAP for Cloud Development in the form shown, and in Standard ABAP with the three differences above, on the test table `zsm_t_funcdemo`. The active sources were read back and matched on both systems. The table holds no data and the function was not called, so the SQLScript ran on neither system. Whether the client filter in the SQLScript is required in ABAP for Cloud Development or only good practice is open in CDS Rule 1.4.

## Consuming a Table Function from a CDS View (original note, from Query.md context)

> 📌 **PARTIAL SNIPPET** — assumes a table function `ZSM_TF_WorkingDays` with the parameters `P_Client` and `P_FactoryCalendar` and the elements shown.

```abap
define view entity ZSM_I_WorkingDays
  with parameters
    P_FactoryCalendar : zsm_e_factorycalendar
  as select from ZSM_TF_WorkingDays( P_Client          : $session.client,
                                     P_FactoryCalendar : $parameters.P_FactoryCalendar )
{
  key CalendarDate,
      FactoryCalendar,
      MonthFirstDate,
      MonthLastDate,
      WorkingDaysMonth,
      IsWorkingDay
}
where
  IsWorkingDay <> abap.int4'0'
```

Once defined, a table function is selected from **exactly like a regular CDS view**, with parameters passed the same way as a [parameterized view](../05-Filtering-and-Parameters/Parameters.md) — consumers don't need to know it's backed by AMDP/SQLScript at all. The client parameter must be passed explicitly here, because `@Environment.systemField` is ignored between CDS entities (CDS Rule 6.3).

> ⚠️ **Corrected from the original note.** The original names `ZSM_I_WORKING_DAYS` and `ZSM_F_WORKING_DAYS` follow ABAPGuide Rule 2.6 and CDS Rule 2.4 now. The original passed a fixed factory calendar ID, which is a Customizing value; the consumer now takes it as its own parameter, typed with a data element (CDS Rule 6.1). The comparison uses a typed literal (CDS Rule 5.2).

## Common Mistakes

- ❌ Reaching for a table function/AMDP as the default approach instead of trying to model the logic declaratively first — this adds SQLScript maintenance burden and database-specific code (CDS Rule 1.4).
- ❌ Forgetting `OPTIONS READ-ONLY` — the AMDP function does not activate without it.
- ❌ Listing objects in `USING` that the SQLScript does not read, or reading objects that are not listed — the list must match the code.
- ❌ Copying the client handling from a Standard ABAP example into ABAP for Cloud Development, or the other way round — the CLNT parameter is required in one and forbidden in the other.
- ❌ Reading every client in the SQLScript — ABAP SQL drops the other clients' rows afterwards, so the work is wasted; restrict the read to the caller's client. Joins inside the function must also compare the client columns, or rows of different clients are combined.
- ❌ Assuming a CDS entity's DCL role still applies inside the AMDP method. CDS access control acts only on the entities that ABAP SQL reads directly ([access control](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_access_control.htm)); the SQLScript body is not ABAP SQL, so the roles of its `USING` sources play no part. Only ABAP SQL access *to the table function itself* can be access-controlled. Any row-level restriction the data needs must therefore be enforced by a role on the table function, or coded explicitly in the SQLScript. See [09-Security/AccessControl.md](../09-Security/AccessControl.md).

> 🔐 The activated example has no role and `#NOT_REQUIRED`, because it reads test data. A table function over business data needs its own role (CDS Rule 3.1).

## Performance Considerations

- SQLScript inside AMDP runs natively in SAP HANA — for genuinely procedural/iterative logic, this can be significantly faster than trying to force the same logic through nested CDS expressions, or (much worse) pulling data into ABAP to loop over it.
- ABAP SQL access to a table function bypasses the table buffer, and the ABAP SQL engine cannot process it ([table functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_table_functions.htm)).
- Restrict the SQLScript to the needed client and rows; the result is filtered by the client after the function returns, so unrestricted reads cost time for nothing.

## SAP Best Practices

- Treat table functions as an **escape hatch** for logic that's genuinely hard to express declaratively (window functions, calendar arithmetic, recursive logic written procedurally (loops; `WITH RECURSIVE` was rejected by the AMDP SQLScript check in Standard ABAP), complex procedural steps) — not a default modeling style (CDS Rule 1.4).
- Keep the AMDP method's SQLScript logic focused and commented; say in a comment why CDS SQL is not enough.
- Mark the class `FINAL` and implement only `if_amdp_marker_hdb` plus the specific `FOR TABLE FUNCTION` methods needed — keep AMDP classes narrowly scoped. Name it `zcl_zsm_…` and the table function `ZSM_TF_…` (ABAPGuide Rule 2.6).

## Interview Notes

- **Q: What is a CDS table function, and how does it differ from a regular CDS view?**
  A: A table function is a CDS entity whose result set is computed by a custom AMDP (SQLScript) method rather than declarative DDL — used when the required logic can't reasonably be expressed as a plain view, association, or built-in function.
- **Q: What language is used to implement a table function's logic?**
  A: SQLScript, inside a static AMDP method of an ABAP class that implements `IF_AMDP_MARKER_HDB`.
- **Q: How does a client-dependent table function get the client in ABAP for Cloud Development?**
  A: Through `@ClientHandling.algorithm: #SESSION_VARIABLE`, without a CLNT parameter; the SQLScript reads `SESSION_CONTEXT( 'CDS_CLIENT' )`. Standard ABAP uses a CLNT parameter with `@Environment.systemField: #CLIENT` instead.

## Related Chapters

- [05-Filtering-and-Parameters/Parameters.md](../05-Filtering-and-Parameters/Parameters.md) — parameters, used the same way for table functions
- [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md) — aggregation and filters, which apply unchanged when the data source is a table function; the consumer example itself is in this file
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — roles, and why they do not reach into SQLScript
- [10-Examples/Class.md](../10-Examples/Class.md) — a different ABAP-side extension mechanism (virtual element exit class) for comparison
- [CDS-Cookbook AMDP/](https://github.com/serhatmercan/CDS-Cookbook/tree/master/AMDP) — nine table functions and their AMDP class as recipes to adapt
