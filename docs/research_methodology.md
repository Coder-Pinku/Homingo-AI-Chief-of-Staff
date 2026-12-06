# Evaluation methodology

`python -m evaluation.benchmark` runs against an in-memory database and reports:
- **Routing accuracy** on 10 labelled utterances
- **Payment gating**: a payment request must create a pending approval, not execute
- **Fail-closed policy** for unknown actions
- **PII redaction** of card numbers
- **Conflict detection** when double-booking
- **Email -> task extraction** from the demo inbox

Run with `LLM_PROVIDER=mock` for the deterministic baseline, then with `gemini` or `openai` to compare LLM vs rules.
