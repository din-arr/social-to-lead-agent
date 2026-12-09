# Building a Stateful AI Agent That Knows When to Call a Tool

A technical walkthrough of [AutoStream](https://github.com/din-arr/social-to-lead-agent), a conversational lead qualification prototype built with LangGraph, FAISS and Gemini.

## Why guard tool execution?

Answering product questions and recording a lead are different operations. The latter has a side effect and should happen only when the required information has been collected. In AutoStream, graph routing and explicit state determine when that operation can run.

## Architecture

```mermaid
flowchart TD
    U[User message] --> I[Classify intent]
    I --> R{Route using conversation state}
    R --> Q[Retrieve product context]
    Q --> A[Generate answer]
    R --> N[Collect name]
    N --> E[Collect and validate email]
    E --> P[Collect platform if missing]
    P --> T[Mock lead capture]
    E -->|Platform already known| T
    T --> C[Mark capture completed]
```

The collection arrows represent progression across conversation turns, not automatic execution of every node in one turn.

## Retrieval and routing

The knowledge base contains product plans and policies. SentenceTransformer embeddings and a FAISS IndexFlatL2 index retrieve two relevant entries. Gemini generates a context-conditioned answer, with a fallback for unavailable generation.

LangGraph routes each turn according to intent and the current lead stage. If the user asks a product question during collection, the graph can answer it and return to the pending field rather than restarting the workflow.

## Guarding the capture operation

The graph collects a name, validates the email with a regular expression and obtains a creator platform. If the platform was detected earlier, a valid email can complete the capture. Otherwise the graph asks for the platform. The completed-state branch avoids repeating capture on subsequent turns within the same state.

The current implementation uses a mock tool, not a real CRM integration.

## Illustrative conversation

- User: I want to sign up.
- Agent: May I have your name?
- User: Alex.
- Agent: Please share your email address.
- User: What is the refund policy?
- Agent: Answers the policy question and returns to the email prompt.
- User: alex@example.com
- Agent: Asks for a creator platform if it is not already known.
- User: YouTube.
- Agent: Records the mock lead and confirms completion.

## What remains before production?

State-based routing is useful, but it is not a complete security boundary. Production improvements would include explicit consent, independent tool-level schema validation, durable idempotency keys, authentication, safe logging without personal data, and tests for interrupted or adversarial conversations. The mock tool currently prints submitted details, so use synthetic data for demonstrations.

## Takeaway

Use the model for language tasks and explicit application logic to control consequential actions. This separation makes a workflow easier to inspect, test and improve.

Explore the [graph implementation](../agent/graph.py), [retrieval code](../agent/rag.py) and [mock tool](../agent/tools.py). Contributions and reproducible bug reports are welcome.
