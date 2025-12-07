# AI Payload Optimizer Demo: JSON vs. TOON

This repository contains a Streamlit demonstration showcasing the cost and efficiency benefits of using **TOON (Token-Oriented Object Notation)** instead of standard **JSON** when sending structured data to Large Language Models (LLMs).

Standard JSON is "token-heavy" due to repeated keys, braces, and quotes. TOON is an optimized, tabular-style format designed to minimize token usage while maintaining data structure.

This demo proves that switching to TOON can reduce input token usage by **30-50%**, directly lowering API costs and improving latency.

## Repository Structure

This repository contains two versions of the demo:

* **`v1_simulation/`**: A proof-of-concept that uses fake data and local token counting to estimate savings. No API key required.
* **`v2_openai_live/`**: The full demo that makes live API calls to OpenAI's `gpt-4o-mini` model to prove the LLM can understand the format and verify real-world cost savings.

---

## Setup Instructions

Prerequisites: You need Python 3.8+ installed on your machine.

### 1. Clone the Repository

```bash
git clone [https://github.com/akksa/llm-toon-optimizer-demo.git](https://github.com/akksa/llm-toon-optimizer-demo.git)
cd llm-toon-optimizer-demo
