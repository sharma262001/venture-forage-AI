# VentureForge AI — current scope

```text
Historical company CSV -> preprocessing pipeline -> CV model comparison -> held-out evaluation
                                         -> persisted model -> risk estimate + SHAP
Startup idea -> Manager -> Strategy / Market / Finance / Marketing / Technology
                              -> Reviewer -> structured JSON + optional ML risk output
```

The ML and agent modules are independent of the future FastAPI/frontend. Agents currently use
deterministic Python rules rather than a remote LLM: market evidence is never fabricated, user
claims are tagged as unverified, and missing inputs are returned explicitly. The model artifact and
metrics are generated locally from the separately obtained, Crunchbase-attributed CSV by
`python -m ml.train`; the raw dataset is not shipped with the project.
