#import "/lib.typ": *

#let mode = sys.inputs.at("mode", default: "working-paper")
#show: econ-paper.with(
  mode: mode,
  title: "Example with labels",
  authors: (
    (
      name: [Alice _Smith_],
      affiliations: ((department: "Dept", name: "Sample Lab"),),
      note: link("mailto:alice@example.org"),
    ),
    "Bo Jones",
  ),
  author-format: "vertical",
  title-footnote: [Private funding],
  article-url: "https://example.org/preprint",
  date: datetime(year: 2025, month: 5, day: 1),
  date-prefix: [Revised ],
  disclosures: [Private disclosure],
  blinded: sys.inputs.at("blind", default: "no") == "yes",
  keywords: (none, "", [], "  "),
  jel-codes: [C10],
  abstract: [Short abstract.],
  indent: false,
)

= Methods <methods>

Text#footnote[Body note] with @methods, #ref(<methods>, supplement: it => [Part]),
@eq, @thm, @next, @prop, @tab, and #ref(<methods>, form: "page").

$ x = y $ <eq>
#theorem(title: [First])[Equality holds.] <thm>
#theorem(numbered: false)[Unnumbered.]
#theorem[Second.] <next>
#proposition[Another result.] <prop>
#lemma[Claim.]
#corollary[Claim.]
#assumption[Assume this.]
#definition[Define this.]
#remark[Observe this.]
#proof[By inspection.]
#proof(title: [Derivation], qed: none)[Direct.]

#figure(
  booktabs-table(
    columns: 3,
    table.header(
      top-rule(),
      table.cell(colspan: 2)[Group],
      [Total],
      cmid-rule(start: 0, end: 2),
      [First],
      [Second],
      [Both],
    ),
    [1],
    [3],
    [4],
    table.footer(repeat: false, [1], [3], [4], bottom-rule()),
  ),
  caption: [Summary],
) <tab>
#table-note(width: 80%)[Source note.]

#supplementary-heading[Appendix]

- An item
+ An ordered item

```r
mean(x)
```
