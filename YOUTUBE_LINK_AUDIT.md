# YouTube resource audit — AXIOM Meridian Story Library

**Audit date:** 21 December 2026
**Scope:** Every YouTube URL in the project source, including lesson resources, channel pages, playlists and the CME295 pathway.

## Audit summary

- **54 YouTube URL references** found across the project.
- **53 distinct URL strings** after correction (one search URL is reused in more than one relevant module).
- **16 direct video links**, **7 channel links**, **2 playlists**, and **29 topic-specific YouTube search links**.
- Every URL was reviewed. Direct video links were retained only when a reliable source confirmed the URL-to-subject mapping. Where an exact video could not be independently substantiated, the resource now opens an explicitly labelled YouTube search page instead of claiming to be a specific video.

## What was corrected

- Removed the repeatedly reused video ID `0kFhyb2KqR8`. It had been labelled as Polars, Dask, SQL window functions, Stanford scaling laws, RAG, LLM evaluation and production system design. Those mismatched links were replaced with topic-specific YouTube search pages.
- Rebuilt the CME295 lecture mapping against Stanford's official 2026 syllabus. The pathway now maps lectures 1–9 to the corresponding videos in the published order. In particular, Lecture 4 now points to its own reinforcement-learning lecture, rather than Lecture 5's LLM-systems video.
- Corrected the `9vM4p9NN0Ts` label: it is Yann Dubois's Stanford CS229 guest lecture **Building Large Language Models**, covering pretraining and post-training, not a Percy Liang CS324 data-curation lecture.
- Corrected Raymond Hettinger's `EiOglTERPEo` label: it is **Super considered super!**, about `super()` and cooperative multiple inheritance, not a concurrency tutorial.
- Corrected the `Xbl7XjFYsN4` attribution: Python's official documentation references it as an asyncio tutorial by Łukasz Langa.
- Repointed Stanford CS224N to the Winter 2025 playlist announced by Stanford Online.
- Corrected channel links so channel homepages are labelled as channels, not as individual tutorials.
- Replaced the two SQL Advanced search links with direct techTFQ videos for ranking/value functions and window frames. Their titles and channel were checked against YouTube's current results; both direct video URLs returned HTTP 200 on the audit date.
- Replaced unverified exact-video and playlist claims with visibly labelled YouTube search links. These links are described as search results—not as hand-picked video URLs.

## Direct-video verification sources

- **CME295 lectures 1–9:** Stanford's official Autumn 2026 syllabus lists the lecture topics and their video links: https://cme295.stanford.edu/syllabus/
- **SQL window functions:** techTFQ's verified channel results list **SQL Window Function: RANK, DENSE RANK, LEAD/LAG** and **SQL Window Function: Frame Clause, CUME_DIST** in its Advanced SQL course: https://www.youtube.com/watch?v=Ww71knvhQ-s and https://www.youtube.com/watch?v=zAmJPdZu8Rg
- **Raymond Hettinger talk:** title and content cross-checked against the PyCon talk reference: https://keshp.com/05-python/100-fav-python-talks/
- **Apache Spark Core deep dive:** video title and subject cross-checked in Databricks Community: https://community.databricks.com/t5/data-engineering/how-to-make-the-write-operation-faster-for-writing-a-spark/td-p/111344
- **Building Large Language Models:** Stanford CS229 guest lecture by Yann Dubois, confirmed by course-related references: https://sungsoo.github.io/2024/09/02/building-llm.html
- **Let's build GPT:** exact video reference is listed in Andrej Karpathy's course repository: https://github.com/karpathy/nn-zero-to-hero
- **Asyncio tutorial:** the official Python documentation links to this video as a tutorial series by Łukasz Langa: https://github.com/python/cpython/blob/main/Doc/howto/a-conceptual-overview-of-asyncio.rst

## Playlist verification

- **Stanford CS229 Autumn 2018:** https://www.youtube.com/playlist?list=PLoROMvodv4rMiGQp3WXShtMGgzqpfVfbU
- **Stanford CS224N Winter 2025:** https://www.youtube.com/playlist?list=PLoROMvodv4rOaMFbaqxPDoLWjDaRAdP9D

## Verification policy and limitations

YouTube search results can change over time and vary by region/account. A search link deliberately does not promise a particular video. When using one, choose a result whose title, channel and subject match the lesson. Official documentation and course pages remain the canonical references where provided.
