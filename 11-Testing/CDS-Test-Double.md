# CDS Test Double — testing views with ABAP Unit

> **CDS generation:** The tests in this chapter run against view entities. The framework's own documentation lists DDIC-based views among the dependency types it can double; that was not tested here. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

The **CDS test double framework** tests a CDS entity with ABAP Unit. `cl_cds_test_environment=>create( )` takes the entity under test and replaces its data sources with **doubles**: empty copies that the test fills itself. A read of the entity under test then sees only the test's rows, and the test compares what the view returns with what it expects.

The ABAP Keyword Documentation does not describe the framework; the pages checked for it are empty. Everything in this chapter comes from the class and interface sources, read in Standard ABAP and in ABAP for Cloud Development, and from test runs on both systems (CDS Rule 12.1).

## Why is it used?

- A view holds logic: `CASE` branches, null handling, grouping, filters and access conditions. Each can be wrong without any error at activation (CDS Rule 12.2).
- Tests on real data break when the data changes, and they cannot reach rare cases such as a missing partner row. Doubles make every case reproducible ([ABAPGuide Rule 10.8](https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md#108-isolate-database-access-with-the-abap-sql-and-cds-test-double-frameworks-never-use-real-data)).
- An access control decides which rows a user sees. The framework can switch it on with authorizations the test supplies, so a role can be tested without creating users or PFCG roles (CDS Rule 12.3).

## When should it be used?

Write CDS tests for views that compute, decide or restrict: views with `CASE`, calculations, aggregates, left outer paths, `WHERE` and `HAVING` conditions, or an access control. A view that only renames fields of one source gains little from a test. Test ABAP code that reads a view with the ABAP SQL test environment instead, and the view itself with this framework (ABAPGuide Rule 10.8).

## What Is Doubled

`create( i_for_entity = … )` creates doubles for the **first-level dependencies** of the entity under test, according to the documentation in the class source. In the example below these are `ZSM_I_PathOrderItem`, the data source in `FROM`, and `ZSM_I_PathOrder`, the target of the path `_Order`. The tests filled both doubles, and the view read them.

| Part of the API | What it does, according to the source documentation |
|---|---|
| `cl_cds_test_environment=>create( i_for_entity )` | Creates the doubles of the first-level dependencies and returns `if_cds_test_environment`. The class is `CREATE PRIVATE FOR TESTING`, so only test code can use it. |
| `create( … test_associations = 'X' )` | Also creates doubles for the targets of associations that the entity defines or exposes. |
| `create( … i_dependency_list, i_select_base_dependencies )` | Hierarchy tests deeper than the first level; the documentation says not to use them for unit tests. |
| `create_for_multiple_cds( i_for_entities )` | One environment for several entities under test; no support for the special functions `CURRENCY_CONVERSION` and `UNIT_CONVERSION`. |
| `insert_test_data( i_data, i_parameter_values, i_null_values, i_client )` | Fills the double whose type matches the line type of `i_data`. |
| `clear_doubles( )` | Deletes the test data from all doubles; call it in `setup`. |
| `destroy( )` | Removes the environment; call it in `class_teardown`. |
| `get_access_control_double( )` | Returns `if_cds_access_control_double` for role tests. |
| `enable_double_redirection( )` | Lets ABAP SQL read the doubles directly. By default, a direct read of a doubled source returns the real data. |
| `set_session_variables( )` | Sets session variables for the entities under test. |

The documentation lists these dependency types: database table, DDIC view, CDS view, view entity, projection view, table function and external view. Access control is switched off by default.

The signatures declare no exceptions. The public interfaces are the same on both systems, with two differences:

- In ABAP for Cloud Development, the documentation of `clear_doubles` says that it also clears the session variables.
- `cl_cds_test_data=>create_cds_scalar_func_data( )`, for doubles of CDS scalar functions, exists only in the ABAP for Cloud Development system.

## A Complete Test Class

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

The view under test reads the order items of [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md). It combines a `CASE` with `ELSE`, a left outer path and two aggregates:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Order summary for CDS tests'

define view entity ZSM_I_OrderSummary
  as select from ZSM_I_PathOrderItem
{
  key OrderId,
      // left outer path: null when the order is missing
      _Order.OrderDate as OrderDate,
      case _Order.Status
        when abap.char'O' then abap.char'OPEN'
        when abap.char'C' then abap.char'DONE'
        else                   abap.char'NONE'
      end              as StatusText,
      sum( Quantity )  as TotalQuantity,
      count( * )       as ItemCount
}
group by
  OrderId,
  _Order.OrderDate,
  _Order.Status
```

Its access control grants the rows to users with display authorization for the table `ZSM_T_ORDER` in the authorization object `S_TABU_NAM`. The condition maps no element, so it grants all rows or none:

```abap
@EndUserText.label: 'Order summary: display authorization'
@MappingRole: true
define role ZSM_I_OrderSummary {
  grant select on ZSM_I_OrderSummary
    // display authorization for the order table, no field mapped
    where ( ) = aspect pfcg_auth( S_TABU_NAM, actvt = '03', table = 'ZSM_T_ORDER' );
}
```

The tests live in local test classes, in the test include of the global class `zcl_zsm_order_summary_test`. That class holds no productive code; it only carries the include (ABAPGuide Rule 10.2). The second local class tests a view with `EXCEPT` (see *Two Open Points Settled* below).

```abap
"! Tests of ZSM_I_OrderSummary. The CDS test environment replaces its
"! data sources ZSM_I_PathOrderItem and ZSM_I_PathOrder with doubles;
"! every test inserts the rows it reads.
CLASS ltc_order_summary DEFINITION FINAL FOR TESTING
  RISK LEVEL HARMLESS
  DURATION SHORT.

  PRIVATE SECTION.
    TYPES orders TYPE STANDARD TABLE OF zsm_i_pathorder WITH EMPTY KEY.
    TYPES items  TYPE STANDARD TABLE OF zsm_i_pathorderitem WITH EMPTY KEY.

    CLASS-DATA cds_environment TYPE REF TO if_cds_test_environment.

    CLASS-METHODS class_setup.
    CLASS-METHODS class_teardown.
    METHODS setup.

    METHODS insert_order
      IMPORTING order_id TYPE zsm_i_pathorder-orderid
                status   TYPE zsm_i_pathorder-status.
    METHODS insert_item
      IMPORTING order_id TYPE zsm_i_pathorderitem-orderid
                item_no  TYPE zsm_i_pathorderitem-itemno
                quantity TYPE zsm_i_pathorderitem-quantity.
    METHODS read_summary
      IMPORTING order_id      TYPE zsm_i_ordersummary-orderid
      RETURNING VALUE(result) TYPE zsm_i_ordersummary.

    METHODS open_order_reads_open         FOR TESTING RAISING cx_static_check.
    METHODS closed_order_reads_done       FOR TESTING RAISING cx_static_check.
    METHODS other_status_reads_none       FOR TESTING RAISING cx_static_check.
    METHODS null_status_reads_none        FOR TESTING RAISING cx_static_check.
    METHODS missing_order_gives_null_date FOR TESTING RAISING cx_static_check.
    METHODS null_date_reads_as_initial    FOR TESTING RAISING cx_static_check.
    METHODS items_of_order_form_one_group FOR TESTING RAISING cx_static_check.
    METHODS user_with_auth_sees_orders    FOR TESTING RAISING cx_static_check.
    METHODS user_without_auth_sees_none   FOR TESTING RAISING cx_static_check.
ENDCLASS.


CLASS ltc_order_summary IMPLEMENTATION.

  METHOD class_setup.
    cds_environment = cl_cds_test_environment=>create( i_for_entity = 'ZSM_I_ORDERSUMMARY' ).
  ENDMETHOD.

  METHOD class_teardown.
    cds_environment->destroy( ).
  ENDMETHOD.

  METHOD setup.
    cds_environment->clear_doubles( ).
    " the role tests switch access control on; every test starts without it
    cds_environment->get_access_control_double( )->disable_access_control( ).
  ENDMETHOD.

  METHOD insert_order.
    cds_environment->insert_test_data( i_data = VALUE orders( ( orderid = order_id
                                                                status  = status ) ) ).
  ENDMETHOD.

  METHOD insert_item.
    cds_environment->insert_test_data( i_data = VALUE items( ( orderid  = order_id
                                                               itemno   = item_no
                                                               quantity = quantity ) ) ).
  ENDMETHOD.

  METHOD read_summary.
    SELECT SINGLE FROM zsm_i_ordersummary
      FIELDS *
      WHERE orderid = @order_id
      INTO @result.
  ENDMETHOD.

  METHOD open_order_reads_open.
    insert_order( order_id = '1' status = 'O' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_equals( exp = 'OPEN' act = summary-statustext ).
  ENDMETHOD.

  METHOD closed_order_reads_done.
    insert_order( order_id = '1' status = 'C' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_equals( exp = 'DONE' act = summary-statustext ).
  ENDMETHOD.

  METHOD other_status_reads_none.
    insert_order( order_id = '1' status = 'X' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_equals( exp = 'NONE' act = summary-statustext ).
  ENDMETHOD.

  METHOD null_status_reads_none.
    " the status of the order is null in the double, not blank
    cds_environment->insert_test_data( i_data        = VALUE orders( ( orderid = '1' ) )
                                       i_null_values = VALUE #( ( `STATUS` ) ) ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_equals( exp = 'NONE' act = summary-statustext ).
  ENDMETHOD.

  METHOD missing_order_gives_null_date.
    " no order row: the left outer path finds no partner
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    SELECT COUNT(*) FROM zsm_i_ordersummary
      WHERE orderid   = '1'
        AND orderdate IS NULL
      INTO @DATA(null_rows).

    cl_abap_unit_assert=>assert_equals( exp = 1 act = null_rows ).
  ENDMETHOD.

  METHOD null_date_reads_as_initial.
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_initial( summary-orderdate ).
  ENDMETHOD.

  METHOD items_of_order_form_one_group.
    insert_order( order_id = '1' status = 'O' ).
    insert_order( order_id = '2' status = 'O' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).
    insert_item( order_id = '1' item_no = '000020' quantity = 3 ).
    insert_item( order_id = '2' item_no = '000010' quantity = 7 ).

    DATA(summary) = read_summary( '1' ).

    cl_abap_unit_assert=>assert_equals( exp = 5 act = summary-totalquantity ).
  ENDMETHOD.

  METHOD user_with_auth_sees_orders.
    insert_order( order_id = '1' status = 'O' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).
    cds_environment->get_access_control_double( )->enable_access_control(
        cl_cds_test_data=>create_access_control_data(
            i_role_authorizations = VALUE #(
                ( object         = 'S_TABU_NAM'
                  authorizations = VALUE #(
                      ( VALUE #( ( fieldname   = 'ACTVT'
                                   fieldvalues = VALUE #( ( lower_value = '03' ) ) )
                                 ( fieldname   = 'TABLE'
                                   fieldvalues = VALUE #( ( lower_value = 'ZSM_T_ORDER' ) ) ) ) ) ) ) ) ) ).

    SELECT FROM zsm_i_ordersummary FIELDS orderid INTO TABLE @DATA(visible_orders).

    cl_abap_unit_assert=>assert_equals( exp = 1 act = lines( visible_orders ) ).
  ENDMETHOD.

  METHOD user_without_auth_sees_none.
    insert_order( order_id = '1' status = 'O' ).
    insert_item( order_id = '1' item_no = '000010' quantity = 2 ).
    " an empty table stands for a user without any authorization
    cds_environment->get_access_control_double( )->enable_access_control(
        cl_cds_test_data=>create_access_control_data( i_role_authorizations = VALUE #( ) ) ).

    SELECT FROM zsm_i_ordersummary FIELDS orderid INTO TABLE @DATA(visible_orders).

    cl_abap_unit_assert=>assert_initial( visible_orders ).
  ENDMETHOD.

ENDCLASS.
```

How the class follows the rules:

- `RISK LEVEL HARMLESS` and `DURATION SHORT`: the doubles are test data, and nothing persistent changes (ABAPGuide Rule 10.2).
- One behaviour per method, named after the case: one test per `CASE` branch, including `ELSE` (ABAPGuide Rules 10.3 and 10.4, CDS Rule 12.2).
- `class_setup` creates the environment once, `setup` clears the doubles and switches access control off before every test, and `class_teardown` destroys the environment (CDS Rule 12.1).
- Every test reads only the entity under test, and only after it has inserted its own rows.

## Parameters and Null Values

`insert_test_data` has two optional parameters for special data:

- **`i_parameter_values`** — for a dependency with input parameters: the double returns the test rows only when the view calls it with these parameter values. This chapter's views have no parameters, so it was not tested.
- **`i_null_values`** — the names of elements that the double sets to null instead of the initial value. `null_status_reads_none` writes the status as null with ``VALUE #( ( `STATUS` ) )``, in capitals.

The null tests show three things, on both test systems:

- A left outer path without a partner delivers null: `orderdate IS NULL` finds the row (`missing_order_gives_null_date`).
- A `CASE` over a null operand matches no `WHEN` and takes the `ELSE` branch (`null_status_reads_none`).
- ABAP SQL places the initial value in an ABAP target when it reads a null value: the date arrives as `00000000` (`null_date_reads_as_initial`, CDS Rule 5.4).

So ABAP code cannot tell a null date from an initial one after the read. Test for null in the `WHERE` clause, as `missing_order_gives_null_date` does, or replace it with `coalesce` in the view where the difference matters.

## Session Variables

`set_session_variables( i_session_variables = … )` sets session variables for all entities under test. The table holds name/value pairs; the names come from the constants `if_cds_test_environment=>session_variable-client`, `-system_language`, `-system_date` and `-user`. A second call replaces the values of the first. Use it when a view filters on `$session.system_date` or `$session.system_language`, so that the test does not depend on the day or the logon language it runs on.

> ⚠️ In ABAP for Cloud Development, the documentation of `clear_doubles` says that it also clears the session variables; the on-premise source does not say so. Set session variables in each test, after `clear_doubles`. This chapter's views read no session variable, so `set_session_variables` was not tested.

## Role Tests

The access control double replaces the tester's own authorizations for every `aspect pfcg_auth` of the roles of the entity under test (CDS Rule 12.3):

1. `cl_cds_test_data=>create_access_control_data( i_role_authorizations = … )` builds a container. The table `role_authorizations` nests like a PFCG role: per authorization object a list of authorizations, per authorization a list of fields, per field a list of value intervals (`lower_value`, `upper_value`). An empty table stands for a user without any authorization.
2. `get_access_control_double( )->enable_access_control( container )` switches the roles on with these authorizations.
3. `setup` calls `disable_access_control( )`. The interface documentation makes this obligatory as soon as a test class enables access control; otherwise the result depends on the order of the tests.

`user_with_auth_sees_orders` and `user_without_auth_sees_none` test the role in both directions. No PFCG role, user or authorization object was created or changed for them.

> 🔐 The roles of the data sources stay off, even with access control enabled: the framework evaluates the roles of the entity under test only, as at runtime, where a view's roles do not apply to the views it reads (CDS Rule 8.1).

`S_TABU_NAM` was used because it exists in both test systems and activated in the role on both. Whether it is released for ABAP for Cloud Development was not checked beyond that; verify it for your use.

## Two Open Points Settled

The test include holds a second local class. It tests `ZSM_I_PlantsNotInStock`, an `EXCEPT` view whose first branch returns a plant once per planned material, so the first branch has duplicate rows:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Plants of planned materials not in stock'
@Metadata.ignorePropagatedAnnotations: true

// the first branch repeats a plant once per planned material
define view entity ZSM_I_PlantsNotInStock
  as select from zsm_t_matplan
{
  key plant as Plant
}

except
  select from zsm_t_matstock
{
  key plant as Plant
}
```

```abap
"! Settles CDS Rule 7.4: does EXCEPT keep duplicate rows of its first
"! branch? The first source holds two planned materials in plant P1.
CLASS ltc_plants_not_in_stock DEFINITION FINAL FOR TESTING
  RISK LEVEL HARMLESS
  DURATION SHORT.

  PRIVATE SECTION.
    TYPES plans  TYPE STANDARD TABLE OF zsm_t_matplan WITH EMPTY KEY.
    TYPES stocks TYPE STANDARD TABLE OF zsm_t_matstock WITH EMPTY KEY.

    CLASS-DATA cds_environment TYPE REF TO if_cds_test_environment.

    CLASS-METHODS class_setup.
    CLASS-METHODS class_teardown.
    METHODS setup.

    METHODS except_returns_plant_once FOR TESTING RAISING cx_static_check.
ENDCLASS.


CLASS ltc_plants_not_in_stock IMPLEMENTATION.

  METHOD class_setup.
    cds_environment = cl_cds_test_environment=>create( i_for_entity = 'ZSM_I_PLANTSNOTINSTOCK' ).
  ENDMETHOD.

  METHOD class_teardown.
    cds_environment->destroy( ).
  ENDMETHOD.

  METHOD setup.
    cds_environment->clear_doubles( ).
  ENDMETHOD.

  METHOD except_returns_plant_once.
    cds_environment->insert_test_data( i_data = VALUE plans( ( material = 'M1' plant = 'P1' )
                                                             ( material = 'M2' plant = 'P1' )
                                                             ( material = 'M3' plant = 'P2' ) ) ).
    cds_environment->insert_test_data( i_data = VALUE stocks( ( material = 'M9' plant = 'P2' ) ) ).

    SELECT FROM zsm_i_plantsnotinstock FIELDS plant INTO TABLE @DATA(plants).

    cl_abap_unit_assert=>assert_equals( exp = 1 act = lines( plants ) ).
  ENDMETHOD.

ENDCLASS.
```

- **`EXCEPT` removes duplicates.** Plant `P1` comes from two rows of the first branch and is returned once, on both test systems. The documentation's pages disagree on this point; the test settles it (CDS Rule 7.4, [03-Data-Modeling/Union.md](../03-Data-Modeling/Union.md)).
- **Null becomes initial in ABAP.** `null_date_reads_as_initial` shows it (see *Parameters and Null Values*, CDS Rule 5.4).

`ZSM_I_PlannedNotInStock` from chapter 03 could not settle the first point: its branches carry the full table key, so its first branch cannot contain duplicates.

## Limits

- **Virtual elements** are not filled by ABAP SQL, which reads them as initial values ([virtual elements](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_proj_view_virtual_element.htm), CDS Rule 11.5). A CDS test reads with ABAP SQL, so it cannot check a virtual element. Test its calculation class directly with ABAP Unit ([10-Examples/Class.md](../10-Examples/Class.md)).
- **Table functions** are on the documented list of dependency types, so a view that reads a table function gets a double for it. Whether a table function can itself be the entity under test is not stated there; it was not tested (verify in your system).
- **Direct reads of a dependency** return the real data, not the double, unless the test calls `enable_double_redirection( )`. Read only the entity under test.
- **Deeper levels** are not doubled in a unit test: `ZSM_I_PathOrderItem` is replaced, its own source `zsm_t_orderitem` is not involved. Deeper doubles need the hierarchy parameters of `create`.
- **Special functions** `CURRENCY_CONVERSION` and `UNIT_CONVERSION` are doubled by default (`disable_function_double` switches that off); `create_for_multiple_cds` does not support them. Not tested here.

## Running in ADT and ATC

- **In ADT,** run the tests from the class `zcl_zsm_order_summary_test` like any ABAP Unit test. The runs recorded below were started this way, through the ADT ABAP Unit runner.
- **Risk level and duration** are checked against the client settings: "Tests whose risk level is higher than specified in transaction SAUNIT_CLIENT_SETUP are not executed" ([CLASS … FOR TESTING](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapclass_for_testing.htm)).
- **Test methods** are declared `FOR TESTING`; `setup`, `teardown`, `class_setup` and `class_teardown` are fixture methods and may not be ([METHODS … FOR TESTING](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abapmethods_testing.htm)).
- **ATC** can run ABAP Unit tests as part of a check variant. ATC was not run for this chapter; check the variant of your system.

> 📝 **Activation record.** `ZSM_I_OrderSummary`, its access control and `ZSM_I_PlantsNotInStock` were activated in Standard ABAP and in ABAP for Cloud Development, and their active sources were read back and matched on both systems. The class `zcl_zsm_order_summary_test` with the test include shown above was activated on both systems; it uses `cl_cds_test_environment`, `cl_cds_test_data` and the access control double in ABAP for Cloud Development as well.

> 📝 **Test runs.** All ten test methods passed in Standard ABAP and in ABAP for Cloud Development. To make sure that the methods ran and were not skipped, the expectations of `except_returns_plant_once` (1 → 2) and `null_date_reads_as_initial` (initial → not initial) were reversed once on each system: both failed with actual values 1 and initial, and the other eight passed; the expectations were then restored and the run passed again.

| Test method | Standard ABAP | ABAP for Cloud Development |
|---|---|---|
| `open_order_reads_open` | passed | passed |
| `closed_order_reads_done` | passed | passed |
| `other_status_reads_none` | passed | passed |
| `null_status_reads_none` | passed | passed |
| `missing_order_gives_null_date` | passed | passed |
| `null_date_reads_as_initial` | passed | passed |
| `items_of_order_form_one_group` | passed | passed |
| `user_with_auth_sees_orders` | passed | passed |
| `user_without_auth_sees_none` | passed | passed |
| `except_returns_plant_once` | passed | passed |

## Common Mistakes

- ❌ Testing a view against real data — the test fails when the data changes, and rare cases never occur (CDS Rule 12.1).
- ❌ Forgetting `clear_doubles( )` in `setup` — rows of one test leak into the next.
- ❌ Calling `enable_access_control` without `disable_access_control( )` in `setup` — the result then depends on the order of the tests (CDS Rule 12.3).
- ❌ Reading a doubled data source directly and expecting the test rows — without `enable_double_redirection( )` the read returns real data.
- ❌ Testing only the expected `CASE` branches — the `ELSE` branch and a null operand are where views go wrong (CDS Rule 12.2).
- ❌ Expecting to see a null in an ABAP variable — it arrives as the initial value; test for null in the `WHERE` clause (CDS Rule 5.4).
- ❌ Expecting a role of a data source to restrict the test — only the roles of the entity under test are evaluated.
- ❌ Testing a role in one direction only — test a user with the authorization and one without (CDS Rule 12.3).

## Performance Considerations

- `create` builds the doubles on the database; call it once in `class_setup`, not in `setup` or in each test.
- Clear the doubles in `setup` instead of creating the environment again for each test.
- Insert only the rows a test needs. Small, explicit data also makes the test easier to read.

## SAP Best Practices

- One test class per entity under test; one test per decision of the view (CDS Rule 12.2).
- `RISK LEVEL HARMLESS` and `DURATION SHORT`; the doubles change no persistent data (ABAPGuide Rule 10.2).
- Name tests after the case they check, such as `missing_order_gives_null_date` (ABAPGuide Rule 10.4).
- Test the role of every view with an access control in both directions, with authorizations the test supplies (CDS Rule 12.3).

## Interview Notes

- **Q: Which data sources does `cl_cds_test_environment=>create` replace?**
  A: The first-level dependencies of the entity under test: the sources in `FROM` and the targets of the associations its paths use. With `test_associations = 'X'` also the targets of exposed associations.
- **Q: How do you put a null value into a test double?**
  A: Name the element in `i_null_values` of `insert_test_data`. Otherwise the double stores the initial value.
- **Q: What does ABAP receive when the view returns null?**
  A: The initial value of the target type. Test for null in the `WHERE` clause with `IS NULL`.
- **Q: How do you test an access control without creating PFCG roles?**
  A: Build authorizations with `cl_cds_test_data=>create_access_control_data` and pass them to `get_access_control_double( )->enable_access_control( )`; call `disable_access_control( )` in `setup`.
- **Q: Why can a CDS test not check a virtual element?**
  A: The test reads the view with ABAP SQL, which returns virtual elements as initial values. Test the calculation class itself.

## Related Chapters

- [03-Data-Modeling/Path-Expression.md](../03-Data-Modeling/Path-Expression.md) — the views and the left outer path used in the tests
- [03-Data-Modeling/Union.md](../03-Data-Modeling/Union.md) — `EXCEPT` and its duplicates
- [09-Security/AccessControl.md](../09-Security/AccessControl.md) — writing the roles that the role tests check
- [10-Examples/Class.md](../10-Examples/Class.md) — virtual element classes, tested outside the CDS test framework
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#12-testing) — CDS Rules 12.1 to 12.3
