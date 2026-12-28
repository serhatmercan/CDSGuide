# Worked Example — Virtual Element Exit Class

> **CDS generation:** The `virtual` keyword exists only in projection views, which are view entities. The original note reads a view of the older SADL style; the activated example below is a projection view. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

This chapter walks through a real ABAP class implementing `IF_SADL_EXIT_CALC_ELEMENT_READ` — the interface behind a CDS **virtual element** (`@ObjectModel.virtualElement: true` / `virtualElementCalculatedBy`, see [04-CDS-Annotations/Annotation-Local.md](../04-CDS-Annotations/Annotation-Local.md) and [04-CDS-Annotations/Annotation-LocalEx.md](../04-CDS-Annotations/Annotation-LocalEx.md)).

According to the ABAP Keyword Documentation, a virtual element is a read-only element of a projection view, declared with `virtual`. It is not part of the projected entity. `@ObjectModel.virtualElementCalculatedBy: 'ABAP:<CLASS>'` names the class that calculates it, in capitals and introduced by `ABAP:`. ABAP SQL reads it as an initial value; only a framework such as the RAP query engine calls the class ([VIRTUAL](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_proj_view_virtual_element.htm), [element annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_element_annotation.htm)).

## Why is it used?

Some field values genuinely **cannot** be computed with declarative CDS alone — for example, summing related delivery/invoice quantities across several documents with fallback/priority rules, or business logic too intricate for `CASE`/joins. A virtual element hands that specific field's calculation to an ABAP class, invoked by the SADL (Service Adaptation Definition Language) framework whenever the field is actually requested.

## When should it be used?

Use a virtual element exit class only when the calculation truly cannot reasonably be expressed as CDS joins/associations/built-in functions — it is significantly more expensive (per-row ABAP-side processing) and harder to maintain than declarative fields (CDS Rule 11.5). Prefer plain CDS calculated fields, and reserve this pattern for genuinely complex, multi-table aggregation logic like the one shown here.

## The Exit Interface

The interface is not part of the ABAP Keyword Documentation. Its signature, as read from `IF_SADL_EXIT_CALC_ELEMENT_READ` in both test systems:

| Method | Called | Parameters |
|---|---|---|
| `get_calculation_info` | Before the original data is read | `it_requested_calc_elements` (the virtual elements the consumer asked for), `iv_entity` (the CDS entity), exporting `et_requested_orig_elements` (the elements the calculation needs) |
| `calculate` | After the original data is read | `it_original_data` (filled at least for the requested original elements), `it_requested_calc_elements`, changing `ct_calculated_data` (one row per original row, matched by index) |

Both methods can raise `cx_sadl_exit`. The data passed to `calculate` may be a single row, a page or the whole table, according to the interface's own comments.

## Full Example (original note)

> 📌 **PARTIAL SNIPPET** — `ZSM_C_OrderDetail` stands for the order item view that holds the virtual elements; `ZSM_I_DeliveryItem`, `ZSM_I_InvoiceItem` and `ZSM_I_InvoiceItemByOrder` stand for delivery and invoice item views with the field names shown. The class does not activate without them.

```abap
CLASS zcl_zsm_total_order DEFINITION
  PUBLIC FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.


CLASS zcl_zsm_total_order IMPLEMENTATION.
  METHOD if_sadl_exit_calc_element_read~calculate.
    DATA orders TYPE STANDARD TABLE OF zsm_c_orderdetail WITH EMPTY KEY.

    orders = CORRESPONDING #( it_original_data ).

    IF orders IS INITIAL.
      RETURN.
    ENDIF.

    " Delivery Informations
    SELECT vgbel_vl,
           vgpos_vl,
           vbeln_vl,
           posnr_vl,
           lfimg_vl,
           ntgew_vl,
           volum_vl,
           lgmng_vl
      FROM zsm_i_deliveryitem
      FOR ALL ENTRIES IN @orders
      WHERE vgbel_vl = @orders-vbeln_va
        AND vgpos_vl = @orders-posnr_va
      INTO TABLE @DATA(deliveries).

    " Delivery & Invoice Informations
    IF deliveries IS NOT INITIAL.
      SELECT vbeln_vf,
             posnr_vf,
             vgbel_vf,
             vgpos_vf,
             fkimg,
             netwr_vf,
             kzwi1_vf,
             kzwi2_vf,
             kzwi3_vf,
             kzwi4_vf,
             kzwi6_vf,
             fklmg
        FROM zsm_i_invoiceitem
        FOR ALL ENTRIES IN @deliveries
        WHERE vgbel_vf = @deliveries-vbeln_vl
          AND vgpos_vf = @deliveries-posnr_vl
          AND fksto    = @space
          AND sfakn    = @space
        INTO TABLE @DATA(invoices_by_delivery).
    ENDIF.

    " Order & Invoice Informations
    SELECT vbeln_vf,
           posnr_vf,
           vgbel_vf,
           vgpos_vf,
           fkimg,
           netwr_vf,
           kzwi1_vf,
           kzwi2_vf,
           kzwi3_vf,
           kzwi4_vf,
           kzwi6_vf,
           fklmg
      FROM zsm_i_invoiceitembyorder
      FOR ALL ENTRIES IN @orders
      WHERE vgbel_vf = @orders-vbeln_va
        AND vgpos_vf = @orders-posnr_va
        AND fksto    = @space
        AND sfakn    = @space
      INTO TABLE @DATA(invoices_by_order).

    LOOP AT orders ASSIGNING FIELD-SYMBOL(<order>).
      LOOP AT deliveries INTO DATA(delivery) WHERE     vgbel_vl = <order>-vbeln_va
                                                   AND vgpos_vl = <order>-posnr_va.
        <order>-lfimg_vl += delivery-lfimg_vl.
        <order>-ntgew_vl += delivery-ntgew_vl.
        <order>-volum_vl += delivery-volum_vl.
        <order>-lgmng_vl += delivery-lgmng_vl.
      ENDLOOP.

      LOOP AT invoices_by_order INTO DATA(order_invoice) WHERE     vgbel_vf = <order>-vbeln_va
                                                               AND vgpos_vf = <order>-posnr_va.
        <order>-fkimg    += order_invoice-fkimg.
        <order>-netwr_vf += order_invoice-netwr_vf.
        <order>-kzwi1_vf += order_invoice-kzwi1_vf.
        <order>-kzwi2_vf += order_invoice-kzwi2_vf.
        <order>-kzwi3_vf += order_invoice-kzwi3_vf.
        <order>-kzwi4_vf += order_invoice-kzwi4_vf.
        <order>-kzwi6_vf += order_invoice-kzwi6_vf.
        <order>-fklmg    += order_invoice-fklmg.
      ENDLOOP.

      LOOP AT invoices_by_delivery INTO DATA(delivery_invoice) WHERE     vgbel_vf = <order>-vbeln_vl
                                                                     AND vgpos_vf = <order>-posnr_vl.
        <order>-fkimg    += delivery_invoice-fkimg.
        <order>-netwr_vf += delivery_invoice-netwr_vf.
        <order>-kzwi1_vf += delivery_invoice-kzwi1_vf.
        <order>-kzwi2_vf += delivery_invoice-kzwi2_vf.
        <order>-kzwi3_vf += delivery_invoice-kzwi3_vf.
        <order>-kzwi4_vf += delivery_invoice-kzwi4_vf.
        <order>-kzwi6_vf += delivery_invoice-kzwi6_vf.
        <order>-fklmg    += delivery_invoice-fklmg.
      ENDLOOP.

      " Pivot: map each licence type into its own set of output fields
      CASE <order>-lictp.
        WHEN 'LIC1'.
          <order>-zlicense_a_no   = <order>-license_no_va.
          <order>-zlicense_a_txt  = <order>-license_txt_va.
          <order>-zlicense_a_from = <order>-datab_va.
          <order>-zlicense_a_to   = <order>-datbi_va.
        WHEN 'LIC2'.
          <order>-zlicense_b_no   = <order>-license_no_va.
          <order>-zlicense_b_txt  = <order>-license_txt_va.
          <order>-zlicense_b_from = <order>-datab_va.
          <order>-zlicense_b_to   = <order>-datbi_va.
        WHEN 'LIC3'.
          <order>-zlicense_c_no   = <order>-license_no_va.
          <order>-zlicense_c_txt  = <order>-license_txt_va.
          <order>-zlicense_c_from = <order>-datab_va.
          <order>-zlicense_c_to   = <order>-datbi_va.
        WHEN 'LIC4'.
          <order>-zlicense_d_no   = <order>-license_no_va.
          <order>-zlicense_d_txt  = <order>-license_txt_va.
          <order>-zlicense_d_from = <order>-datab_va.
          <order>-zlicense_d_to   = <order>-datbi_va.
      ENDCASE.
    ENDLOOP.

    ct_calculated_data = CORRESPONDING #( orders ).
  ENDMETHOD.

  METHOD if_sadl_exit_calc_element_read~get_calculation_info.
    " calculate reads these elements; request them even when the consumer
    " asks only for the calculated fields
    et_requested_orig_elements = VALUE #( ( `VBELN_VA` ) ( `POSNR_VA` ) ( `VBELN_VL` ) ( `POSNR_VL` )
                                          ( `LICTP` ) ( `LICENSE_NO_VA` ) ( `LICENSE_TXT_VA` )
                                          ( `DATAB_VA` ) ( `DATBI_VA` ) ).
  ENDMETHOD.
ENDCLASS.
```

> ⚠️ **Corrected from the original note.** The class was called `zsm_cl_total_order`. It is now `zcl_zsm_total_order` (ABAPGuide Rule 2.6), the name that [04-CDS-Annotations/Annotation-LocalEx.md](../04-CDS-Annotations/Annotation-LocalEx.md) uses in `virtualElementCalculatedBy`. The data sources of one particular system are now the placeholders named above, and the licence types, Customizing values of that system, are the neutral `LIC1`–`LIC4`. The variables lose their `lt_`/`ls_`/`lfs_` prefixes (ABAPGuide Rule 2.1).

> ⚠️ **Corrected from the original note.** `get_calculation_info` was empty, although `calculate` reads the document keys and the licence fields. The framework fills `it_original_data` only for the requested original elements, so with a consumer that asks only for the totals those fields could stay empty. The method now requests them.

> ⚠️ **Corrected from the original note.** The two invoice reads selected no invoice key. `FOR ALL ENTRIES` removes duplicate rows from the result, comparing the whole row ([FOR ALL ENTRIES](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenwhere_all_entries.htm)), so two invoice items with the same reference and the same values collapsed into one, and the totals came out too low. Both reads now select `vbeln_vf` and `posnr_vf`.

## Step-by-Step Explanation

1. **`CORRESPONDING #( it_original_data )`** — the SADL framework passes in the rows currently being read (`it_original_data`); the method copies them into a strongly-typed working table (`orders`) matching the view's structure.
2. **Mass-fetch delivery data** — `SELECT ... FOR ALL ENTRIES IN @orders` retrieves all delivery rows related to the orders currently being processed, **in a single round trip** rather than one `SELECT` per order row (the classic anti-pattern of selecting inside a loop, ABAPGuide Rule 7.3).
3. **Mass-fetch invoice data — twice** — once for invoices tied to deliveries (`invoices_by_delivery`), once for invoices tied directly to the order (`invoices_by_order`), since invoices in SD can reference either a delivery or an order depending on the billing scenario.
4. **Aggregate via nested `LOOP ... WHERE`** — for each order row, the matching delivery/invoice rows are summed into running totals (`+=`). This is standard ABAP aggregation over an internal table, done once all the mass-fetches are complete.
5. **`CASE <order>-lictp`** — maps a license/certificate type code (`lictp`) to one of several sets of output fields, depending on which "slot" (`LIC1`–`LIC4`) the license data belongs in — a business-specific pivot pattern. This is exactly the kind of column-per-category reshaping that is awkward to express declaratively and reads naturally in ABAP.
6. **`CORRESPONDING #( orders )`** — the enriched working table is copied back into the framework's expected output structure (`ct_calculated_data`), one row per original row in the same order.
7. **`get_calculation_info`** — runs before the read and names the original elements that `calculate` needs.

## Activated Example

A smaller exit on the test data of [07-Query-and-Reporting/Query.md](../07-Query-and-Reporting/Query.md): the total of each sales document as text, formatted with the decimals of its currency. Formatting by currency is ABAP's job, not SQL's, so this is a value the database cannot compute (CDS Rule 11.5).

The example uses a transactional projection view (`provider contract transactional_query`). A transactional projection view must be part of a business object, so the virtual element sits in a projection on a root view entity:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document totals, root'

// root of a read-only business object: the base of the projection view
define root view entity ZSM_R_SalesDocTotals
  as select from ZSM_I_SalesDocTotals
{
  key SalesDocument,
  key Currency,
      @Semantics.amount.currencyCode: 'Currency'
      TotalAmount
}
```

```abap
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales document totals with amount text'

define root view entity ZSM_C_SalesDocTotalText
  provider contract transactional_query
  as projection on ZSM_R_SalesDocTotals
{
  key SalesDocument,
  key Currency,
      @Semantics.amount.currencyCode: 'Currency'
      TotalAmount,

      // formatted with the decimals of the currency: ABAP formatting, not SQL
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_ZSM_AMOUNT_TEXT'
      @EndUserText.label: 'Total amount as text'
      virtual TotalAmountText : abap.char(40)
}
```

```abap
CLASS zcl_zsm_amount_text DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC .

  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.



CLASS zcl_zsm_amount_text IMPLEMENTATION.
  METHOD if_sadl_exit_calc_element_read~get_calculation_info.
    " the text needs the amount and its currency, even when the consumer
    " requests only the text
    IF line_exists( it_requested_calc_elements[ table_line = `TOTALAMOUNTTEXT` ] ).
      et_requested_orig_elements = VALUE #( ( `CURRENCY` ) ( `TOTALAMOUNT` ) ).
    ENDIF.
  ENDMETHOD.

  METHOD if_sadl_exit_calc_element_read~calculate.
    DATA totals TYPE STANDARD TABLE OF zsm_c_salesdoctotaltext WITH EMPTY KEY.

    totals = CORRESPONDING #( it_original_data ).

    LOOP AT totals ASSIGNING FIELD-SYMBOL(<total>).
      <total>-totalamounttext = |{ <total>-totalamount CURRENCY = <total>-currency }|.
    ENDLOOP.

    ct_calculated_data = CORRESPONDING #( totals ).
  ENDMETHOD.
ENDCLASS.
```

The element names in `it_requested_calc_elements` and `et_requested_orig_elements` are written in capitals here; the interface does not state the case, so verify it in your system.

> 📝 **Activation record.** The root view, the projection view and the class were activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesdoc`, and passed the syntax check without messages. The active sources were read back and matched on both systems. A first version of the projection without a root view and provider contract failed with `Transactional Projection View must be part of a business object`. No read was run and no service was built on the projection, so the class was never called.

## Common Mistakes

- ❌ Selecting inside a `LOOP` instead of mass-fetching with `FOR ALL ENTRIES` first — this class correctly avoids that anti-pattern, fetching all related data up front before looping to aggregate (ABAPGuide Rule 7.3).
- ❌ Forgetting the `IF orders IS INITIAL. RETURN. ENDIF.` guard before a `FOR ALL ENTRIES` — with an empty driving table, the whole `WHERE` condition is ignored and every row is read ([FOR ALL ENTRIES](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abenwhere_all_entries.htm), ABAPGuide Rule 7.4).
- ❌ Selecting without the key of the rows you sum under `FOR ALL ENTRIES` — duplicate rows are removed, so equal rows are counted once.
- ❌ Leaving `get_calculation_info` empty when `calculate` reads elements the consumer may not request.
- ❌ Not filtering out cancelled/reversed documents (`fksto`, `sfakn`) when summing invoice amounts — this example correctly excludes them (`WHERE fksto = @space AND sfakn = @space`), which is easy to forget and leads to overstated totals.
- ❌ Expecting ABAP SQL to return the calculated value — it reads a virtual element as its initial value.

> ⚠️ **Corrected from the original note.** The note said the behaviour of an empty driving table "differs across releases/settings". The documentation states one behaviour: the whole `WHERE` condition is ignored.

## Performance Considerations

- The framework calls `calculate` for the rows it is reading — a single row, a page or the whole table — not per individual field access. The mass-fetch pattern here (bulk `SELECT`s before the aggregation loop) is therefore essential; without it, this would degenerate into per-row `SELECT`s and become a severe performance bottleneck.
- Because this logic runs in ABAP (not pushed down to the database), it is inherently slower than an equivalent CDS-native calculation — reserve virtual elements for logic that truly cannot be modeled declaratively, exactly as this multi-table, multi-fallback aggregation cannot (CDS Rule 11.5).

## SAP Best Practices

- Always mass-fetch (`FOR ALL ENTRIES`) related data before any aggregation loop inside an exit class — never issue a `SELECT` per row.
- Guard every `FOR ALL ENTRIES` with an emptiness check on the driving internal table (ABAPGuide Rule 7.4).
- Keep exit classes `FINAL`/`CREATE PUBLIC` and focused on a single calculation responsibility, as shown here.
- Implement `get_calculation_info` so that it requests every original element that `calculate` reads.

## Interview Notes

- **Q: What interface does an ABAP class implement to serve as a CDS virtual element calculation exit?**
  A: `IF_SADL_EXIT_CALC_ELEMENT_READ`, with the `CALCULATE` method producing the computed values and `GET_CALCULATION_INFO` describing what original data the calculation needs.
- **Q: Why is `FOR ALL ENTRIES` used here instead of a `SELECT` inside the aggregation loop?**
  A: To avoid one database round trip per row (a major performance anti-pattern); all related data is fetched in bulk first, then aggregated in ABAP.
- **Q: What does ABAP SQL return for a virtual element?**
  A: Its initial value. Only a framework such as the RAP query engine calls the calculation class.

## Related Chapters

- [04-CDS-Annotations/Annotation-Local.md](../04-CDS-Annotations/Annotation-Local.md) — the `virtualElement` / `virtualElementCalculatedBy` annotations that invoke this class
- [04-CDS-Annotations/Annotation-LocalEx.md](../04-CDS-Annotations/Annotation-LocalEx.md) — the catalogue view that names `zcl_zsm_total_order` in `virtualElementCalculatedBy` for its fields `TotalQuantity` and `TotalNetAmount`; the original class above fills the delivery and invoice fields of its own placeholder view instead, so the two notes do not form one working pair
- [06-Built-In-Functions/Function.md](../06-Built-In-Functions/Function.md) — AMDP/table functions, a different way to push complex logic closer to the data
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#115-keep-virtual-elements-few-and-never-rely-on-them-in-abap-sql) — when a virtual element is the right tool
