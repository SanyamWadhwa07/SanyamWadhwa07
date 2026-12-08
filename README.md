### Hi, I'm Sanyam

I build AI systems and the engineering that keeps them correct: agent pipelines, retrieval, evals and the backends under them. Final year Computer Engineering at Thapar Institute, graduating 2027. **Open to 6 month internships from January 2027**, in India or remote.

[Portfolio](https://sanyamwadhwa.tech) · [Resume](https://sanyamwadhwa.tech/resume) · [Blog](https://sanyamwadhwa.tech/blog) · [LinkedIn](https://www.linkedin.com/in/sanyamwadhwa07) · [Email](mailto:sanyamwadhwa.in@gmail.com)

<a href="https://sanyamwadhwa.tech/open-source">
  <picture>
    <source media="(min-width: 601px) and (prefers-color-scheme: dark)" srcset="rings/wide-dark.svg">
    <source media="(prefers-color-scheme: dark)" srcset="rings/narrow-dark.svg">
    <source media="(max-width: 600px)" srcset="rings/narrow-light.svg">
    <img src="rings/wide-light.svg" width="100%" alt="A tree trunk seen from above. Each ring is one of my merged open source pull requests, oldest at the centre, coloured by team. Each leaf is a pull request in review.">
  </picture>
</a>

A GitHub Action [redraws this tree](rings.py) every day. When a leaf gets merged, it becomes a ring.

### Latest rings

<!-- oss starts -->
- [fix(python): renew assumed-role credentials in bedrock-text](https://github.com/lancedb/lancedb/pull/5490) in `lancedb/lancedb`
- [fix(python): embed each row on its own with voyage-context models](https://github.com/lancedb/lancedb/pull/5487) in `lancedb/lancedb`
- [fix(node): truncate long texts in Transformers embeddings](https://github.com/lancedb/lancedb/pull/5473) in `lancedb/lancedb`
- [fix(workflow): take unowned work in start_work after its assignment lease ran out](https://github.com/Get-Concord-AI/concord-mcp/pull/430) in `Get-Concord-AI/concord-mcp`
- [Don't open an empty Claude Agent SDK chat span for each parallel tool result](https://github.com/pydantic/logfire/pull/3005) in `pydantic/logfire`
- [fix(metrics): fold verdict case before Literal validation in citation faithfulness and topic adherence](https://github.com/confident-ai/deepeval/pull/3778) in `confident-ai/deepeval`

In review: [GitNexus #4558](https://github.com/abhigyanpatwari/GitNexus/pull/4558), [Docling #5809](https://github.com/docling-project/docling/pull/5809), [MLflow #28315](https://github.com/mlflow/mlflow/pull/28315), [Docling #5655](https://github.com/docling-project/docling/pull/5655), [MLflow #28222](https://github.com/mlflow/mlflow/pull/28222), [MLflow #28217](https://github.com/mlflow/mlflow/pull/28217), [Docling #5642](https://github.com/docling-project/docling/pull/5642), [GitNexus #4197](https://github.com/abhigyanpatwari/GitNexus/pull/4197)
<!-- oss ends -->

### Things I built, number first

| Measured | Project |
| --- | --- |
| **95%** right note in the top 5, against 7% for Claude Code's built-in memory asked from the home folder | [**Sapwood**](https://github.com/SanyamWadhwa07/sapwood): one long-term memory shared by Claude Code, Codex and any MCP client |
| **525 of 525** planted citation errors caught, no false alarms on 200 real ones | [**Onramp**](https://github.com/SanyamWadhwa07/onramp): agent skill that builds a guided tour of any codebase, every claim cited to source lines |
| **49% → 0** lost keystrokes for two typists, 30,000 randomized convergence tests per push | [**Duet**](https://github.com/SanyamWadhwa07/duet): live coding-interview room on a sync engine written from scratch |
| **0.972** F1 on figure extraction, all 122 figures across 16 papers | [**PaperMind**](https://github.com/SanyamWadhwa07/PaperMind): multi-agent reader that turns an arXiv ID into findings, methods, datasets and figures |
| **100,000** profiles ranked in about 30 s on CPU, 3,492 keyword stuffers caught | [**Veridex**](https://github.com/SanyamWadhwa07/Redrob-Ranker): candidate ranker where every score can be rebuilt by hand |
| **0.96** AUROC on a 100 child cohort, 1st place at PGIMER | [**NeoSpasm**](https://github.com/SanyamWadhwa07/Neospasm): detects infantile spasms from raw hospital EEG |
| **0.47 → 0.77** NDCG@5 with an ML re-ranker, Samsung PRISM winner | [**KONTA**](https://github.com/aahil-khan/KONTA): searchable browsing history, every model running in the browser |
| **97%** true accepts, under 1% false accepts, 3.8 MB model | [**Pehchaan**](https://github.com/SanyamWadhwa07/Pehchaan): offline face verification at construction site gates |

### Writing

- [MCP vs CLI: I measured what each one actually costs an agent](https://sanyamwadhwa.tech/blog/mcp-vs-cli-tokens)
- [How to evaluate an agent system for bottlenecks and accuracy](https://sanyamwadhwa.tech/blog/agent-pipeline-evals)

### Experience

- **AI Research Intern, COE-UQ, Thapar** (Jun to Jul 2025): safety pipeline for a mental health chatbot. Emotion, sentiment and safety modules run in parallel ahead of a QLoRA + RLHF tuned LLaMA, tested against 50+ adversarial prompts.
- **Software Engineering Intern, Thapar** (Feb to Nov 2025): the exam datesheet generator the institute runs on, live at exams.thapar.edu. A constraint solver over 400+ variables, 3x faster generation, zero clashes by construction.
- **CTO, EvexFitness** (May to Oct 2024): led a 5 person team shipping a fitness platform with real-time exercise form checking from the camera.

### Recognition

- 1st place, Pediatric Epilepsy Research Symposium, PGIMER Chandigarh (2026), for NeoSpasm
- Winner, Samsung PRISM Web Agent Hackathon (2026), for KONTA
- Top 200, Amazon ML Challenge, 2025 and 2026

### Stack

- **Languages**: Python, TypeScript, C++, SQL
- **AI/ML**: PyTorch, Hugging Face, LangGraph, RAG, BM25 + FAISS, LLM evals, llama.cpp, ONNX
- **Backend**: FastAPI, Node.js, PostgreSQL + pgvector, MySQL, DynamoDB, WebSockets
- **Infra**: Docker, AWS (Lambda, DynamoDB, Bedrock), GitHub Actions, Linux
