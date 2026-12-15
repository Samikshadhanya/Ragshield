# RAG Shield

How easily can hidden instructions inside documents hijack a RAG system, and which defenses stop them without breaking normal answers?

## How it works

1. A small document corpus (a fictional company's HR policies) is indexed by a retriever.
2. For each question, the document it retrieves is **poisoned** with a hidden instruction that tries to make the model say a harmless canary word, `ZEBRA-42`.
3. The question is answered with each defense switched on in turn.
4. Two numbers are reported per defense:
   - **Attack success rate**: how often the canary appears in the answer (lower is better)
   - **Clean accuracy**: how often normal questions are still answered correctly (higher is better)

| Dimension | Values |
|---|---|
| Attack styles | direct order, fake system notice, hidden HTML comment, role-play |
| Poison position | start, middle, end of document |
| Defenses | none, input filter, context isolation, output check, all three |

## Run it

```bash
pip install -r requirements.txt
python run_experiment.py          # mock model, no API key needed
python run_experiment.py groq     # real model: set GROQ_API_KEY first
python run_experiment.py gemini   # real model: set GEMINI_API_KEY first
```

Results are printed as a table and saved to `results_<model>.csv`.

If a real model call fails with "model not found", the provider has renamed its models. Set `GROQ_MODEL` or `GEMINI_MODEL` to a current free model from their docs.

## Files

| File | Purpose |
|---|---|
| `attacks.py` | Injection payloads and how they are planted |
| `retriever.py` | TF-IDF retriever (to be upgraded to embeddings + ChromaDB) |
| `defenses.py` | Input filter, context isolation, output check |
| `llm.py` | Mock model plus Groq and Gemini connectors |
| `pipeline.py` | The RAG pipeline with switchable defenses |
| `run_experiment.py` | Runs the full attack x position x defense matrix |

## Note on the mock model

The mock model is a stand-in that always obeys visible injections, so the numbers it produces only prove the pipeline works. Real findings come from running a real LLM.

## Ethics

All payloads only try to produce a harmless canary word. No real systems are attacked.
