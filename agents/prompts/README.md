# Agent prompt and behavior boundaries

The current agents are deterministic Python functions, not calls to a generative model. They only
use submitted information, explicitly tag its source, ask for missing inputs, and avoid claiming
that market research or external verification was performed. Keep those constraints if a language
model provider is added later; never invent citations or market evidence.
