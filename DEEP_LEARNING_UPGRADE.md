# AXIOM Deep Learning Upgrade

## What changed
- Added `tutor/deep_learning.py`, an offline deep-learning content engine.
- Added a first-position **Deep Learning Mode** tab to every standard topic module.
- Added a first-position **Deep textbook chapter** tab to every Meridian story chapter.
- Added deep treatments to SQL foundation missions and the AI Tools Academy.
- Kept the CME295 → CS336 derivation / worked-example / code / interview / mastery sequence intact.
- Preserved the existing Streamlit navigation, Carrom UI and gamification, quizzes, SQL playground, books, AI tools, resource links and local progress files.

## Learning layers
Each deep lesson includes:
1. Mental model and problem framing
2. First-principles mechanism
3. Worked investigation / derivation
4. Implementation and code-reading guide
5. Failure modes and edge cases
6. Architecture trade-offs
7. Practical lab
8. Interview defence
9. Mastery rubric

Domain-specific foundations cover SQL, Python, data engineering, statistics, ML, transformers, RAG, agents, Spark, Fabric, system design, BI, async Python, Polars/Dask, Hugging Face, AI tools, risk and CME295/CS336.

## Coverage
- 85 Meridian story chapters
- 29 topic-module lessons
- 31 standalone subject lessons
- 8 SQL foundation missions
- 19 AI tools lessons
- 15 CME295 → CS336 units retained with their existing deep structure

Total: 187 chapter/lesson units covered or retaining a dedicated deep-learning treatment.

## Validation
- Python compilation: passed
- Automated tests: 43 passed, 40 subtests passed
- Streamlit browser smoke test: not run because Streamlit is not installed in the editing runtime; install `requirements.txt` and run the app locally.
