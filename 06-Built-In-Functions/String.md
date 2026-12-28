# String Functions — concatenation, padding, search and substrings

## What is it?

CDS provides a set of built-in **string functions** for concatenation, trimming, padding, case conversion, searching, and substring extraction — evaluated directly in the database.

## Why is it used?

To manipulate text fields (formatting, combining, searching) without transferring rows to the application server first.

## When should it be used?

Use CDS string functions whenever the transformation can be expressed declaratively in the view — reserve ABAP-side string handling for logic that's genuinely program-specific or too complex for SQL.

## Examples (original notes, with output annotated)

> 📌 **PARTIAL SNIPPET** — element list entries only; they assume two CHAR fields `Text1` and `Text2`. The [activated example](#activated-example) below is complete.

```abap
// String Functions in CDS
// Assume: Text1 = 'Example'  (7 characters)
//         Text2 = 'Sample'   (6 characters)

// Concat: Concatenate Strings
concat(Text1, Text2)                          // => ExampleSample

// Concat w/ Separator: Add Separator Between Strings
concat(concat(Text1, abap.char','), Text2)    // => Example,Sample

// Concat w/ Space: Add Space Between Strings
concat_with_space(Text1, Text2, 1) // => Example Sample     | 1 Character Space
concat_with_space(Text1, Text2, 3) // => Example   Sample   | 3 Character Space

// Left & Right: Get Left & Right Part of String
left(Text1, 2)   // => Ex
right(Text1, 2)  // => le

// Lpad & Rpad: Pad to a Total Length With a Character
lpad(Text1, 10, abap.char'0') // => 000Example  | padded from 7 to 10 characters
rpad(Text2, 10, abap.char'0') // => Sample0000  | padded from 6 to 10 characters

// Lower & Upper: Convert to Lower & Upper Case
lower(Text2) // => sample
upper(Text1) // => EXAMPLE

// Instr: Find Position of Character
instr(Text1, abap.char'a')   // => 3
instr(Text1, abap.char'z')   // => 0
instr(Text2, abap.char'mp')  // => 3

// Length: Find Length of String
length(Text1) // => 7

// Ltrim & Rtrim: Delete Left & Right Matched Character
ltrim(Text1, abap.char'E') // => xample
rtrim(Text2, abap.char'e') // => Sampl

// Replace: Replace Character in String
replace(Text1, abap.char'a', abap.char'o')                 // => Exomple
replace(Text1, abap.char'Example', abap.char'SampleText')  // => SampleText

// Substring: Get Substring of String
substring(Text1, 2, 3) // => xam
```

> 📝 **`concat()` takes exactly two arguments.** The original note wrote the separator example as `concat(concat(Text1, ',', Text2))` — an inner call with three arguments, which does not compile. The corrected form above nests the calls: `concat(concat(Text1, ','), Text2)`, i.e. first append the separator to `Text1`, then append `Text2` to that result. Unlike ABAP's `CONCATENATE ... SEPARATED BY`, CDS `concat()` is strictly binary and must be nested for more than two parts; use `concat_with_space` when the separator is a space.

> ⚠️ **Corrected from the original note.** The case functions are called `lower` and `upper`, not `lowercase` and `uppercase` ([character functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_character_v2.htm)). The literals are typed now (CDS Rule 5.2). The note also contained a join on the foreign trade table `/sapsll/maritc`, which is an SAP table rather than a released view (CDS Rule 1.7); it is replaced by the example [below](#real-business-example--matching-on-a-code-prefix).

## Function Reference

According to the ABAP Keyword Documentation ([character functions](https://help.sap.com/doc/abapdocu_758_index_htm/7.58/en-US/abencds_sql_functions_character_v2.htm)), the arguments may have the types CHAR, CLNT, LANG, NUMC, CUKY, UNIT, DATS, TIMS and SSTRING. All functions except `lpad` and `rpad` remove the trailing blanks of their arguments and of the result.

| Function | Arguments | Purpose |
|---|---|---|
| `concat(a, b)` | 2 | Concatenates two strings; trailing blanks of `a` are lost, so `concat(a, ' ')` adds nothing. Result at most 1333 characters. |
| `concat_with_space(a, b, n)` | 3; `n` a positive numeric literal | Concatenates `a` and `b` with `n` blanks in between. |
| `left(str, n)` / `right(str, n)` | 2; `n` an INT1/INT2/INT4 operand, positive, not longer than `str` | First/last `n` characters. `n` may be a literal, a field, a parameter or an expression. |
| `lpad(str, len, src)` / `rpad(str, len, src)` | 3; `len` a positive numeric literal up to 1333, `src` a character literal | Pads `str` on the left/right with `src` up to `len` characters. If `str` is longer than `len`, the result is cut on the right. |
| `lower(str)` / `upper(str)` | 1; not NUMC, DATS or TIMS | Case conversion. |
| `instr(str, sub)` | 2; `sub` a non-empty character literal | Position of the first occurrence of `sub`, case-sensitive; `0` if not found. |
| `length(str)` | 1 | Number of characters, without trailing blanks. Result INT4. |
| `ltrim(str, char)` / `rtrim(str, char)` | 2; `char` a character literal of length 1 | Removes leading/trailing occurrences of `char`, and trailing blanks. |
| `replace(str, from, to)` | 3 | Replaces all occurrences of `from` with `to`, case-sensitive. |
| `replace_regexpr(pcre => …, value => …, with => …, result_length => …)` | named parameters | Replaces matches of a regular expression. Further optional parameters control occurrence and case. |
| `substring(str, pos, len)` | 3; `pos` and `len` INT1/INT2/INT4 operands | Extracts `len` characters from position `pos`; the documentation's examples count from 1. |

## Real Business Example — Matching on a Code Prefix

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Commodity code by chapter'

define view entity ZSM_I_CommodityChapter
  as select from zsm_t_matcomcode as Code

    // a prefix match is many-to-many: only both keys together identify a row,
    // and only an inner join keeps every key element filled
    inner join zsm_t_funcdemo as Demo
      on Demo.category = left( Code.commodity_code, 4 )

{
  key Code.material       as Material,
  key Code.valid_to       as ValidTo,
  key Demo.doc_id         as DocumentId,
  key Demo.item_no        as ItemNo,
      Code.commodity_code as CommodityCode
}
```

Here `left()` truncates a longer commodity code down to its first four characters so it can be compared against a shorter category field — the same pattern as the original note, where code lengths differed between two systems.

The view is an inner join on purpose. One commodity code can match several rows with the same category, and one category several codes, so neither table's key alone identifies a row of the result; only all four key elements together do. With an outer join, `DocumentId` and `ItemNo` would be null for codes without a match, so the key would be incomplete. The original note used a left outer join; where unmatched codes must appear, expose the fields of the joined table as non-key elements and accept that the key no longer identifies one row (see the teaching case in [05-Filtering-and-Parameters/Parameters.md](../05-Filtering-and-Parameters/Parameters.md)).

> ⚠️ In this join condition, the function must stand on the **right** of the comparison. With `left( Code.commodity_code, 4 ) = Demo.category`, activation failed with `Expression type FUNCTION not allowed in expression context COMPARISON, clause type COMP_LEFT`. The original note had the function on the left.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test tables `zsm_t_matcomcode` and `zsm_t_funcdemo`. The active source was read back and matched on both systems.

## Activated Example

```abap
@AbapCatalog.viewEnhancementCategory: [#NONE]
// test data only; no role restricts it
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Text format'

define view entity ZSM_I_TextFormat
  as select from zsm_t_funcdemo
{
  key doc_id                                              as DocumentId,
  key item_no                                             as ItemNo,

      concat( concat( text1, abap.char',' ), text2 )      as JoinedWithComma,
      concat_with_space( text1, text2, abap.int4'1' )     as JoinedWithSpace,
      left( text1, abap.int4'2' )                         as FirstTwo,
      right( text1, abap.int4'2' )                        as LastTwo,
      lpad( text1, abap.int4'10', abap.char'0' )          as LeftPadded,
      rpad( text2, abap.int4'10', abap.char'0' )          as RightPadded,
      lower( text2 )                                      as LowerText,
      upper( text1 )                                      as UpperText,
      instr( text1, abap.char'a' )                        as PositionOfA,
      length( text1 )                                     as TextLength,
      ltrim( text1, abap.char'E' )                        as WithoutLeadingE,
      rtrim( text2, abap.char'e' )                        as WithoutTrailingE,
      replace( text1, abap.char'a', abap.char'o' )        as Replaced,
      substring( text1, abap.int4'2', abap.int4'3' )      as MiddlePart
}
```

Typed literals were accepted in every literal position: character literals, including the ones that must be literals (`instr`, `lpad`, `rpad`, `ltrim`, `rtrim`), and integer literals for the lengths and positions of `concat_with_space`, `left`, `right`, `lpad`, `rpad` and `substring`.

> 📝 **Activation record.** This view entity was activated in Standard ABAP and in ABAP for Cloud Development, on the test table `zsm_t_funcdemo` (fields `text1` and `text2`, CHAR 20). The active source was read back and matched on both systems. The table holds no data, so the results in the comments above were not produced by a run. After its literals were typed (CDS Rule 5.2), it was activated again in both systems on recreated test tables, and the active source was read back and matched.

## Common Mistakes

- ❌ Assuming `concat()` accepts more than two arguments (see the note above) — nest calls or use `concat_with_space` instead.
- ❌ Writing `concat(a, ' ')` to add a blank — trailing blanks are removed, so nothing is added; use `concat_with_space`.
- ❌ Using `instr()` and treating a `0` result as "found at the start" — `0` means **not found**.
- ❌ Writing `lowercase()`/`uppercase()` — the functions are `lower()` and `upper()`.
- ❌ Putting a function on the left side of a join comparison — write it on the right.
- ❌ Chaining many string functions in the field list instead of considering whether a cleaner data model (e.g. a real join key) would avoid needing string manipulation at all.

## Performance Considerations

- String functions execute per row in the database — generally cheap, but heavy use of `replace`/`instr` on very wide tables can still add up; measure before you change a view (CDS Rule 11.1).
- A function in a join condition keeps the database from using an index on that field, as in the prefix match above. A real key field avoids it.
- Prefer `left(str, n)` over `substring(str, 1, n)` when extracting from the start — functionally equivalent, but `left`/`right` communicate intent more clearly.

## SAP Best Practices

- Use string functions for **presentation/matching** logic, not as a substitute for properly normalized keys.
- Favor `concat_with_space` over `concat` chains when a blank separator is needed — `concat` cannot add one.
- Remember `lpad`/`rpad` take a **total target length**, not a number of padding characters — `lpad('Example', 10, '0')` yields `000Example`, not ten zeros followed by the text.
- Write literals typed, such as `abap.char','` (CDS Rule 5.2).

## Interview Notes

- **Q: How many arguments does `concat()` take in CDS?**
  A: Exactly two — for more parts, nest additional `concat()` calls.
- **Q: What does `instr()` return when the substring is not found?**
  A: `0`.
- **Q: Why does `concat(a, ' ')` not add a blank?**
  A: CDS string functions remove trailing blanks of their arguments; `concat_with_space(a, b, n)` is the way to insert blanks.

## Related Chapters

- [Math.md](Math.md) — numeric built-in functions
- [Conversion.md](Conversion.md) — `cast()` and type conversion, often paired with string functions
- [03-Data-Modeling/Join.md](../03-Data-Modeling/Join.md) — join conditions
