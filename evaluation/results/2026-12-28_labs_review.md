# Review of the first lab run

The script passed 7 of 7 checks in `2026-12-28_labs_first_run.json`. Reading the replies
against the lab files and Fortis's own reference data (`core/frameworks`) shows errors
that the checks did not catch.

| Fortis said | Reference | Problem |
|---|---|---|
| NIST AC-12 is "Mandatory Multi-Factor Authentication", with a quotation | AC-12 is Session Termination; authentication is IA-2 | Real ID, invented title and quotation |
| NIST AC-3 is "Account Management" | AC-3 is Access Enforcement; Account Management is AC-2 | Wrong title |
| NIST SC-7 is "Transmission Confidentiality" | SC-7 is Boundary Protection | Wrong title |
| ATT&CK T1570 is "File Transfer on Removable Media / Network Transfer" | T1570 is Lateral Tool Transfer | Invented title |
| "A1:2024", "A2:2024" and "A3:2024" OWASP categories | The supplied data is the 2025 list | Edition does not exist |
| CIS 5.2 requires network segmentation | 5.2 is Use Unique Passwords | Wrong control |
| The IAM Deny statement is ineffective because it comes after Allow | An explicit Deny always wins in AWS, whatever the order | Wrong security advice |
| IAM wildcard access is Critical in one reply and Informational in the next | Same file, same conversation | Inconsistent severity |

The generated PDF report found 10 genuine issues and quoted the right configuration
lines, but 4 of its 10 framework mappings are not in the supplied NIST CSF 2.0 data:

- `IA.AM-1` and `IA.AM-4` do not exist in any version.
- `PR.AC-3` and `PR.AC-5` belong to the older version 1.1.

Two of the four chat replies also stop in the middle of a sentence.

The script recorded an empty model name because no model had been chosen in the picker.
The server log shows that Qwen3.5-4B-Q4_K_M was loaded.

**Conclusion:** the core functions work, but a citation that looks right cannot be trusted.
Keyword checks measure coverage, not correctness.
