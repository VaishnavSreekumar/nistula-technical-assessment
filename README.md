# Nistula Unified Guest Messaging Platform

This repository contains the backend system for the Nistula Unified Guest Messaging Platform. It is an AI-assisted webhook handler that normalizes, classifies, routes, and auto-drafts replies for incoming guest messages.

## System Architecture

The architecture was intentionally designed to resemble real backend orchestration systems rather than a simple CRUD API. Incoming messages pass through a multi-layered pipeline:

1. **Ingestion & Validation**: Pydantic models validate incoming webhook payloads.
2. **Normalization**: Messages from various channels (whatsapp, airbnb, etc.) are unified into a standard schema.
3. **Safety Evaluation**: Deterministic checking bypasses standard routing to escalate critical emergencies (e.g. fire, danger).
4. **Weighted Intent Classification**: Extracts operational signals (like price queries, cleanliness issues) and scores them to find the primary intent.
5. **Context Injection**: Associates the message with specific property data (check-in times, availability).
6. **AI Contextual Drafting**: Queries Claude to draft a polite, contextual reply avoiding hallucinations.
7. **Confidence Scoring**: Evaluates the output to determine operational risk.
8. **Action Routing**: Decides if the message should be auto-sent, held for agent review, or escalated entirely.
9. **Persistence**: Saves the interaction state to PostgreSQL for tracking.

## Setup & Docker Usage

The entire application runs in Docker, providing instant reproducibility.

### Prerequisites
- Docker & Docker Compose
- Anthropic API Key

### Installation
1. Clone the repository and navigate to the root directory.
2. Create a `.env` file using the provided `.env.example`:
   ```bash
   cp .env.example .env
   ```
3. Add your Anthropic API Key and PostgreSQL connection string to the `.env` file.

### Running the App
Bring up the API and the PostgreSQL database:
```bash
docker compose up --build -d
```
The server will start at `http://127.0.0.1:8000`.

To tear it down and clean up containers:
```bash
docker compose down
```

## Core Components

### 1. The Classifier (Weighted Intent)
Instead of relying purely on expensive AI calls for classification, we use a **Weighted Signal Classifier**. Keywords carry specific weights (e.g., "cleanliness": 3 vs. "price": 1). Signals compete, and the strongest accumulated score dictates the `query_type` (e.g., `complaint` vs `pre_sales_availability`). This makes routing predictable, easily tunable, and robust.

### 2. Confidence Scoring
Our `ConfidenceService` determines the risk of automatically sending the drafted AI reply.
The score (0.0 to 1.0) is calculated based on:
- **Query Type Complexity**: Simple queries like `post_sales_checkin` get a higher baseline confidence. Open-ended inquiries get lower.
- **AI Output Heuristics**: The length of the response, presence of fallback phrasing ("I don't know"), or overly complex formatting reduces confidence.
- **Safety Keyword Triggers**: If the AI mentions certain sensitive words, confidence plummets.

### 3. Orchestration & Routing Rules
Depending on the calculated `confidence_score` and `query_type`, the message is routed as follows:
- **auto_send**: Score > 0.85
- **agent_review**: Score between 0.60 and 0.85
- **escalate**: Score < 0.60 OR if the query is a `complaint` OR if a safety override is triggered.

### 4. Design Tradeoffs
The hardest design decision was balancing where AI should be trusted versus where deterministic operational logic should take control. I ultimately chose a hybrid architecture:
- **Deterministic logic** handles safety, escalation, and classification.
- **Generative AI** handles contextual drafting.
This tradeoff reduces reliance on unpredictable LLM behavior for critical business operations, ensuring safety and explainability while still providing high-quality automated replies.
