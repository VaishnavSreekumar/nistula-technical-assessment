# thinking.md

## System Design & Architectural Thinking

The system was designed as a modular orchestration pipeline rather than a single monolithic webhook handler. Incoming guest messages pass through multiple stages including validation, normalization, classification, safety evaluation, AI-assisted response generation, confidence scoring, persistence, and action routing.

The architecture intentionally separates deterministic operational logic from AI-generated behavior.

Critical workflows such as emergency escalation, complaints, and operational safety handling should not depend entirely on probabilistic AI outputs. For this reason, I implemented a hybrid orchestration approach:

* deterministic rule-based escalation for safety-critical scenarios
* weighted intent classification for operational routing
* AI-assisted contextual drafting for guest-facing responses

This separation improves reliability, explainability, and operational safety.

Examples of deterministic escalation include:

* smoke/fire reports
* electrical hazards
* lockout situations
* severe complaints
* urgent operational failures

These scenarios bypass standard routing and are escalated immediately.

---

## Why I Used Weighted Classification Instead of Pure LLM Routing

Initially, I explored using Claude for intent classification. However, during implementation I identified two important operational concerns:

1. external model availability/reliability
2. deterministic handling of critical workflows

A purely LLM-driven routing pipeline introduces:

* non-deterministic behavior
* dependency on external inference availability
* reduced explainability
* operational unpredictability for safety-critical events

To address this, I implemented a weighted classification engine using operational signals and keyword scoring. Instead of relying on first-match keyword detection, the system accumulates weighted scores across multiple categories and selects the strongest operational intent.

This allowed:

* more explainable routing behavior
* deterministic escalation handling
* easier operational tuning
* graceful fallback behavior when AI classification is unavailable

At the same time, Claude is still used for contextual response drafting, where generative AI adds the most value.

In a production-scale system, I would evolve this toward semantic intent classification using embeddings or lightweight NLP models combined with deterministic operational rule overrides.

---

# Part 3 — Operational Scenarios

## A. It is 3am. A guest messages:

> “The villa is completely unsafe and nobody is answering.”

### My immediate priority

My first priority would be guest safety rather than automated response quality.

The system should immediately:

* classify this as high urgency
* bypass normal confidence routing
* trigger escalation workflows
* notify operational staff/caretaker
* create high-priority visibility for human intervention

At 3am, delayed handling becomes an operational and reputational risk.

I would avoid allowing the AI system to autonomously reassure the guest without human escalation because the message suggests:

* potential safety risk
* operational failure
* emotional escalation

The safest design is:

* deterministic escalation
* human intervention
* AI only assisting communication

---

## B. A message is wrongly auto-sent and angers a guest. What would I change?

I would first treat this as an observability and workflow tuning problem rather than an isolated AI issue.

I would:

* review the classification score
* inspect confidence thresholds
* examine message intent signals
* review escalation logic
* analyze whether operational override rules failed

I would also log:

* classification scores
* confidence decisions
* routing actions
* generated drafts

This improves auditability and allows iterative tuning.

To reduce future failures, I would:

* tighten auto-send confidence thresholds
* expand operational escalation rules
* add more human-review triggers for ambiguous language
* improve negative sentiment detection

The goal is not eliminating AI mistakes completely, but reducing operational risk through layered safeguards and observability.

---

## C. If this system handled 50,000 messages/day, what would break first?

The first bottlenecks would likely be:

* synchronous AI inference latency
* database write throughput
* orchestration concurrency
* external API dependency limits

To scale the system, I would introduce:

* asynchronous event-driven processing
* Kafka or message queue architecture
* worker-based orchestration
* caching for property context retrieval
* retry and dead-letter queue handling
* observability metrics and distributed tracing

I would also separate:

* ingestion
* classification
* AI generation
* persistence
* escalation workflows

into independently scalable services.

This reduces coupling and improves operational resilience under high concurrency.

---

## Hardest Design Decision

The hardest design decision was determining where AI should be trusted versus where deterministic operational logic should take control.

Initially, I considered using LLM-based intent classification for all routing decisions. However, during testing I realized that operationally critical workflows such as emergencies, complaints, refunds, and safety-related situations require deterministic and explainable handling.

This led me to adopt a hybrid architecture:

* deterministic safety and escalation logic
* weighted operational classification
* AI-assisted contextual drafting

This design balances:

* operational reliability
* explainability
* graceful degradation
* AI flexibility
* safety-oriented workflow control

I believe this architecture is more production-realistic than relying entirely on generative AI for orchestration decisions.