# Local Annotations — full worked example

> **CDS generation:** The activated example is a view entity with a metadata extension. The original catalogue below is written as a DDIC-based `define view`; its `@Semantics` pairing follows that generation. See [Classic vs Modern CDS](../02-CDS-Basics/Classic-vs-Modern.md).

## What is it?

This chapter shows local (element-level) annotations applied to complete views, demonstrating how the annotations from [Annotation-Local.md](Annotation-Local.md) come together in practice: first a small view that activates, then the original catalogue built on `vbap` (Sales Document: Item Data).

## Why is it used?

Seeing the annotations in the context of a full field list makes the intent much clearer than an isolated reference list — this is the "how do I actually use this" companion to the previous chapter.

## When should it be used?

Use the activated example as the pattern for new views: data annotations in the data definition, UI annotations in a metadata extension (CDS Rule 3.6). Use the catalogue as a lookup when you meet one of its annotations in an existing view.

## Activated Example

> **Lifecycle:** `CURRENT / RECOMMENDED`. View entities are SAP's recommended CDS views for new development (CDS Rule 1.1).

The data definition carries the annotations that describe the data: entity annotations above `define view entity`, element annotations above the element.

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sales item'
@Metadata.allowExtensions: true
@ObjectModel.usageType: {
  sizeCategory:   #M,
  serviceQuality: #C,
  dataClass:      #TRANSACTIONAL
}

define view entity ZSM_I_SalesItem
  as select from zsm_t_salesitem

  association of many to one ZSM_I_Material as _Material
    on $projection.Material = _Material.Material

{
  key sales_order as SalesOrder,
  key item_no     as ItemNo,

      @EndUserText.label: 'Material'
      @ObjectModel.foreignKey.association: '_Material'
      material    as Material,

      @Semantics.quantity.unitOfMeasure: 'Unit'
      quantity    as Quantity,
      unit        as Unit,

      @Semantics.amount.currencyCode: 'Currency'
      net_amount  as NetAmount,
      currency    as Currency,

      _Material
}
```

The metadata extension carries the UI annotations. It has the name of the entity it annotates (ABAPGuide Rule 2.6), and the entity allows it with `@Metadata.allowExtensions: true`. It uses the layer `#CORE`, because the view is our own; `#CUSTOMER` is for adjusting views we do not own (CDS Rule 9.5).

```abap
@Metadata.layer: #CORE

annotate entity ZSM_I_SalesItem with
{
  @UI.lineItem:       [{ position: 10 }]
  @UI.selectionField: [{ position: 10 }]
  SalesOrder;

  @UI.lineItem:       [{ position: 20 }]
  ItemNo;

  @UI.lineItem:       [{ position: 30 }]
  @UI.selectionField: [{ position: 20 }]
  Material;

  @UI.lineItem:       [{ position: 40 }]
  NetAmount;
}
```

| Annotation | Where | Rule |
|---|---|---|
| `@AccessControl.authorizationCheck` | Entity, with a comment for `#NOT_REQUIRED` | CDS Rule 3.1 |
| `@EndUserText.label` | Entity and element | CDS Rule 3.2 |
| `@ObjectModel.usageType` | Entity | CDS Rule 11.3 |
| `@ObjectModel.foreignKey.association` | Element, pointing to the association `_Material` | — |
| `@Semantics.amount.currencyCode` / `quantity.unitOfMeasure` | Amount and quantity elements, pointing to `Currency` and `Unit` | CDS Rule 3.5 |
| `@UI.lineItem` / `@UI.selectionField` | Metadata extension | CDS Rule 3.6 |
| `@Metadata.layer: #CORE` | Metadata extension of our own view | CDS Rule 9.5 |

> 📝 **Activation record.** The view entity and its metadata extension were activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_salesitem` (fields `sales_order`, `item_no`, `material`, `quantity` with `unit`, `net_amount` with `currency`). The association target is `ZSM_I_Material` from [02-CDS-Basics/Main.md](../02-CDS-Basics/Main.md). The active sources were read back and matched on both systems.

## Full Example (original note)

> ⚠️ **CONCEPTUAL CATALOGUE — illustrative, not a compilable single view.** This example intentionally packs *every* interesting annotation pattern into one field list to serve as a lookup catalog. In a real view, several things here would still need adjusting before activation: the view has no `@AbapCatalog.sqlViewName`, which a DDIC-based view needs; fields like `oiisocisl.lgort`/`werks` come from an alias never declared in a `FROM`; `key count(*)` is not a valid key; the `vehicle`/`_MaterialText` blocks appear without a trailing comma/alias in places; and many elements are not fields of `vbap`. Every annotation in it exists in the annotation definitions (checked against the definitions of an on-premise system). Treat each annotated **snippet** as a pattern, not the file as a whole.

```abap
// Local Annotation - Example for CDS Views
define view ZSM_I_SalesItemAnnotated
  as select from vbap

{
  key vbeln,

      // Action
    @UI.lineItem:[{
        position: 10,
        importance: #HIGH
    },
    {
        dataAction: 'onCloseDocument',
        label: 'Close Document',
        type: #FOR_ACTION
    }
    ]
    CapacityID,

      // Analytics Detail
    @AnalyticsDetails: {
        query: {
            axis: #FREE,
            display: #TEXT,
            variableSequence: 10
        }
    }
    CounterParty,

      // Analytics Detail II
    @AnalyticsDetails: {
        exceptionAggregationSteps: {
        exceptionAggregationBehavior: #AVG,
        exceptionAggregationElements:['Airline', 'FlightConnection', 'FlightDate']
        },
        query: {
            decimals: 0,
            formula: '$projection.WeightOfLuggage',
        }
      }

      // Calculate Field - I
    @ObjectModel: {
        virtualElement: true,
        virtualElementCalculatedBy: 'ABAP:ZCL_ZSM_TOTAL_ORDER'
    }
    @Semantics.quantity.unitOfMeasure : 'meins'
    cast(0 as abap.quan(13,3))                                       as TotalQuantity,

      // Calculate Field - II
    @ObjectModel: {
        virtualElement: true,
        virtualElementCalculatedBy: 'ABAP:ZCL_ZSM_TOTAL_ORDER'
    }
    @Semantics.amount.currencyCode : 'Currency'
    cast(0 as abap.curr(15,2))                                       as TotalNetAmount,

      // Consumption: Filter
    @Consumption.filter: {
        hidden: false,
        mandatory: true,
        multipleSelections: false,
        selectionType: #SINGLE
    },

      @Search.defaultSearchElement: true
      @UI.selectionField: [ { position: 10 } ]
      Budat,

      // Consumption: Value Help
    @Consumption: {
        valueHelpDefinition:[{
            entity: {
                element: 'StorageLocation',
                name: 'C_StorageLocationVH'
            }
          }]
        }
    @ObjectModel.text: { element:['Lgobe'] }
    @UI: {
        identification:[{ position: 10 }],
        lineItem:[{ position: 30 }],
        selectionField:[{ position: 20 }],
        textArrangement: #TEXT_FIRST
    }
    key oiisocisl.lgort                                              as StorageLocation,

      // Consumption: Value Help(Multi)
    @Consumption.valueHelpDefinition:[{
        entity: {
            name: 'ZSM_I_BatchByMaterialVH',
            element: 'Charg'
        },
        label: 'Batches Related to Material',
        qualifier: 'QF_Material'
    }, {
        entity: {
            name: 'ZSM_I_BatchByPlantVH',
            element: 'Charg'
        },
        label: 'Batches Related to Plant Material',
        qualifier: 'QF_PlantMaterial'
    }, {
        entity: {
            name: 'ZSM_I_BatchBySupplierVH',
            element: 'Charg'
        },
        label: 'Batches Related to Supplier',
        qualifier: 'QF_Supplier'
    }]
    Batch,

      // Currency Code: Assign
    @Semantics.amount.currencyCode: 'Currency'
    GrossAmount - NetAmount                                          as TaxAmount,

      // Currency Code: Define
    @Semantics.currencyCode: true
    TransactionCurrency                                              as Currency,

      // Data Visualization: Criticality -> Description
    @UI.lineItem.criticality: 'QuantityCriticality'
    case
        when Quantity > 100 then 'Sufficient Stock'
        when Quantity > 10 then 'Less than 100'
        else 'Less than 10' end                                      as QuantityDescription,

      // Data Visualization: Criticality -> Value
      @UI.hidden: true
      case
        when Quantity > 100 then 3
        when Quantity > 10 then 2
        else 1 end                                                   as QuantityCriticality,

      // External URL
      @UI: {
        lineItem: {
            type: #WITH_URL,
            url: 'URL'
        }
      }
      CompanyName,

      concat('https://www.example.com/search?q=', CompanyName)       as URL,

      concat('#PurchaseOrder-display?P_DOC_ID=', PurchasingDocument) as IntentURL,

    // Facet(Body -> Top Of Page)
    @UI.facet:[{
        id: 'Detail',
        label: 'Header',
        position: 10,
        type: #COLLECTION
    },
    {
        id: 'Items',
        label: 'Item',
        position: 10,
        targetElement: '_Material',
        type: #LINEITEM_REFERENCE
    }],

      // Field Group
      @UI: {
        fieldGroup:[{
            qualifier: 'WerksQualifier',
            position: 10,
            emphasized: true
        }],
        lineItem:[{ position: 20 }],
        selectionField:[{ position: 10 }],
        textArrangement: #TEXT_FIRST
      }
      @ObjectModel.text: { element:['PlantText']}
      key oiisocisl.werks                                            as Plant,

      // Field Description
      @ObjectModel.text.element:['veh_text']
      vehicle,

      // Field Description II
      @ObjectModel.text: {
          association: '_MaterialText',
          element:['Maktx']
      }

      // Hidden in OData & UI
      @Consumption.hidden: true
      posnr,

      // Measure Unit: Assign
      @Semantics.quantity.unitOfMeasure: 'MEINS'
      kwmeng,

      // Measure Unit: Define
      @Semantics.unitOfMeasure: true
      meins,

      // Rating Indicator
      @UI.dataPoint: {
        targetValue: 6,
        visualization: #RATING
      },

      @UI.lineItem: { position: 10, type: #AS_DATAPOINT }
      Rating,

      // Rating Indicator II(Bar Chart)
      @UI: {
        dataPoint: {
            criticalityCalculation: {
                deviationRangeHighValue: 10,
                deviationRangeLowValue: 000,
                improvementDirection: #TARGET,
                toleranceRangeHighValue: 1000,
                toleranceRangeLowValue: 8
              },
            title: 'Number of Plants in CC'
          },
          lineItem: {
            label: 'Total Plants in CC',
            position: 20,
            type: #AS_DATAPOINT,
            qualifier: 'Q1'
          }
      }
      key count(*)                                                   as TotalPlants,

      // Search & Value Help
      @Consumption.valueHelpDefault.binding.usage: #FILTER_AND_RESULT
      @ObjectModel.foreignKey.association: '_Plant'
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.8,
        ranking: #HIGH
      }
      @UI.lineItem.position: 20
      werks                                                          as Werks,

      // Text Field Name & Hidden in UI
      @EndUserText.label: 'Material'
      @UI.hidden: true
      matnr,

      // User Information - System(Created At || Last Changed At)
      @Semantics.systemDateTime.createdAt: true
      @Semantics.systemDateTime.lastChangedAt: true
      created_at,

      // User Information - User(Created By || Last Changed By)
      @Semantics.user.createdBy: true
      @Semantics.user.lastChangedBy: true
      created_by
}
```

> ⚠️ **Corrected from the original note.** The names follow the naming rules: the view `ZSM_I_001` is now `ZSM_I_SalesItemAnnotated`, the exit class `ZSM_CL_TOTAL_ORDER` is now `ZCL_ZSM_TOTAL_ORDER` (ABAPGuide Rule 2.6; [10-Examples/Class.md](../10-Examples/Class.md) uses the same name), and the value help views are `ZSM_I_BatchBy…VH`. The element `QuantityCrytical` is now `QuantityCriticality`. `position` takes a number in the annotation definition, so the quoted positions (`'10'`) are now numbers.

> 📝 The catalogue uses `@Semantics.currencyCode: true` and `@Semantics.unitOfMeasure: true`, which only DDIC-based views support. A view entity needs only the reference annotations, as in the activated example ([Annotation-Local.md](Annotation-Local.md)).

## Highlights Worth Calling Out

| Pattern | What it demonstrates |
|---|---|
| `@UI.lineItem: [{...}, {dataAction: ..., type: #FOR_ACTION}]` | A field can carry **multiple** `@UI.lineItem` entries — one as a normal column, another declaring a UI **action** button. |
| `virtualElement` + `virtualElementCalculatedBy` on `TotalQuantity` / `TotalNetAmount` | Two **calculated (virtual) fields**, both naming the same exit class (`ZCL_ZSM_TOTAL_ORDER`). The original class of that name in [10-Examples/Class.md](../10-Examples/Class.md) fills other fields of its own placeholder view, so it is not the implementation of these two fields; the chapter shows how such a class is built. Note the semantics pairing: the quantity field points at a unit-of-measure element, the amount field at a currency-code element. This is the older SADL form; see the lifecycle note below the table. |
| `QuantityDescription` / `QuantityCriticality` pair | The standard SAP pattern for **UI criticality**: one field holds the human-readable text, a second (usually `@UI.hidden`) holds the numeric criticality value (`1`/`2`/`3`) that `@UI.lineItem.criticality` points to. |
| `@UI.facet` with `#COLLECTION` and `#LINEITEM_REFERENCE` | Defines the object page layout: a header collection facet plus a table facet pointing at an association (`_Material`). |
| `@UI.dataPoint` + `criticalityCalculation` | Turns a plain number into a KPI/rating/progress visualization with configurable thresholds. |

> 📝 This guide shows how UI annotations are attached to CDS elements. What each `@UI` annotation does in Fiori Elements is covered in [UIGuide](https://github.com/serhatmercan/UIGuide).

> **Lifecycle:** `LEGACY / HISTORICAL REFERENCE`. The virtual fields of the catalogue use the older SADL form: `@ObjectModel.virtualElement: true` and `virtualElementCalculatedBy` on a `cast(0 …)` element of a DDIC-based view. The ABAP Keyword Documentation describes calculated fields only as `VIRTUAL` elements of projection views, with `virtualElementCalculatedBy` ([VIRTUAL](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_proj_view_virtual_element.htm)); it gives `ObjectModel.virtualElement` no meaning of its own. Existing views may still use the older form. For new views, use a projection view, as in the [activated example](../10-Examples/Class.md#activated-example) (CDS Rule 11.5).

## Common Mistakes

- ❌ Assigning two output fields the same alias (`URL` appeared twice in the original notes; the second is now `IntentURL`) — CDS requires unique element names.
- ❌ Annotating an amount field with `@Semantics.quantity.unitOfMeasure`, or a quantity field with `@Semantics.amount.currencyCode` — amounts pair with a currency-code element, quantities with a unit-of-measure element. The original notes had this reversed on the `CURR` virtual element (CDS Rule 3.5).
- ❌ Forgetting the `key` keyword on genuinely unique fields while adding it to aggregated/calculated fields that aren't actually unique per row (e.g. `count(*) as TotalPlants` marked `key` only makes sense in very specific aggregation-view designs).
- ❌ Writing UI annotations into the data definition instead of a metadata extension (CDS Rule 3.6).
- ❌ Mixing multiple unrelated `@UI` sub-annotations (`lineItem`, `facet`, `dataPoint`) on the same field without checking how Fiori Elements actually renders the combination — test in a running Fiori Elements preview, not just by reading the annotations (CDS Rule 3.7).

## Performance Considerations

- Every `virtualElement` field triggers ABAP-side computation for the rows being read — a single row, a page or the whole result set — reserve it for fields that genuinely cannot be computed in SQL (see [10-Examples/Class.md](../10-Examples/Class.md), CDS Rule 11.5).
- `@Search.fuzzinessThreshold` sets how close a match must be; a lower threshold accepts looser matches. Its effect on search cost is not documented on the pages checked — verify in your system.

## SAP Best Practices

- Build one annotated field at a time and activate/test frequently — a view this densely annotated is much easier to get right incrementally than all at once.
- Keep `@UI.lineItem` `position` values spaced (10, 20, 30…) so new columns can be inserted later without renumbering everything.
- Use SAP Fiori Elements preview (in ADT or the Fiori tools) to visually confirm the effect of `@UI.facet`, `@UI.dataPoint`, and `@UI.lineItem` combinations.

## Interview Notes

- **Q: How do you add a UI action button to a CDS-based list report column?**
  A: Add a second entry to that field's `@UI.lineItem` array with `type: #FOR_ACTION`, `dataAction`, and `label`.
- **Q: How does SAP typically model a "criticality" traffic-light indicator?**
  A: A visible text/description field annotated with `@UI.lineItem.criticality: '<OtherField>'`, pointing to a second, usually `@UI.hidden`, numeric field holding `1`/`2`/`3`.
- **Q: Where do UI annotations of a new view belong?**
  A: In a metadata extension named after the entity, which the entity allows with `@Metadata.allowExtensions: true`.

## Related Chapters

- [Annotation-Local.md](Annotation-Local.md) — the annotation reference table
- [Annotation-Global.md](Annotation-Global.md) — view-level annotations
- [10-Examples/Class.md](../10-Examples/Class.md) — the virtual element exit class
