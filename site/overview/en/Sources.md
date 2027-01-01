# Sources

The published works that a reader uses to check where the sections and the rules of the standard come from.
<!-- проверено ИИ: 09af07955d2a -->

This page names the published works behind the standard. The wording of the rules, the examples and the scripts are written separately for it.

## Sources of the blocks

| Relation | Meaning |
|---|---|
| Taken | The idea of the block or of some of its rules comes from this work |
| Similar | This work has the same idea, but it is not confirmed that the block was taken from it |
| Own design | No external source is used |

| Block | Source | Common idea | Relation |
|---|---|---|---|
| [Wording](https://merkurevsergei.github.io/spec-driven-development/wording/quantities/) | INCOSE, ISO/IEC/IEEE 29148, NASA | Exact amounts and units, one thought in a sentence, a ban on vague words, escape clauses and pronouns | Taken |
| [Sentence structure](https://merkurevsergei.github.io/spec-driven-development/wording/sentence-structure/) | W3C; the textbook “Russian Language and Speech Culture” | A requirement in the form of a statement, no interrogative sentences | Similar |
| [Check of the wording by a script](https://merkurevsergei.github.io/spec-driven-development/wording/ambiguous-expressions/) | Femmer et al. | The search for signs of ambiguity by words | Similar |
| [Sections of a document](https://merkurevsergei.github.io/spec-driven-development/format/sections/) | GOST R 2.105-2019 | The notion of a document element: a part with its own purpose | Taken |
| [Object boundaries](https://merkurevsergei.github.io/spec-driven-development/model/object-boundaries/) | Vernon; Evans | An invariant is checked inside one object, and another object is given by a link. The terms “aggregate” and “ubiquitous language” | Taken |
| [Constraints and invariants](https://merkurevsergei.github.io/spec-driven-development/model/constraints/) | Meyer | An invariant holds after the object is created and after every method, a temporary violation inside a method is allowed | Similar |
| [Choice by conditions](https://merkurevsergei.github.io/spec-driven-development/behavior/conditions/) | DMN; Calvanese et al. | A decision table, the choice of the first matching row, the search for missing cases and unreachable rows | Similar |
| [Failures and compensation](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/) | Garcia-Molina, Salem | Compensation of the completed steps in reverse order | Similar |
| [Object life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/) | Harel et al.; Mroczek, Ligęza | Initial and final states, transitions by events, unreachable actions | Taken |
| Choice of input data for tests | ISTQB | Values at a boundary and next to it, a separate test for every row of a decision table | Similar |
| [Data and calls](https://merkurevsergei.github.io/spec-driven-development/data/names/) | — | A comparison of every name with the described fields and methods | Own design |
| [Examples in a specification](https://merkurevsergei.github.io/spec-driven-development/examples/correctness/) | — | A comparison of an example with the result of the rules | Own design |
| [Description of a document](https://merkurevsergei.github.io/spec-driven-development/format/document-start/) | GOST 7.9-95, RFC 7322 | A short description of a document gives the subject and the purpose. The purpose is required for every document: this is our own decision | Taken |
| [Description under a heading](https://merkurevsergei.github.io/spec-driven-development/format/headings/) | Standard Readme, DITA, Aggregate Design Canvas, Google, Oracle, OpenStack, PEP 257 | The first paragraph after a name is a short description. What it says depends on the kind of the heading. A document, a section with subsections, and a type must have it, for a method it is recommended | Taken |
| [Empty cells of a table](https://merkurevsergei.github.io/spec-driven-development/format/tables/) | Broman, Woo | No empty cells, one sign marks a missing value | Similar |
| [Tables and the expression language](https://merkurevsergei.github.io/spec-driven-development/format/tables/) | — | The set of columns, the notation, the order of operations | Own design |
| Steps and rule settings | — | “Check”, “Cases”, “Tests”, the file `rules.ini` | Own design |

## Counterparts of INCOSE rules

The numbers are from the INCOSE Guide to Writing Requirements, version 4. A counterpart shares the topic, the requirements are not fully the same.

| INCOSE rule | Rule of the standard |
|---|---|
| R4 Defined Terms | `model_term-defined-once` |
| R6 Common Units of Measure | `text_unit-is-named` |
| R7 Vague Terms | `text_no-vague-words`, `text_exact-amount` |
| R8 Escape Clauses | `text_no-escape-clauses` |
| R9 Open-ended Clauses | `text_closed-list` |
| R13 Correct Spelling | `text_spelling` |
| R16 Use of "Not" | `text_no-double-negation` |
| R24 Pronouns | `text_no-pronouns` |
| R26 Absolutes | `text_no-absolutes` |
| R30 Unique Expression | `text_no-repeats` |
| R32 Universal Qualification | `text_each-not-all` |
| R33 Range of Values | `text_range-ends` |
| R34 Measurable Performance | `text_measure-has-limit` |
| R35 Temporal Dependencies | `text_exact-time` |
| R37 Acronyms, R38 Abbreviations | `model_short-forms-explained` |

## List of sources

| Source | Used part |
|---|---|
| [INCOSE Guide to Writing Requirements](https://www.incose.org/), version 4 | The list of rules from the paper by Wheaton and Herber. The full text is paid |
| [Wheaton, Herber. Digital requirements engineering with an INCOSE-derived SysML meta-model](https://arxiv.org/abs/2401.16330) | The list of 42 rules and 15 characteristics of INCOSE |
| [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html), requirements engineering | The criteria for the wording of requirements, from the paper by Femmer et al. The full text is paid |
| [NASA Systems Engineering Handbook, Appendix C](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) | Advice on the wording of requirements |
| [Understanding WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/intro), W3C | A criterion in the form of a statement that is true or false |
| [Russian Language and Speech Culture («Русский язык и культура речи»)](https://studme.org/259668/literatura/ofitsialno_delovoy_stil), a textbook in Russian, the chapter about the official style | No interrogative sentences |
| [Femmer et al. Rapid Quality Assurance with Requirements Smells](https://arxiv.org/abs/1611.08847) | The section about the signs of poor requirements |
| [GOST R 2.105-2019](https://protect.gost.ru/gost/details/0dd3cdfa-c15a-47b3-9e3b-4a90a43005c8), general requirements for text documents | Clause 3.1.7 |
| [Vernon. Effective Aggregate Design](https://dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf) | Parts 1 and 2 |
| [Evans. DDD Reference](https://www.domainlanguage.com/ddd/reference/) | Terms |
| [Meyer. Applying “Design by Contract”](https://se.inf.ethz.ch/~meyer/publications/computer/contract.pdf) | The definition of an invariant |
| [DMN](https://www.omg.org/spec/DMN/), a notation of decision tables | Through the paper by Calvanese et al. |
| [Calvanese et al. Semantics and Analysis of DMN Decision Tables](https://arxiv.org/abs/1603.07466) | The whole paper |
| [Garcia-Molina, Salem. Sagas](https://doi.org/10.1145/38713.38742) | The order of compensation |
| [Standard Readme](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) | The part “Short Description” |
| [OASIS DITA 1.3](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/langRef/base/shortdesc.html) | The element `shortdesc` |
| [Aggregate Design Canvas](https://github.com/ddd-crew/aggregate-design-canvas) | The part “Description” |
| [Google. API reference code comments](https://developers.google.com/style/api-reference-comments) | Descriptions of a class and a method |
| [Oracle. How to Write Doc Comments for the Javadoc Tool](https://www.oracle.com/java/technologies/javase/writing-doc-comments.html) | Descriptions of a class and a method |
| [OpenStack. Headings](https://docs.openstack.org/doc-contrib-guide/writing-style/headings.html) | Text between two headings |
| [ISO. Hanging paragraph](https://helpdesk-docs.iso.org/article/714-hanging-paragraph) | A difference: ISO forbids text before the first subsection, so that a reference to the section is unambiguous. The standard requires a description there |
| [PEP 257. Docstring Conventions](https://peps.python.org/pep-0257/) | The section “What is a Docstring?” |
| GOST 7.9-95, informative abstract and indicative abstract, in Russian | Clauses 3.2 and 6.1 |
| [RFC 7322. RFC Style Guide](https://www.rfc-editor.org/rfc/rfc7322) | Section 4.3 “Abstract” |
| [Broman, Woo. Data Organization in Spreadsheets](https://kbroman.org/dataorg/pages/no_empty_cells.html) | The page about empty cells |
| [Harel et al. Integrating Inter-Object Scenarios with Intra-object Statecharts](https://arxiv.org/abs/1911.10691) | The introduction and sections 1–2 |
| [Mroczek, Ligęza. A Note on BPMN Analysis](https://doi.org/10.15439/2014F185) | The whole paper |
| [ISTQB Foundation Level Syllabus](https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf) | Boundary values and decision tables |

## Programs for the run button

The window with the button ▶ on the card of a rule uses ready programs and a dictionary.

| Program | Used part | License |
|---|---|---|
| [Pyodide](https://github.com/pyodide/pyodide) | Python for the browser | MPL 2.0 |
| [pymorphy3](https://github.com/no-plagiarism/pymorphy3) and [DAWG2-Python](https://github.com/pymorphy2-fork/DAWG-Python) | Forms of Russian words | MIT |
| [OpenCorpora](https://opencorpora.org) | The dictionary of Russian | CC BY-SA |
