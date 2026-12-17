# Corporate card transaction feed, version 2 (excerpt; fictional card provider)

Effective for files delivered from May 12, 2027.

| Column | Meaning |
| :--- | :--- |
| `card_ref` | The provider's transaction reference |
| `employee_id` | The cardholder's employee ID, as registered by the company |
| `date` | The transaction date (the date the merchant charged the card) |
| `category` | The company's expense category, from the merchant code mapping |
| `charged` | The total amount billed to the card in the transaction currency, **including any gratuity** |
| `gratuity` | The part of `charged` added as a tip after the original authorization; 0.00 if none |
| `currency` | ISO 4217 code of the transaction currency |
| `description` | The cardholder's note, or the merchant's name if no note was entered |

Version 1's separate `amount`, `tax`, and `tip` columns are no longer supplied. Tax is included in
`charged` and is not reported separately.
