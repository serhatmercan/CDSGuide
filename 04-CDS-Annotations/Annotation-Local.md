# Local (Element-Level) Annotations — quick reference

> **CDS generation:** Most element annotations work the same in both generations. The exceptions matter for currencies and units: in a view entity, `@Semantics.amount.currencyCode` is mandatory for every `abap.curr` element and `@Semantics.quantity.unitOfMeasure` for every `abap.quan` element, while `@Semantics.currencyCode` and `@Semantics.unitOfMeasure` are not supported there ([element annotations](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_f1_element_annotation.htm)). See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

**Local annotations** are attached directly above an individual **element** (field) inside the view's `{ }` field list, rather than above the whole view. They describe how *that specific field* should behave semantically, in the UI, in OData, and in analytics.

## Why is it used?

To attach metadata exactly where it belongs — on the field itself — so that a single field carries its own currency/unit reference, UI position, search behavior, criticality, etc., without extra configuration layers.

## When should it be used?

Use local annotations whenever metadata is specific to one field: currency/unit assignment, UI positioning, value help binding, hidden fields, text associations, and so on. Use [global annotations](Annotation-Global.md) when the metadata applies to the view as a whole. UI annotations go into a metadata extension rather than the data definition (CDS Rule 3.6).

## Raw Annotation List (original notes)

> ⚠️ **CONCEPTUAL CATALOGUE — raw notes, not a source that activates.** The annotations stand outside any element list, and some lines lack the commas that separate structure components. Every annotation in it exists in the annotation definitions (checked against the definitions of an on-premise system). The [activated example](Annotation-LocalEx.md#activated-example) shows element annotations in a complete view.

> ⚠️ **Preservation note:** the notes were captured from documentation/IntelliSense tooltips. In a few places of the original, the annotation value and its descriptive comment got concatenated into a single dotted path (e.g. `@Consumption.": { Hidden.in.OData.&.UI.semanticObject: ... }`); those lines are not repeated here, because that form does **not** parse as CDS syntax. The **cleaned-up equivalents** are in the reference table further down.

```abap
// Local Annotation for CDS Views
@AnalyticsDetails:

{
  exceptionAggregationSteps: {
    // Exception Aggregation Behavior: AVG || COUNT || COUNT_DISTINCT || FIRST || LAST || MAX || MIN || NHA || STD || SUM
    exceptionAggregationBehavior    : #AVG,
    // Exception Aggregation Elements: Field Name
    exceptionAggregationElements    :['NetAmount']
  }
  query: {
      axis                            : #ROWS, // Axis: COLUMNS || FREE || ROWS
      decimals                        : 2, // Decimal Places
      formula                         : 'NODIM(IntrstRtInPrcnt+0)'    // Formula
      display                         : #TEXT, // Display: KEY || KEY_TEXT || TEXT || TEXT_KEY
      variableSequence                : 10                            // Type: Integer
  }
}

@DefaultAggregation: #FORMULA                      // AVG || COUNT || COUNT_DISTINCT || FORMULA || MAX || MIN || NONE || SUM
@EndUserText.label                      : 'Material'                    // Text Field Name in OData & UI

@Semantics.amount.currencyCode: 'Currency'
@Semantics.quantity.unitOfMeasure: 'MEINS'

@Search.defaultSearchElement: true

@UI.hidden: true
```

> ⚠️ **Corrected from the original note.** `exceptionAggregationBehavior` was `#IGNORE`, which is not a value of the annotation definition; it is now `#AVG`, one of the values listed in its comment.

## Cleaned-Up Reference Table

| Annotation | Purpose |
|---|---|
| `@AnalyticsDetails.query.axis` | Placement of the field in an analytical query: `#ROWS`, `#COLUMNS`, or `#FREE` (available but not placed by default). |
| `@AnalyticsDetails.query.display` | How a coded field is displayed: `#KEY`, `#TEXT`, `#KEY_TEXT`, `#TEXT_KEY`. |
| `@AnalyticsDetails.query.formula` | A calculated formula field for analytical queries. |
| `@AnalyticsDetails.exceptionAggregationSteps.exceptionAggregationBehavior` | How to aggregate this measure when grouped by "exception" dimensions (`AVG`, `SUM`, `MAX`, `MIN`, etc.) — used for KPIs like "average delay per route," where a plain sum would be meaningless. |
| `@Consumption.filter.hidden` / `mandatory` / `multipleSelections` / `selectionType` | Controls how a field behaves as a UI filter/selection field. `selectionType` takes `#SINGLE`, `#INTERVAL`, `#RANGE` or `#HIERARCHY_NODE`. |
| `@Consumption.hidden` | Hides the field entirely from OData/UI consumption. |
| `@Consumption.valueHelpDefault.binding.usage` | Whether a value help applies to `#FILTER`, `#RESULT`, or `#FILTER_AND_RESULT`. |
| `@Consumption.valueHelpDefinition` | Points to the CDS entity/element that provides F4 value help for this field. |
| `@DefaultAggregation` | Default aggregation behavior for a measure field: `#SUM`, `#AVG`, `#MIN`, `#MAX`, `#COUNT`, `#COUNT_DISTINCT`, `#FORMULA`, `#NONE`. The annotation definitions name `@Aggregation.default` as its successor; `@DefaultAggregation` itself carries no deprecation mark. |
| `@EndUserText.label` | Field-level description shown in UI/OData metadata, at most 60 characters. |
| `@ObjectModel.foreignKey.association` | Declares which association represents this field's foreign-key relationship (used by value helps/RAP). |
| `@ObjectModel.text.association` / `.element` | Declares the text association/field providing a description for a coded value (e.g. material number → material description). |
| `@ObjectModel.readOnly` | Marks a field as non-editable in the pre-RAP transactional model. In RAP, the behavior definition declares read-only fields (CDS Rule 3.8). |
| `@ObjectModel.virtualElement` + `virtualElementCalculatedBy` | Declares a **calculated field** whose value is computed at runtime by an ABAP class — see [10-Examples/Class.md](../10-Examples/Class.md). The ABAP Keyword Documentation supports `virtualElementCalculatedBy` in projection views. The class implements `IF_SADL_EXIT_CALC_ELEMENT_READ`; the Keyword Documentation does not describe it, so its methods are documented from the interface source in [10-Examples/Class.md](../10-Examples/Class.md#the-exit-interface) (CDS Rule 11.5). |
| `@Search.defaultSearchElement` | Includes this field by default in free-text search. |
| `@Search.fuzzinessThreshold` / `ranking` | Tunes fuzzy search matching and result ranking (`#HIGH`, `#MEDIUM`, `#LOW`). |
| `@Semantics.amount.currencyCode` | Declares which field holds the currency for this amount field. Mandatory for `abap.curr` elements in a view entity (CDS Rule 3.5). |
| `@Semantics.currencyCode` | Marks *this* field as the currency-code field referenced by an amount field. **DDIC-based views only**; not supported in view entities. |
| `@Semantics.quantity.unitOfMeasure` | Declares which field holds the unit of measure for this quantity field. Mandatory for `abap.quan` elements in a view entity (CDS Rule 3.5). |
| `@Semantics.unitOfMeasure` | Marks *this* field as the unit-of-measure field. **DDIC-based views only**; not supported in view entities. |
| `@Semantics.systemDateTime.createdAt` / `lastChangedAt` | Marks system-managed timestamp fields. |
| `@Semantics.user.createdBy` / `lastChangedBy` | Marks system-managed user fields. |
| `@UI.identification` | Adds the field to the object page's general information/identification section. |
| `@UI.lineItem` | Adds the field as a column in list reports/tables, with `position`, `importance`, `label`, `type`, `criticality`. |
| `@UI.selectionField` | Exposes the field as a selection/filter field. |
| `@UI.fieldGroup` | Groups related fields together under a shared qualifier in the UI. |
| `@UI.facet` | Defines a section (facet) on an object page. |
| `@UI.dataPoint` | Renders the field as a KPI/rating/progress indicator, optionally with `criticalityCalculation`. |
| `@UI.hidden` | Hides the field from the UI (while still available via OData, unless combined with `@Consumption.hidden`). |
| `@UI.textArrangement` | Controls how a key and its text are combined for display: `#TEXT_FIRST`, `#TEXT_LAST`, `#TEXT_ONLY`, `#TEXT_SEPARATE`. |

> 📝 The `@UI` rows name the annotations CDS carries for Fiori Elements; this guide shows only how they are attached. The UI annotation vocabulary itself is covered in [UIGuide](https://github.com/serhatmercan/UIGuide).

## Common Mistakes

- ❌ Copying documentation/tooltip text directly as annotation syntax (see the preservation note above) — always verify against the ADT annotation assist (`Ctrl+Space`) before activating.
- ❌ Leaving out `@Semantics.amount.currencyCode` on a currency amount or `@Semantics.quantity.unitOfMeasure` on a quantity — in a view entity both are mandatory, and the reference must point to an element of the same view that holds the currency key or the unit (CDS Rule 3.5).
- ❌ Writing `@Semantics.currencyCode: true` or `@Semantics.unitOfMeasure: true` in a view entity — they are not supported there.
- ❌ Using `@UI.hidden` when the intent was `@Consumption.hidden` (or vice versa) — the former only affects Fiori Elements rendering, the latter removes the field from the OData payload entirely.

> ⚠️ **Corrected from the original note.** The original list said that `@Semantics.amount.currencyCode` needs the referenced field marked with `@Semantics.currencyCode: true`. That pairing belongs to DDIC-based views; in a view entity `@Semantics.currencyCode` is not supported, and the reference alone is required.

## Performance Considerations

- Local annotations are pure metadata — they do not affect the SQL generated for the view and carry no runtime cost by themselves.
- `@ObjectModel.virtualElement` fields, however, **do** have a runtime cost: they trigger an additional ABAP-side calculation (via the exit class) for every row read. See [10-Examples/Class.md](../10-Examples/Class.md) for the performance implications (CDS Rule 11.5).

## SAP Best Practices

- Annotate every amount with `@Semantics.amount.currencyCode` and every quantity with `@Semantics.quantity.unitOfMeasure` — Fiori Elements and RAP rely on the reference to render amounts and quantities correctly (CDS Rule 3.5).
- Use `@ObjectModel.text` instead of manually concatenating key + description in the SQL — it lets consuming UIs choose the text arrangement themselves.
- Keep `@UI` annotations in a metadata extension (CDS Rule 3.6).

## Interview Notes

- **Q: How does a CDS view know which field is the currency for an amount field?**
  A: Through `@Semantics.amount.currencyCode: '<Field>'` on the amount field, pointing to the element that holds the currency key. A DDIC-based view may also mark that element with `@Semantics.currencyCode: true`; a view entity does not support that annotation.
- **Q: What is `@DefaultAggregation` used for?**
  A: It tells analytical consumers how to aggregate a measure by default when no explicit aggregation is requested (e.g. `#SUM` for an amount, `#MAX` for a "last changed" date).

## Related Chapters

- [Annotation-Global.md](Annotation-Global.md) — view-level annotations
- [Annotation-LocalEx.md](Annotation-LocalEx.md) — a full worked view showing these annotations applied to real fields
- [10-Examples/Class.md](../10-Examples/Class.md) — the exit class behind `virtualElementCalculatedBy`
