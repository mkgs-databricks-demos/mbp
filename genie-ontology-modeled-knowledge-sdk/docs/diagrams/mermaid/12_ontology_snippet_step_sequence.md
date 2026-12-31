# Ontology Snippet Step (Build 3b session 04o, proposed)

```mermaid
sequenceDiagram
    participant Sess as Session 04o
    participant Files as Project files
    participant MCP as Genie One MCP server
    participant UO as Unity Ontology

    Sess->>Files: read domain_context, context merge, data model summary
    Sess->>Sess: build at most 40 probe questions
    alt CMK workspace or MCP unavailable
        Sess->>Files: write ontology_snippets.md with not triggered reason
    else snippets available
        Sess->>MCP: ontology_list_domains
        MCP->>UO: list domains visible to the run-as identity
        UO-->>Sess: domains
        loop each probe question
            Sess->>MCP: ontology_search with the question
            MCP->>UO: rank snippets and pages for the caller
            UO-->>Sess: snippets plus page titles, descriptions, synonyms
        end
        loop each distinct page or asset, at most 25
            Sess->>MCP: ontology_get_asset_info
            UO-->>Sess: page content or asset details
        end
        Sess->>Files: verify each candidate against EDA columns and joins
        Sess->>Files: write ontology_snippets.md with verification state and consumer
    end
```

Read-only: `ontology_create_page` and `ontology_submit_feedback` are not called. Results are scoped to the run-as identity's permissions. Consumers: session 05 (metric view synthesis, verified rows only), 07 (Pages), 07b (wikis). See [L300-O2 outline](../../design/L300-O2-ontology-snippet-step.outline.DRAFT.md).
