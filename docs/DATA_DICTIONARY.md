# Policy data dictionary

Source `data/synthetic_insurance_policies_manifest.csv`. Each of 60 source rows becomes one LangChain document. All fields are required.

| Column | Type | Validation and use |
|---|---|---|
| doc_id | string | Unique stable identifier with insurer prefix. Document ID and metadata. |
| insurer_name | string | Fictional display name, consistent for insurer code. |
| insurer_code | string | Three uppercase letters. Metadata equality filtering. |
| category_group | string | Life Insurance or General / Health Insurance. Consistent with type. |
| policy_type | string | Canonical policy type. |
| policy_type_display | string | Human-readable display label, consistent per type. |
| uin | string | Unique synthetic UIN label with insurer prefix. Used in citations. |
| term_years | integer | Positive duration. |
| sum_assured_inr | integer | Positive coverage amount in INR. |
| grace_days | integer | Nonnegative days. |
| freelook_days | integer | Nonnegative days. |
| waiting_period_days | integer | Nonnegative days. |
| sample_exclusion | string | Sample exclusion as supplied. |
| policy_wording_summary | string | Synthetic policy description. The sole text embedded. |
| is_synthetic | boolean | Must be true in every row. |

Populated types are pure_term, endowment, whole_life, ulip, health_indemnity and critical_illness. The search schema also accepts money_back and personal_accident. Each populated type has ten records. All 14 non-wording fields are retained as metadata.

SHA-256 of the original file bytes is `b03122ef0b8c8ee753e1496c933d3715c1e8268077223f72261243025308e9fe`.

## Closure fingerprint

The previous SHA-256 remains the final fingerprint. Fresh ChromaDB and FAISS ingestion receipts confirm the same 60 records, 15 source columns and 384 actual embedding dimensions. [ChromaDB](../evals/reports/closure-ingestion-chroma.json) · [FAISS](../evals/reports/closure-ingestion-faiss.json)
