# Scale-out Discovery Waves (Build 3b, proposed)

```mermaid
flowchart LR
    subgraph W0["Wave 0 - Inputs Check"]
        S01["Session 01<br/>inputs report<br/>count in-scope assets N and files F<br/>write shard plan"]
        SP[("docs/inputs/shards/<br/>eda_shards.json<br/>context_shards.json")]
        S01 --> SP
    end

    subgraph W1["Wave 1 - Discovery, concurrency = max_concurrent_sessions (default 20)"]
        S02["02 Domain research"]
        subgraph EDA["Deep EDA slots"]
            E1["04-01<br/>shard 1"]
            E2["04-02<br/>shard 2"]
            EN["04-20<br/>shard 20 or<br/>not triggered"]
        end
        subgraph CTX["Context slots, per file"]
            C1["03-01<br/>files of slot 1"]
            CN["03-20<br/>files or<br/>not triggered"]
        end
    end

    subgraph W1B["Wave 1b - Merges"]
        M4["04m EDA merge<br/>cross-shard joins verified<br/>data_model_summary.md"]
        M3["03m Context merge<br/>00_source_inventory.md<br/>glossary candidates deduped"]
    end

    subgraph W1C["Wave 1c - Unity Ontology snippets"]
        O4["04o Snippet retrieval<br/>Unity Ontology MCP tools<br/>docs/context/ontology_snippets.md"]
    end

    W2["Wave 2<br/>05 metric view synthesis"]
    W4["Wave 4<br/>07 Pages, 07b wikis, 08 agents"]

    SP --> E1
    SP --> E2
    SP --> EN
    SP --> C1
    SP --> CN
    E1 --> M4
    E2 --> M4
    EN --> M4
    C1 --> M3
    CN --> M3
    S02 --> O4
    M4 --> O4
    M3 --> O4
    M4 --> W2
    M3 --> W2
    O4 -->|verified candidate paths| W2
    O4 -->|Page and wiki candidates| W4
```

Shard rule: with `N <= shard_size x max_concurrent_sessions` (defaults 30 x 20 = 600) each shard holds at most `shard_size` assets; above that the shard size becomes `ceil(N / max_concurrent_sessions)`. Slots are rendered at scaffold time because a manifest cannot add sessions at run time; an empty slot ends `pass` with `not triggered: no shard assigned`. Each wave sets `timeout_minutes` for one shard, and every gate checks every shard. See [L200-O outline](../../design/L200-O-scale-out-discovery.outline.DRAFT.md) and [research](../../research/2026-12-31_scale-out-discovery-limits.md).
