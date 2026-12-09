# Reporting — Displaying CDS Data via ALV

## What is it?

Once a CDS view is activated, it can be displayed directly via **ALV (SAP List Viewer)** using `CL_SALV_GUI_TABLE_IDA`, which is purpose-built to render CDS views without manually fetching data into an internal table first.

## Why is it used?

- Quick, ready-made tabular display (sorting, filtering, export, layout variants) for a CDS view — ideal for ad hoc reports, quick data checks, or lightweight custom reports.
- Avoids manually building a field catalog for the classic ALV APIs (`REUSE_ALV_GRID_DISPLAY`/`CL_GUI_ALV_GRID`) — the "IDA" (Integrated Data Access) variant reads the CDS view's own metadata (labels, key fields) automatically.

## When should it be used?

Use `CL_SALV_GUI_TABLE_IDA` for straightforward, read-only, ALV-style display reports built directly on top of a CDS view. For OData/Fiori consumption, see [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) instead — ALV is for classic SAP GUI reporting.

> **Lifecycle:** `CLASSIC BUT STILL RELEVANT`. ALV with IDA is SAP GUI reporting in Standard ABAP. ABAP for Cloud Development has no executable programs and no SAP GUI, so there the CDS model reaches the user through a service ([08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md)).

> 📝 This chapter covers only the CDS side. ALV itself, with its other APIs, is explained in ABAPGuide's [ALV chapter](https://github.com/serhatmercan/ABAPGuide/blob/master/13-ALV/README.md).

## Example (original note)

```abap
REPORT zsm_r_cds_alv.

CLASS lcl_alv DEFINITION CREATE PRIVATE.
  PUBLIC SECTION.
    CLASS-METHODS create_alv
      RETURNING VALUE(result) TYPE REF TO lcl_alv.

    METHODS run_alv.
ENDCLASS.


CLASS lcl_alv IMPLEMENTATION.
  METHOD create_alv.
    result = NEW lcl_alv( ).
  ENDMETHOD.

  METHOD run_alv.
    TRY.
        cl_salv_gui_table_ida=>create_for_cds_view( 'ZSM_I_SALESDOCITEM' )->fullscreen( )->display( ).
      CATCH cx_root INTO DATA(error). " TODO: variable is assigned but never used (ABAP cleaner)
    ENDTRY.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  lcl_alv=>create_alv( )->run_alv( ).
```

> ⚠️ **Corrected from the original note.** The report was called `zsm_cds_alv`, displayed `ZSM_I_001` and named its variables `ro_result` and `lx_msg`. It is now `zsm_r_cds_alv` (ABAPGuide Rule 2.6), displays `ZSM_I_SalesDocItem` from [Query.md](Query.md), and the variables follow ABAPGuide Rule 2.1. The `cx_root` catch stays, because this note shows what not to do; the improved example below replaces it.

### Explanation

| Element | Meaning |
|---|---|
| `cl_salv_gui_table_ida=>create_for_cds_view( 'ZSM_I_SALESDOCITEM' )` | Factory method creating an ALV instance directly bound to the named CDS view — pass the **CDS entity name**, not the SQL view name (see [02-CDS-Basics/Program.md](../02-CDS-Basics/Program.md)). |
| `->fullscreen( )` | Configures the ALV to display in a full-screen container. |
| `->display( )` | Triggers the actual rendering/display. |
| `CATCH cx_root INTO DATA(error)` | Catches any exception raised during ALV creation/display, programming errors included. |

> 📝 The `TODO` comment flags that `error` is assigned but never used — this is exactly the kind of warning ABAP's static checks (Code Inspector / ABAP cleaner / ATC) raise. In production code, either actually use the caught exception (e.g. log its `get_text( )`, or re-raise a more specific exception) or catch without a variable (`CATCH cx_root.`) if truly nothing needs to be done with it.

## Improved Example — Handling the Exception Properly

```abap
REPORT zsm_r_cds_alv.

CLASS lcl_alv DEFINITION CREATE PRIVATE.
  PUBLIC SECTION.
    CLASS-METHODS create_alv
      RETURNING VALUE(result) TYPE REF TO lcl_alv.

    METHODS run_alv.
ENDCLASS.

CLASS lcl_alv IMPLEMENTATION.
  METHOD create_alv.
    result = NEW lcl_alv( ).
  ENDMETHOD.

  METHOD run_alv.
    TRY.
        cl_salv_gui_table_ida=>create_for_cds_view( 'ZSM_I_SALESDOCITEM' )->fullscreen( )->display( ).
      CATCH cx_salv_db_connection
            cx_salv_ida_contract_violation
            cx_salv_function_not_supported INTO DATA(error).
        MESSAGE error->get_text( ) TYPE 'E'.
    ENDTRY.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  lcl_alv=>create_alv( )->run_alv( ).
```

The `CATCH` lists the exceptions that `create_for_cds_view` declares in its signature, instead of `cx_root` ([ABAPGuide Rule 6.6](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#66-catch-specific-exceptions)). `cx_salv_db_table_not_supported` is not listed separately, because it inherits from `cx_salv_ida_contract_violation`. The signature and the hierarchy were read from the class in the test system; check them in your release.

> ⚠️ **Corrected from the original note.** The earlier improved example still caught `cx_root`, which also turns programming errors into a message. It also kept the old names `zsm_cds_alv`, `ZSM_I_001`, `ro_result` and `lx_error`.

> 📝 **Activation record.** This report was activated in Standard ABAP, reading the DDIC-based view `ZSM_I_SalesDocItem`. The active source was read back and matched. It was not run. As an SAP GUI program, it is verified on-premise only.

## Common Mistakes

- ❌ Passing the SQL view name instead of the CDS entity/DDL name to `create_for_cds_view()`.
- ❌ Catching an exception into a variable and never using it — flagged by ABAP cleaner/ATC; either use it or omit the `INTO` entirely.
- ❌ Catching `cx_root` around the ALV call, which hides programming errors too; catch the exceptions the factory declares (ABAPGuide Rule 6.6).
- ❌ Using `CL_SALV_GUI_TABLE_IDA` for very large data sets without considering paging/filtering — IDA is optimized for large data but should still be paired with sensible selection screens/filters for usability.

## Performance Considerations

- `CL_SALV_GUI_TABLE_IDA` reads data directly through **Integrated Data Access**, pushing filtering/sorting/paging down to the database as the user interacts with the ALV — this is generally far more efficient for large CDS-backed data sets than fetching everything into an internal table first and displaying with classic ALV.

## SAP Best Practices

- Prefer `CL_SALV_GUI_TABLE_IDA` over manually selecting into an internal table and using classic ALV APIs when the data source is a CDS view — it's less code and benefits from IDA's push-down behavior.
- Wrap the ALV creation in a local class (as in the original example) to keep `START-OF-SELECTION` minimal and testable.
- Always handle exceptions meaningfully rather than silently swallowing them, and catch specific classes (ABAPGuide Rule 6.6).

## Interview Notes

- **Q: What is `CL_SALV_GUI_TABLE_IDA` and when would you use it?**
  A: An ALV class built specifically for displaying CDS views via Integrated Data Access, pushing filtering/sorting down to the database; use it for straightforward CDS-view-backed ALV reports.
- **Q: Why is it a problem to catch an exception into a variable you never use?**
  A: It hides potentially useful error information from the user/log and is flagged by static code checks as dead code — either use the exception object (e.g. display its message) or omit the `INTO` clause.

## Related Chapters

- [02-CDS-Basics/Program.md](../02-CDS-Basics/Program.md) — reading CDS views from ABAP directly
- [Query.md](Query.md) — shaping the data that ends up displayed here
- [08-OData-and-Consumption/OData.md](../08-OData-and-Consumption/OData.md) — the web/Fiori-facing alternative to classic ALV reporting
- [ABAPGuide 13-ALV](https://github.com/serhatmercan/ABAPGuide/blob/master/13-ALV/README.md) — the ALV APIs on the ABAP side
