## Zomato – AI Restaurant Recommendation Service – Architecture

### 1. Executive Summary

The “Zomato – AI Restaurant Recommendation Service” is an AI-powered backend system that ingests a real Zomato restaurant dataset, accepts user preferences, combines structured filtering with LLM-based reasoning, and delivers clear, explainable restaurant recommendations via an API that can be consumed by any frontend.

The system is organized into six phases: data ingestion, user input handling, data processing & feature engineering, LLM integration & reasoning, recommendation engine, and response formatting. It uses a relational store for core restaurant and user preference data, an optional vector database for semantic representations (menus, reviews, tags), and an LLM to provide reasoning, tie-breaking, explanation, and natural-language responses. The architecture is designed to be modular, scalable, observable, and amenable to iterative improvement through offline/online evaluation and feedback.

---

### 2. System Goals & Non-Goals

#### 2.1 System Goals

- **Real-data powered**: Use the Zomato dataset from Hugging Face as the ground truth source of restaurants, locations, cuisines, and ratings.
- **Preference-based recommendations**: Accept structured user preferences (location, cuisine, price, rating, dietary constraints, etc.) and generate ranked recommendations.
- **Hybrid reasoning**: Separate deterministic structured filtering and ranking from LLM-based reasoning to ensure reliability, control, and explainability.
- **Explainable recommendations**: Provide human-readable justifications for why each restaurant was recommended, including which preferences and trade-offs were considered.
- **Modular, scalable architecture**: Support horizontal scaling of stateless services, independent scaling of LLM and vector search, and pluggable models/providers.
- **Safe and robust**: Implement guardrails for LLM calls, input validation, logging, error handling, and monitoring.

#### 2.2 Non-Goals

- **Full Zomato feature parity**: Not recreating the entire Zomato platform (ordering, payments, restaurant-side portals).
- **Real-time online learning**: Initial version does not require real-time per-click model updates; feedback is logged for offline training.
- **User identity and auth complexity**: Initial design may assume a simple auth layer; complex multi-tenant account management is out of scope.
- **Client-side implementation**: This document focuses on backend architecture; frontend is assumed to be a thin client consuming APIs.

---

### 3. High-Level Architecture Overview

At a high level, the system consists of:

- **Data Ingestion Layer (Phase 1)**: Batch jobs to fetch and preprocess the Zomato dataset from Hugging Face and persist it into a relational database and optionally a vector database.
- **API Gateway / Backend Service Layer**:
  - **API Layer**: HTTP/JSON (or GraphQL) endpoints for user preferences and recommendation requests.
  - **Recommendation Service**: Orchestrates query processing, filtering, feature engineering, LLM reasoning, and response composition.
- **Data Storage**:
  - **Relational DB** (e.g., PostgreSQL): Core restaurant, locality, cuisine, rating, and metadata.
  - **Vector DB** (optional, e.g., pgvector or external vector store): Embeddings of restaurant descriptions, tags, neighborhoods for semantic similarity.
  - **Object Storage** (e.g., S3-compatible): Raw dataset files, intermediate artifacts, logs for analytics.
- **LLM Integration Layer**: Abstraction for calling hosted LLMs (OpenAI, Azure, local) with managed prompts, context, and guardrails.
- **Caching Layer**: Short-lived caches for popular queries and intermediate candidate sets (e.g., Redis).
- **Observability & Ops**: Logging, metrics, tracing, dashboards, alerting, and evaluation pipelines.

---

#### 3.1 High-Level System Diagram

```mermaid
flowchart LR
    Client[Web / Mobile Client]
    APIGW[API Gateway]

    subgraph Backend["Backend Services"]
        API[Recommendation API\n(User Input Handling)]
        RE[Recommendation Engine]
        LLM[LLM Integration]
    end

    subgraph Data["Data & Features"]
        DB[(Relational DB\n(Zomato Data))]
        VDB[(Vector DB)]
        Cache[(Cache)]
    end

    subgraph Ingest["Offline Ingestion"]
        HF[Hugging Face\nZomato Dataset]
        ETL[Ingestion & ETL Job]
    end

    Client --> APIGW --> API --> RE
    RE --> DB
    RE --> VDB
    RE --> Cache
    RE --> LLM --> RE
    RE --> API --> APIGW --> Client

    HF --> ETL --> DB
    ETL --> VDB
```

---

### 4. System Phases

#### Phase 1: Data Ingestion Layer

**Purpose**: Ingest the Zomato dataset from Hugging Face, clean and normalize it, and load it into the system’s storage layers.

**Key Responsibilities**

- Fetch the dataset from `https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation`.
- Validate schema and data quality (missing fields, inconsistent prices, invalid coordinates).
- Normalize entities:
  - Restaurants.
  - Locations (city, area, lat/long).
  - Cuisines (canonicalized labels).
- Derive base attributes:
  - Normalized price bands.
  - Rating buckets.
  - Derived popularity metrics (e.g., rating × review_count).
- Persist structured data into the relational DB.
- Compute embeddings (if vector DB is used) for:
  - Restaurant descriptions, popular dishes, menu text.
  - Possibly cuisine + locality descriptions.
- Persist embeddings into vector DB with references to core restaurant IDs.
- Track ingestion runs (metadata: version, timestamp, source URL, row counts, error stats).

**Interfaces (Conceptual)**

- **Ingestion Job Trigger** (e.g., CLI or scheduled job): “Run ingestion for dataset version X.”
- **Data Quality Report**: “Return summary of ingestion errors and coverage.”
- **Schema Registry / Contract**: Expectation of fields from source dataset.

---

#### Phase 2: User Input Handling Layer

**Purpose**: Accept, validate, and normalize user preferences into an internal query representation.

**Typical Input Dimensions**

- Location: city, area, coordinates, or “near me.”
- Price: absolute or relative (cheap, moderate, expensive).
- Rating: minimum rating threshold.
- Cuisine: one or multiple cuisines; include/exclude lists.
- Distance constraint (if available): max distance from location.
- Contextual preferences: “quiet place,” “good for dates,” “family-friendly,” etc.
- Dietary constraints: vegetarian, vegan, halal, etc. (if data support exists; otherwise best-effort).
- Free-text preference: “I want a casual place for team lunch.”

**Key Responsibilities**

- Expose a **Recommendation Request API** endpoint.
- Validate and sanitize inputs (types, ranges, injection safety).
- Normalize enums and categories (e.g., cuisine synonyms).
- Geocode and resolve location references if needed.
- Construct an internal **Query Object**:
  - Hard constraints: location radius, minimum rating, open_now (if data supports it), etc.
  - Soft preferences: cuisine preferences, ambiance, occasion, budget flex.
  - Free-text preference that may be sent to LLM or embedding model.

**Interfaces (Conceptual)**

- **POST /recommendations**:
  - Request: user preferences payload.
  - Response: recommendation bundle (after downstream phases).
- (Optional) **GET /metadata**:
  - Possible values for cuisines, price bands, cities, etc.

---

#### Phase 3: Data Processing & Feature Engineering

**Purpose**: Transform both user queries and restaurant data into a form suitable for efficient candidate selection and ranking.

**Key Responsibilities**

- Translate Query Object into:
  - **Structured Filters**: SQL filters / search predicates.
  - **Preference Features**: normalized weights for price sensitivity, cuisine affinity, distance tolerance.
  - **Semantic Vector** (optional): embedding of free-text preferences for semantic search.
- Candidate selection pipeline:
  - First-pass filter on relational DB using hard constraints (city, rating ≥ X, price_band in allowed, cuisine overlap).
  - Limit candidate set size (e.g., top N by rating/review_count).
  - Optional: refine candidate set with vector similarity using preference embedding.
- Feature engineering:
  - Compute distance (if location coordinates available).
  - Category matches (binary or partial).
  - Preference alignment scores (e.g., price_deviation, cuisine_match_score).
  - Popularity metrics and recency if present.
- Produce a **Candidate Set** with a structured feature matrix for each restaurant.

**Interfaces (Conceptual)**

- **Candidate Selector**:
  - Input: Query Object.
  - Output: Candidate Set (list of restaurant IDs with features).
- **Feature Store (logical)**:
  - Interface to compute or retrieve features for restaurants to ensure consistency.

---

#### Phase 4: LLM Integration & Reasoning Layer

**Purpose**: Use an LLM to augment deterministic ranking by providing:
- Semantic understanding of user preferences.
- Tie-breaking and trade-off reasoning.
- Explanation generation for recommendations.

**Key Responsibilities**

- Construct a **Reasoning Context**:
  - User preferences (normalized + natural-language summarized).
  - Top-K candidate restaurants with key features and short descriptions.
- Use LLM to:
  - Re-rank or refine candidate ordering based on nuanced preferences.
  - Identify subtle matches (e.g., “good for dates,” “quiet,” “cozy ambiance”) from descriptions/tags.
  - Generate human-readable rationales for why each top restaurant was chosen.
- Enforce guardrails:
  - LLM cannot invent restaurants; must only choose from provided candidates.
  - LLM must output in a strict JSON-like schema (for parsing) plus textual explanation.
  - Limit context size; use summarization/selection to keep prompt within token budget.
- Provide a stable **LLM Orchestrator** abstraction:
  - Encapsulate model provider specifics.
  - Handle retries, timeouts, and rate limit backoff.
  - Log prompts and responses (with PII protection and redaction).

**Interfaces (Conceptual)**

- **LLM Re-rank API (internal)**:
  - Input: Candidate Set + User Preference Summary.
  - Output: Ranked list of candidate IDs + structured rationales.
- **LLM Explain API (internal)**:
  - Input: Final recommendations + features.
  - Output: Per-item explanations + overall summary.

---

#### Phase 5: Recommendation Engine

**Purpose**: Orchestrate the end-to-end retrieval, ranking, LLM reasoning, and final recommendation selection.

**Key Responsibilities**

- Orchestration flow:
  1. Receive Query Object from Phase 2.
  2. Invoke Candidate Selector (Phase 3) to get Candidate Set.
  3. Apply deterministic pre-ranking (e.g., scoring function combining rating, popularity, distance).
  4. If candidate set is small or user requested fast mode:
     - Possibly skip LLM re-ranking and only use LLM for explanation.
  5. Otherwise:
     - Invoke LLM Re-rank API (Phase 4) to refine ranking and generate rationales.
  6. Select top N final restaurants (e.g., 5–10).
  7. Invoke LLM Explain API (if not already obtained) for clear textual explanations.
- Handle fallback strategies:
  - If LLM call fails (timeout, rate limit), return deterministic ranking with simplified template-based explanations.
- Maintain **Explainability Objects**:
  - For each recommendation, store machine-readable reasons: matched_cuisine, within_budget, near_location, etc., and LLM text explanation.

**Interfaces (Conceptual)**

- **Recommendation Orchestrator API (internal)**:
  - Input: Query Object.
  - Output: Final recommendation bundle (restaurants + explanations + metadata).

---

#### Phase 6: Response Formatting Layer

**Purpose**: Transform internal recommendation bundle into API-friendly, user-facing responses with consistent schemas and clear explanations.

**Key Responsibilities**

- Map internal recommendation data to response DTOs:
  - Restaurant basic info (name, address, cuisine, rating, price band, coordinates).
  - Short description and highlights.
  - LLM explanations and key matched preferences.
  - Metadata: query echo, applied filters, any relaxations (e.g., “Expanded radius to 5km due to few results”).
- Ensure consistency and versioning of the public API schema.
- Implement optional pagination and alternative views:
  - “Top picks,” “Budget options,” “Premium options,” “Within walking distance,” etc. (if defined).
- Apply localization (if needed) and formatting:
  - Number formats, currency labels, rating rounding.

**Interfaces (Conceptual)**

- **Response Formatter**:
  - Input: Recommendation bundle.
  - Output: HTTP/JSON response body.

---

### 5. Data Flow Diagram (Described in Text & Diagram)

#### 5.1 Textual Data Flow (Request Path)

1. **Client → API Layer**
   - User submits preferences via frontend or client app.
   - API Gateway routes request to Recommendation Service.
2. **API Layer → User Input Handling**
   - Request is validated and parsed.
   - Normalized into Query Object (with derived constraints and preference weights).
3. **Recommendation Service → Data Processing & Feature Engineering**
   - Query Object passed to Candidate Selector.
   - Relational DB queried to filter by location, rating, cuisine, price bands.
   - Optional vector DB queried using user preference embedding to refine candidate set.
   - Features calculated for remaining candidates.
4. **Recommendation Service → LLM Integration**
   - Candidate Set and Preference Summary packaged into Reasoning Context.
   - LLM Re-rank API invoked:
     - LLM receives limited candidate details + constraints.
     - Returns ranked candidate IDs with rationales.
5. **Recommendation Service**
   - Combines deterministic scores with LLM ranking (if needed).
   - Selects final N recommendations.
   - If explanations not already produced, calls LLM Explain API.
6. **Recommendation Service → Response Formatting Layer**
   - Formatter structures final response DTOs:
     - Restaurant info, reasons, trade-offs, query echo, metadata.
7. **Response Formatting Layer → Client**
   - Returns JSON response to client.
   - Client renders clear recommendations and explanations.

#### 5.2 Textual Data Flow (Ingestion Path)

1. **Ingestion Job → Hugging Face Dataset**
   - Fetch CSV/JSON files.
2. **Ingestion Job → Data Cleaning & Normalization**
   - Validate, normalize, derive attributes.
3. **Ingestion Job → Relational DB & Vector DB**
   - Persist structured entities and embeddings.
4. **Metadata Store / Logs**
   - Track ingestion status, errors, stats.

#### 5.3 Architecture Diagram (Mermaid)

```mermaid
flowchart LR
    subgraph Client
        UI[Web / Mobile Client]
    end

    subgraph Edge
        APIGW[API Gateway / Load Balancer]
    end

    subgraph Backend["Backend Service Layer"]
        UHL[User Input\nHandling Layer]
        RE[Recommendation\nEngine]
        RF[Response\nFormatter]
        LLMR[LLM Integration &\nReasoning Layer]
        FE[Data Processing &\nFeature Engineering]
    end

    subgraph Storage["Data & Model Storage"]
        RDB[(Relational DB)]
        VDB[(Vector DB)]
        OBJ[(Object Storage)]
    end

    subgraph Ingestion["Data Ingestion Layer"]
        HF[Hugging Face\nZomato Dataset]
        DJ[Ingestion &\nNormalization Job]
    end

    UI --> APIGW --> UHL --> RE
    RE --> FE
    FE --> RDB
    FE --> VDB
    RE --> LLMR
    LLMR --> RE
    RE --> RF --> APIGW --> UI

    HF --> DJ --> RDB
    DJ --> VDB
    DJ --> OBJ
```

---

### 6. Component Breakdown (Module Responsibilities)

#### 6.1 API Gateway / Edge

- **Responsibilities**:
  - Terminate TLS.
  - Perform authentication/authorization (if used).
  - Rate limiting and request routing to backend services.
- **Interfaces**:
  - Public endpoints such as `/recommendations`, `/metadata`.

#### 6.2 Recommendation Service (Backend Core)

- **Responsibilities**:
  - Implement business logic for recommendation requests.
  - Coordinate across User Input Handler, Candidate Selector, LLM Integrator, Response Formatter.
  - Implement fallback logic if LLM is unavailable.
- **Interfaces**:
  - Internal methods: conceptual operations such as building queries, selecting candidates, invoking LLM, and formatting responses.

#### 6.3 User Input Handler

- **Responsibilities**:
  - Request validation and normalization.
  - Enforce allowed ranges and defaults.
  - Translate to Query Object.
- **Dependencies**:
  - Metadata provider (for valid cuisines, locations).
  - (Optional) Geocoding service.

#### 6.4 Candidate Selector & Feature Engineering

- **Responsibilities**:
  - Translate Query Object to database queries.
  - Query relational DB with hard filters.
  - Query vector DB for semantic similarity (if used).
  - Engineer features and compute base scores.
- **Dependencies**:
  - Relational DB.
  - Vector DB.
  - Feature computation utilities.

#### 6.5 LLM Integration Module

- **Responsibilities**:
  - Build prompts from context.
  - Call external LLM APIs or local models.
  - Capture responses, handle errors, and implement guardrails.
  - Enforce response schemas via parsing/validation.
- **Dependencies**:
  - LLM provider SDK / HTTP client.
  - Config store for model selection and parameters.

#### 6.6 Response Formatter

- **Responsibilities**:
  - Map internal domain objects into response schemas.
  - Ensure backward compatibility of external API versions.
  - Apply presentation-level rules (e.g., rounding, labeling).
- **Dependencies**:
  - Domain models from Recommendation Service.
  - Versioning configuration.

#### 6.7 Data Storage Components

- **Relational DB**:
  - **Tables**: restaurants, locations, cuisines, restaurant_cuisines, ratings summaries, ingestion_runs.
- **Vector DB**:
  - **Collections**: restaurant_embeddings (id, vector, metadata).
- **Object Storage**:
  - Raw ingestion data, data quality reports, model evaluation logs.

#### 6.8 Observability & Ops Components

- **Logging**:
  - Structured logs for requests, LLM calls, and database queries (with sampling).
- **Metrics**:
  - Latency (p95, p99), error rates, LLM usage, cache hit rates.
- **Tracing**:
  - End-to-end traces for recommendation requests, including LLM spans.
- **Dashboards/Alerts**:
  - SLO dashboards; alerts on error spikes, latency, or LLM failures.

---

### 7. LLM Strategy

#### 7.1 Why LLM is Needed

- **Nuanced preference understanding**:
  - Interpret free-text queries like “cozy place for a romantic dinner under 1500 INR.”
- **Semantic reasoning**:
  - Connect subtle restaurant attributes (e.g., ambiance-related text, tags) with user preferences.
- **Trade-off explanation and justification**:
  - Explain why a particular restaurant was chosen despite being slightly above budget or farther away.
- **Explainability**:
  - Generate natural-language explanations that improve user trust and engagement.

Structured filters alone are good for hard constraints, but LLMs add flexibility and human-like understanding, especially for ambiguous or subjective criteria.

#### 7.2 Prompt Structure (Conceptual)

A typical **LLM Re-rank prompt** will include:

- **System instructions**:
  - Role: “You are a restaurant recommendation assistant constrained to use only the provided candidates.”
  - Rules: Do not invent new restaurants, maintain JSON schema, respect user constraints.
- **User Preference Summary**:
  - Normalized description of preferences (price, cuisine, rating, location, occasion, ambiance).
- **Candidate List**:
  - For each candidate: ID, name, location, cuisine(s), rating, price band, short description or tags.
- **Task Description**:
  - Ask the model to:
    - Rank candidates from best to worst for the user.
    - Provide a short reasoning for each.
    - Output a strict JSON structure with fields like `restaurant_id`, `rank`, `reason`.

A separate **Explanation prompt** (if needed) may:

- Use selected top candidates.
- Ask for user-friendly bullet-point explanations per restaurant.
- Summarize how preferences were satisfied overall.

#### 7.3 Context Injection Strategy

- **Controlled candidate context**:
  - Only top M candidates from deterministic filter/score are provided.
  - Truncate long descriptions; keep short but informative attributes.
- **Preference compression**:
  - Summarize preferences into a concise natural-language paragraph and optional structured snippet.
- **Embedding-based pre-filtering**:
  - Use semantic similarity to choose which candidate descriptions to send to LLM, reducing token load.
- **Dynamic context size**:
  - Modify M (number of candidates) based on request complexity and token budget.
- **Versioned prompts**:
  - Maintain prompt templates centrally (config-driven), allowing iterative improvement without code changes.

#### 7.4 Guardrails

- **Schema enforcement**:
  - Require JSON output with a specific schema; parse and validate.
  - If parsing fails, retry with automatic repair prompts; if still failing, fall back to deterministic ranking.
- **Candidate ID constraint**:
  - LLM must only reference candidate IDs provided in the prompt.
  - Responses referencing unknown IDs are treated as invalid.
- **Safety and content filters**:
  - Disallow unsafe or offensive content in explanations; optionally run responses through a content filter.
- **Rate limiting & timeouts**:
  - Per-user and global limits for LLM calls.
  - Timeouts with fallbacks.
- **Configurable model selection**:
  - Allow switching models/versions with configuration without code changes.

---

### 8. Scalability Considerations

- **Stateless Service Layer**:
  - Recommendation Service is stateless; scale horizontally behind a load balancer.
- **Database Scalability**:
  - Use indexing on location, cuisine, rating, and price columns.
  - Introduce read replicas for high read throughput.
  - Consider sharding by geography for very large datasets.
- **Vector DB Scalability**:
  - Choose a vector store that supports horizontal scaling and approximate nearest neighbor search.
- **Caching**:
  - Use in-memory cache or Redis for:
    - Frequent metadata (cuisines, cities).
    - Popular recommendation queries (e.g., “best Italian in Koramangala, budget X”).
    - Session-level caching of LLM results where possible.
- **LLM Throughput**:
  - Batch requests where feasible (within constraints).
  - Use streaming responses if supported to reduce perceived latency.
- **Asynchronous Operations**:
  - Use async I/O or worker queues for:
    - Long-running LLM calls.
    - Heavy feature computation or vector queries under load.
- **Resilience**:
  - Circuit breakers for LLM provider outages.
  - Graceful degradation to deterministic recommendations.

---

### 9. Evaluation & Feedback Loop

#### 9.1 Offline Evaluation

- **Dataset Splits**:
  - Create synthetic or semi-labeled evaluation sets based on:
    - Historical ratings.
    - Synthetic user preference scenarios.
- **Metrics**:
  - Ranking quality: NDCG, MRR for test queries.
  - Coverage: fraction of queries with at least N relevant recommendations.
  - User alignment (proxy): consistency of explanations with features.
- **A/B Testing of Prompts and Pipelines**:
  - Run offline simulations with alternate prompt templates, ranking functions, and LLM models.

#### 9.2 Online Evaluation (Once Deployed)

- **Feedback Capture**:
  - Explicit signals: “thumbs up/down,” “save restaurant,” “mark as irrelevant.”
  - Implicit signals: click-through, time on restaurant detail page.
- **Feedback Store**:
  - Log interactions with anonymized user IDs and query context.
- **Continuous Improvement**:
  - Use feedback to:
    - Adjust deterministic scoring weights (e.g., weight of distance vs rating).
    - Fine-tune prompt templates (e.g., emphasize budget more).
    - Select better LLM models or parameters.

#### 9.3 Guarded Deployment

- **Shadow Mode**:
  - Run LLM-assisted ranking in parallel with deterministic ranking.
  - Compare in logs without exposing to users initially.
- **Gradual Rollout**:
  - Progressive percentage of traffic served via LLM-enhanced recommendations.

---

### 10. Future Improvements

- **Personalization Layer**:
  - Maintain per-user taste profiles (cuisine affinity, budget, typical distance).
  - Use embeddings of user histories for personalized re-ranking.
- **Multi-objective Optimization**:
  - Explicitly optimize for multiple objectives: rating, distance, diversity of cuisines, price, novelty.
- **Contextual Awareness**:
  - Incorporate time of day, day of week, holidays, and seasonal trends.
- **Multi-turn Conversations**:
  - Allow LLM to drive conversation loops:
    - “Do you prefer indoor seating?” / “Are you okay with a slightly higher budget?”
- **Menu & Review Mining**:
  - Ingest detailed menu and user review text (if available) to enhance embeddings and features.
- **Explainability Dashboard for Ops**:
  - Internal tooling to visualize why a restaurant was recommended, including structured and LLM-based reasoning.
- **Multi-language Support**:
  - Localize explanations and possibly use locale-specific models or prompts.
- **Advanced Caching & Precomputation**:
  - Precompute popular scenarios and store in cache or materialized views to improve latency.

---

### Phase 7: Frontend / UI Layer

#### 7.1 Goals for the UI

- **Transparent AI behavior**: Let users clearly see how their inputs influence recommendations and why each restaurant was suggested.
- **Low-friction preference entry**: Make it easy to specify and adjust preferences (location, price, rating, cuisine, occasion).
- **Explainability-first design**: Put explanations and “why this place?” front and center, not hidden.
- **Observable interactions**: Capture feedback (likes, dislikes, skips) to feed later evaluation phases.

#### 7.2 High-Level UI Structure

- **Client Type**: Single-page web application (e.g., React) consuming the backend `POST /recommendations` API.
- **Main Views**:
  - **Preferences View**:
    - Form for location, cuisine(s), price range slider, minimum rating, distance, vegetarian-only toggle, occasion, and free-text description.
    - Live preview of “Your current preferences” (human-readable summary).
  - **Recommendations View**:
    - List/grid of recommended restaurants with key info (name, rating, price band, cuisine, distance if available).
    - Inline explanation snippet for each card (e.g., “Matched your budget and Italian + quiet place preference”).
    - Overall explanation banner describing how the system interpreted the query (e.g., “We prioritized Italian, budget-friendly options within 5km of Koramangala with rating ≥ 4.0.”).
  - **Recommendation Detail Panel / Modal**:
    - Expanded explanation including:
      - Structured factors (rating, price, distance, cuisine match).
      - LLM-generated reasoning text.
      - “Why this recommendation?” section that ties back to specific user preferences.

#### 7.3 Key UI Components

- **PreferenceForm**:
  - Controls for:
    - Location (search box with suggestions).
    - Cuisine multi-select (backed by `/metadata` cuisines).
    - Price range slider (min/max).
    - Minimum rating slider (0–5).
    - Distance slider (optional).
    - Vegetarian-only switch.
    - Occasion dropdown (e.g., “date night”, “family dinner”, “team lunch”).
    - Free-text input (“Tell us more about what you’re looking for”).
  - On submit:
    - Builds a request payload aligned with Phase 2 (`UserQuery` fields).
    - Calls backend `POST /recommendations`.

- **PreferenceSummaryBar**:
  - Displays a compact natural-language summary of active filters (e.g., “Italian places in Indiranagar under ₹800, rating ≥ 4.0, good for dates”).
  - Provides quick chips to remove or tweak individual filters.

- **RecommendationList**:
  - Renders cards sorted as returned by the backend.
  - Each card shows:
    - Name, location, rating, price band, key cuisines.
    - Short LLM explanation snippet (1–2 lines).
    - Tag badges (e.g., “Budget friendly”, “High rating”, “Close to you”).
    - Actions: “Save”, “Not a good fit”, “More like this.”

- **RecommendationExplanationCard**:
  - Inside each restaurant card or detail panel:
    - **Structured explanation**:
      - Icons/text mapping to explicit factors:
        - “✓ Matches your cuisine: Italian”
        - “✓ Within your price range”
        - “✓ Rating 4.5 ≥ your minimum 4.0”
      - Derived directly from Explainability Objects in Phase 5.
    - **LLM explanation**:
      - Short paragraph from LLM (“This restaurant is a cozy Italian place in Koramangala, popular with couples, and fits your budget under ₹800.”).

- **FeedbackControls**:
  - For each recommendation:
    - “👍 Helpful”, “👎 Not relevant”, “Hide this place”.
  - Emits events to a feedback API (Phase 9) for future evaluation.

#### 7.4 How the UI Shows AI Reasoning

- **Request–Response Trace UI** (optional advanced panel):
  - Collapsible section labeled “How we generated these recommendations”.
  - Shows:
    - Summary of your input preferences as interpreted by the backend.
    - Key structured filters applied (as text/bullets).
    - High-level LLM role description (e.g., “The AI re-ranked 50 candidates to find the best 5 matches for you.”).
  - Does **not** expose raw prompts or internal IDs in production, but can in a developer/debug mode.

- **Per-Card Reasoning Chips**:
  - Chips like “Matches cuisine”, “Top rated”, “Best budget match” map back directly to:
    - `cuisine_match_score`
    - `rating`
    - price alignment
  - This connects Phase 3 features and Phase 5 explainability to a visual explanation.

#### 7.5 UI–Backend Interaction Flow

- **On Submit Preferences**:
  1. UI validates basic inputs (e.g., rating range).
  2. Sends JSON payload to `/recommendations` following Phase 2 schema.
  3. Shows loading state (skeleton cards).
  4. Receives response:
     - Recommended restaurants with:
       - Core fields (name, rating, cuisine, price band, etc.).
       - Explanation fields (structured reasons + LLM text).
       - Metadata about any relaxations of constraints.
  5. Renders `RecommendationList` and `RecommendationExplanationCard` components.

- **On Feedback**:
  - UI calls a feedback endpoint (e.g., `POST /feedback`) with:
    - User/session ID (if available).
    - Restaurant ID.
    - Feedback type (“thumbs_up”, “thumbs_down”, “hidden”).
    - Current query context hash/summary.
  - This feeds back into Phase 9 evaluation.

#### 7.6 States, Errors, and Transparency

- **States**:
  - Idle: shows last successful results or onboarding illustration.
  - Loading: skeleton cards and a message (“Finding restaurants that match your preferences…”).
  - Empty: human-readable explanation (“We couldn’t find results for your exact filters; try widening your price range or distance.”).

- **Errors**:
  - Backend/LLM failure:
    - UI falls back to deterministic explanations only, with a banner like:
      - “We’re temporarily showing recommendations without AI explanations due to a service issue.”
  - Validation errors:
    - Inline field messages (e.g., “Rating must be between 0 and 5.”) driven by the same rules as Phase 2.

