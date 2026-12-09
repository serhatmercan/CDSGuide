# Path Expressions — attributes, filters and join types

> **CDS generation:** The examples are view entities. DDIC-based views know path expressions too, with two differences in the source. A path attribute writes the cardinality only as `1:` or `*:` ([path cardinality in DDIC-based views](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_card_v1.htm)); a test with `to one:` failed with `Cardinality specified in DDIC-based views cannot be written out`. Identical filters share one join only with `@AbapCatalog.compiler.compareFilter: true`; view entities do not allow that annotation, because they always compare filters ([view entity annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_view_entity_anno.htm), CDS Rule 11.2). See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

A **path expression** follows one or more associations, separated by periods, to an element of the last target: `_Order.OrderDate`, or across several steps `_Item._Text.material_name`. Each step can carry **attributes** in square brackets: a cardinality, a join type and a filter condition. When the view is activated, every association used in a path becomes a join ([path expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_v2.htm)).

## Why is it used?

- To read fields of related entities without writing the join: the association states the `ON` condition once, and each path reuses it (CDS Rule 4.1).
- To narrow a to-many association to the one row you need, for example the text in the logon language (CDS Rule 4.9).
- To filter or group on a field of a related entity, in `WHERE`, `HAVING` or `GROUP BY`.

## When should it be used?

Use a path expression wherever a view reads a field through an association its data source exposes. Before you write it, know three things about it: whether its result is unique, which join type it gets, and whether a left outer path can deliver null values (CDS Rules 4.5, 4.6 and 5.4). Use an explicit [join](Join.md) when the join condition is not an association that a source already exposes.

## Syntax

> 📌 **PARTIAL SNIPPET** — element list entries only; the associations `_Item` and `_Text` are assumed to be exposed by the data source and by the target of `_Item`.

```abap
// one step
_Order.OrderDate as OrderDate,

// two steps: _Text must be exposed by the target of _Item
_Item._Text.material_name as MaterialName,

// attributes on a step: cardinality, then join type, then filter
_Item[to one: ItemNo = abap.numc'000010']._Text[1: language = $session.system_language].material_name as FirstItemName
```

Every association after the first must be exposed in the element list of the target of the association before it. A path may also end in an association instead of an element, which exposes the filtered association; it then needs an alias with `AS` ([element list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_select_list_entry_v2.htm)).

## Path Attributes

The attributes of one step stand in square brackets, in the order cardinality, join type, filter ([path attributes](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_attr_v2.htm)):

| Attribute | Forms | What it does |
|---|---|---|
| Cardinality | Words: `to one:`, `to exact one:`, `to many:`, also with a source part such as `many to one:`. Numeric: `1:`, `*:` | Declares the step as unique or not unique. The words form is recommended; the numeric form states only the target cardinality ([path cardinality](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_card_v2.htm)). |
| Join type | `inner`, `left outer` | Overrides the default join type of the position ([path join type](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expr_jointype_v2.htm)). |
| Filter | `[WHERE] condition` | Becomes an extra condition of the join ([path filter](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_filter_v2.htm)). |

According to the ABAP Keyword Documentation pages linked in the table:

- **Cardinality** never stands alone: it must come with a filter. It overrides the cardinality of the association, and a to-one declaration lets a filtered path appear where a unique result is required. Nothing checks at runtime whether the filter really leaves one row.
- **Join type**: without it, a path after `FROM` becomes an inner join and a path anywhere else a left outer join. When the join type is written and a filter follows, the filter starts with `WHERE`; without a join type, `WHERE` must not be written. A join type is not allowed on the last association of a path, that is, on a path that ends in an association. Our test confirmed both cases: `_Order[inner].OrderDate` activated, an exposed `_Item[inner]` did not.
- **Filter**: the left side is a field of the target of this step. The right side is a field of that target, a literal, a parameter, a session variable, an SQL-based scalar function or a built-in function; with `LIKE` it must be a character literal. All relational operators and `NOT`, `AND`, `OR` are allowed. Path expressions and other expressions are not. A filter in the path replaces any default filter of the association (CDS Rule 4.6).

## Where a Path May Stand

| Position | Default join type | Unique result required |
|---|---|---|
| Element list | Left outer | No, unless aggregates are used (CDS Rule 4.5) |
| Operand of an aggregate function | Left outer | No |
| `WHERE` | Left outer | Yes |
| `HAVING` | Left outer | Yes |
| `WHEN` condition of a `CASE` | Left outer | Yes |
| `GROUP BY`, `CAST`, function operands | Left outer | Not stated on the pages checked |
| `FROM` | Inner | Not stated on the pages checked |

Sources: [path expressions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_v2.htm), [WHERE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_where_clause_v2.htm), [HAVING](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_having_clause_v2.htm), [CASE](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_searched_case_expr_v2.htm), [FROM](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_data_source_v2.htm).

- In `WHERE`, `HAVING`, a `WHEN` condition and `FROM`, the target of the path must not be a non-SQL CDS entity.
- "Unique" means: every association of the path is to-one, or the path declares a filtered step as to-one with `1:` or `to one:`.
- **Parameters.** A parameter can be the right side of a path filter ([parameter list](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_parameter_list_v2.htm)). If the association target has parameters, pass them after the association name, `_Assoc( p_name: value )`. The exception is an association that the element list exposes; it gets no actual parameters there.

## Examples

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

The examples read three test tables:

- `zsm_t_order`: key `order_id`, plus `customer_id`, `order_date` and `status`.
- `zsm_t_orderitem`: key `order_id` and `item_no`, plus `material` and `quantity`.
- `zsm_t_mattext`: key `material` and `language`, plus `material_name`.

Two base views expose the associations; they point at each other.

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: order'

define view entity ZSM_I_PathOrder
  as select from zsm_t_order
  association of one to many ZSM_I_PathOrderItem as _Item
    on $projection.OrderId = _Item.OrderId
{
  key order_id    as OrderId,
      customer_id as CustomerId,
      order_date  as OrderDate,
      status      as Status,
      _Item
}
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: order item'

define view entity ZSM_I_PathOrderItem
  as select from zsm_t_orderitem
  // to-one: every item belongs to exactly one order
  association of many to one ZSM_I_PathOrder as _Order
    on $projection.OrderId = _Order.OrderId
  // to-many: one text row per language
  association of many to many zsm_t_mattext as _Text
    on $projection.Material = _Text.material
{
  key order_id as OrderId,
  key item_no  as ItemNo,
      material as Material,
      quantity as Quantity,
      _Order,
      _Text
}
```

### Left outer and inner paths

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: left outer path'

define view entity ZSM_I_PathItemOuter
  as select from ZSM_I_PathOrderItem
{
  key OrderId,
  key ItemNo,
      Material,
      // left outer join: an item without an order keeps its row
      _Order.OrderDate as OrderDate,
      _Order.Status    as OrderStatus
}
```

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: inner path'

define view entity ZSM_I_PathItemInner
  as select from ZSM_I_PathOrderItem
{
  key OrderId,
  key ItemNo,
      Material,
      // inner join: an item without an order drops out
      _Order[inner].OrderDate as OrderDate
}
```

### A filtered text path

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: filtered text path'

define view entity ZSM_I_PathItemText
  as select from ZSM_I_PathOrderItem
{
  key OrderId,
  key ItemNo,
      Material,
      // the language filter leaves one text row; 1: declares that
      _Text[1: language = $session.system_language].material_name as MaterialName
}
```

The documentation recommends the words form; `_Text[to one: language = $session.system_language]` means the same (CDS Rule 4.9, [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md)).

### A path in `WHERE`

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: path in WHERE'

define view entity ZSM_I_PathItemWhere
  as select from ZSM_I_PathOrderItem
{
  key OrderId,
  key ItemNo,
      Material
}
// to-one path: allowed in WHERE
where
  _Order.Status = abap.char'O'
```

## Unique Results and To-Many Paths

A to-many path in `WHERE` does not activate. `ZSM_I_PathOrder` with `where _Item.Material = 'M-01'` failed on both test systems with the message `"TO MANY" associations (cardinality [n..*]) are not allowed here` (on-premise: `"To many" associations ...`). Narrow the step with a filter and declare it to-one:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Negative test: to-many path in WHERE'

// fixed: the filter selects one item, and 1: declares the path unique
define view entity ZSM_I_PathProbe
  as select from ZSM_I_PathOrder
{
  key OrderId
}
where
  _Item[1: ItemNo = abap.numc'000010'].Material = abap.char'M-01'
```

> ⚠️ `1:` is a promise, not a check. If the filter can match several rows, the syntax check still accepts the path, and the view repeats rows (CDS Rule 4.5).

In the element list of a view without aggregates, a to-many path is allowed. It becomes a left outer join, so each source row comes back once per target row. This is our reading of the documentation, which does not state it in one sentence (CDS Rule 4.5). Use such a path only where the repetition is intended, or in an aggregating view that folds the rows back:

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Path expressions: to-many path aggregated'

define view entity ZSM_I_PathOrderQty
  as select from ZSM_I_PathOrder
{
  key OrderId,
      // the to-many path repeats each order once per item; group by folds it back
      sum( _Item.Quantity ) as TotalQuantity
}
group by
  OrderId
```

An order without items keeps its row in this view, with a null `TotalQuantity`, because the path is a left outer join.

## Null Values from Left Outer Paths

A left outer path returns null values for the target fields when no target row matches: in `ZSM_I_PathItemOuter`, an item whose order is missing gets a null `OrderDate`. An expression with a null operand is null as well. Decide for each such element whether the consumer should see null or a replacement such as `coalesce( _Order.Status, abap.char' ' )` (CDS Rule 5.4). Use `[inner]` only when rows without a target should disappear from the view; it changes the row count, not only the values.

## Shared Joins

The associations of a view are mapped to as few joins as possible. In view entities, the filter conditions of the same association are compared semantically: paths with matching filters share one join ([path filter](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_path_expression_filter_v2.htm)). Two paths with different filters, for example one text in the logon language and one in a fixed language, need two joins. Write a filter that you repeat in several paths the same way each time (CDS Rule 11.2).

The documentation does not say whether the same association used once with `[inner]` and once without shares a join; verify it in your system if it matters.

> 📝 **Activation record.** `ZSM_I_PathOrder`, `ZSM_I_PathOrderItem`, `ZSM_I_PathItemOuter`, `ZSM_I_PathItemInner`, `ZSM_I_PathItemText`, `ZSM_I_PathItemWhere`, `ZSM_I_PathOrderQty` and the fixed `ZSM_I_PathProbe` were activated in Standard ABAP and in ABAP for Cloud Development, with the typed literals shown (CDS Rule 5.2), on the test tables `zsm_t_order`, `zsm_t_orderitem` and `zsm_t_mattext`, and passed the syntax check without messages. The two base views activated together, although their associations point at each other. The active sources were read back and matched on both systems. No read was run, so the results and the joins actually generated were not observed.

> 📝 **Negative tests.** On both systems, the to-many path `_Item.Material` in `WHERE` failed activation with the message quoted above. An exposed association with a join type, `_Item[inner] as _InnerItem`, failed the syntax check with `JOIN type cannot be specified`. In Standard ABAP, a DDIC-based view with `_Text[to one: ...]` failed the syntax check with the message quoted in the generation note; the same view with `1:` activated.

## Common Mistakes

- ❌ Using a to-many path in `WHERE`, `HAVING` or a `WHEN` condition without a to-one filter — the view does not activate.
- ❌ Writing `1:` on a filter that can match several rows — the syntax check accepts it, and the view repeats rows (CDS Rule 4.5).
- ❌ Writing a cardinality without a filter, such as `_Text[1:]` — a cardinality must come with a filter condition.
- ❌ Putting a to-many path into the element list of a non-aggregating view and then wondering why the key is no longer unique (CDS Rule 4.5).
- ❌ Ignoring the null values of a left outer path, for example in arithmetic (CDS Rule 5.4).
- ❌ Using `[inner]` to "speed up" a path — it removes rows without a target and changes the result (CDS Rule 4.6).
- ❌ Writing a join type on an exposed association (`_Item[inner] as _InnerItem`) — a join type is not allowed on the last association of a path.
- ❌ Reading a text table without a language filter — every row repeats once per language (CDS Rule 4.9).
- ❌ Writing the same filter in different ways in several paths, so that the paths cannot share a join (CDS Rule 11.2).

## Performance Considerations

- Each association step in a path costs a join; a path through three associations means three joins. Paths that share an association and an identical filter share the join (CDS Rule 11.2).
- A language or validity filter in the path restricts the rows where they enter the join, instead of after the join.
- A to-many path in the element list multiplies rows before any consumer filters them. Aggregate or filter it in the view itself (CDS Rule 4.5).

## SAP Best Practices

- Expose associations in base views and read their fields through paths in the views above, instead of writing the same join again in each view (CDS Rule 4.1).
- Know the join type of every path; write `[inner]` only when dropping rows without a target is the requirement (CDS Rule 4.6).
- Declare a filtered step as to-one only when the filter really leaves one row, typically a full key such as material plus language (CDS Rule 4.9).
- Prefer the words form of the cardinality (`to one:`) in view entities, as the documentation recommends.

## Interview Notes

- **Q: Which join type does a path expression get?**
  A: An inner join after `FROM`, a left outer join everywhere else, unless the path step states `[inner]` or `[left outer]`.
- **Q: Why does `where _Item.Material = abap.char'X'` fail when `_Item` is to-many, and how do you fix it?**
  A: `WHERE` needs a unique path result. Add a filter that selects one target row and declare the step to-one, as in `_Item[1: ItemNo = abap.numc'000010'].Material`.
- **Q: What happens to the rows when you put a to-many path into the element list?**
  A: The path becomes a left outer join, so each source row repeats once per target row. Aggregate the view, or filter the path down to one row.
- **Q: What may a path filter contain?**
  A: A field of the target on the left; on the right a field of the target, a literal, a parameter, a session variable or a function. No path expressions and no other expressions.
- **Q: When do two path expressions share one join?**
  A: When they follow the same association with semantically identical filter conditions. View entities compare the filters automatically; DDIC-based views need `@AbapCatalog.compiler.compareFilter: true`.

## Related Chapters

- [Association.md](Association.md) — declaring associations and their cardinality
- [Join.md](Join.md) — explicit joins, when no association exists
- [05-Filtering-and-Parameters/Session.md](../05-Filtering-and-Parameters/Session.md) — `$session.system_language` in text paths
- [04-CDS-Annotations/Annotation-Global.md](../04-CDS-Annotations/Annotation-Global.md) — `@AbapCatalog.compiler.compareFilter` in DDIC-based views
- [docs/CDS-Development-Rules.md](../docs/CDS-Development-Rules.md#45-use-a-to-many-path-only-where-repeated-rows-are-intended) — the rules on to-many paths, join types, text paths and shared joins (4.5, 4.6, 4.9, 11.2)
