# Watchman screening log

Internal demo run. Synthetic names only. PEP off. No freeze, filing, or outreach.

- Run at: 2026-12-25T16:31:37Z
- Engine: moov/watchman:v1.7.1-slim (v1.7.1)
- Bind: 127.0.0.1:8084
- Screening line: 0.80
- PEP: off
- Paid credits: 0
- Run hash: `290a98364aea705ab2d25db1a72b7b02741f5b23be8d94a22c48b28790cd9bce`

## Lists

| List | Rows | Hash |
| --- | ---: | --- |
| `eu_csl` | 8009 | `cfe604b9f657756672a38daad9cdcb70ab7e57482eaef5e723faf481ee7de5a7` |
| `uk_csl` | 6478 | `35b215bff9583954cb0b6b3eaef0b85f2f43052e85a04691916d1e3ce6a05d7c` |
| `un_csl` | 1008 | `f68fb388b25c99af9be8e74a74c0bc799d6cb372d6f88b1c62878f662ae6105f` |
| `us_ofac` | 19635 | `3d229cc2dfdc5e90e554b9937ead0b11d826a26b3bddaa906d4d0c69cb384f58` |

## Control query

Dmitry Khoroshev with passport `RU:2018278055` scored 1 on us_ofac 48603 (Dmitry Yuryevich KHOROSHEV). Not a demo customer.

## Synthetic queries

| Case | Party | Name | Type | Top score | Nearest row | List | Hits at 0.80 |
| --- | --- | --- | --- | ---: | --- | --- | ---: |
| CASE-STR-001 | SUBJ-STR-001 | Marisol Quintero Demo | person | 0.398 | Miguel Angel CARO QUINTERO | us_ofac | 0 |
| CASE-MIN-002 | SUBJ-MIN-002 | Teodoro Valles Demo | person | 0.309 | Mangue Teodoro Nguema Obiang | uk_csl | 0 |
| CASE-FUN-003 | SUBJ-FUN-003 | Ines Calderon Demo | person | 0.350 | Ines CORONEL BARRERAS | us_ofac | 0 |
| CASE-FUN-003 | DEP-FUN-A | Nilo Berroa Demo | person | 0.384 | Marco Francis COFFEN | us_ofac | 0 |
| CASE-FUN-003 | DEP-FUN-B | Paloma Rivas Demo | person | 0.383 | Rosa Adelina BARAHONA CASTRO | us_ofac | 0 |
| CASE-FUN-003 | DEP-FUN-C | Efrain Soto Demo | person | 0.373 | Julio Efrain RINCON GODOY | us_ofac | 0 |
| CASE-FUN-003 | DEP-FUN-D | Cielo Mena Demo | person | 0.247 | NA MENA ESTEVAO | uk_csl | 0 |
| CASE-FUN-003 | CPTY-FUN-77 | Norteclaro Trading Demo | business | 0.461 | NORTHSTAR TRADING CORPORATION | us_ofac | 0 |
| CASE-FUN-003 | CPTY-FUN-77 | Norteclaro Trading Demo | organization | 0.000 | No row returned | — | 0 |
| CASE-CASH-004 | SUBJ-CASH-004 | Rafael Pineda Demo | person | 0.526 | Rafael ALVAREZ PINEDA | us_ofac | 0 |
| CASE-CASH-004 | BUY-DEMO-08 | Lucia Herrera Demo | person | 0.414 | York Louis CELESTINO HERRERA | us_ofac | 0 |

## Human disposition

Demo-role fixtures only. Rigoberto has not independently re-scored these rows.

| Case | Analyst | Officer | Sanctions | Freeze | Filing |
| --- | --- | --- | --- | --- | --- |
| CASE-STR-001 | analyst-01 | officer-01 | clear_below_line | none | none |
| CASE-MIN-002 | analyst-02 | officer-01 | clear_below_line | none | none |
| CASE-FUN-003 | analyst-01 | officer-01 | clear_below_line | none | none |
| CASE-CASH-004 | analyst-03 | officer-01 | clear_below_line | none | none |

## Limits

- Queries are name plus type. No synthetic date of birth or government ID was sent.
- A 0.80 line can miss a true match.
- PEP screening is uncovered.
- Dispositions are demo-role fixtures, not a live officer review.
