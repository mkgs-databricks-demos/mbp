# SDK Architecture Overview

```mermaid
graph TB
    subgraph Inputs
        CAT[Source Catalogs/Schemas/Tables]
        VOL[Supplemental Volume Dirs]
        DASH[Native BI Import Output<br/>bi_import_dirs]
        CTX[Domain Context String]
        REPO[Workspace Repo Path]
        FEAT[features / regulated_domain]
    end

    subgraph "Genie Build Waves (Orchestration)"
        W0[Wave 0<br/>Init & Scaffold]
        W1[Wave 1<br/>Domain Research]
        W2[Wave 2<br/>Context Extraction]
        W3[Wave 3<br/>Deep EDA]
        W4[Wave 4<br/>MV Synthesis]
        W5[Wave 5<br/>MV Registration]
        W52[Wave 5.2<br/>UC Relationships]
        W55[Wave 5.5<br/>Pages Registration]
        W56[Wave 5.6<br/>UC Wikis]
        W6[Wave 6<br/>Agent + Dashboard Curation]
        W7[Wave 7<br/>Agent + Dashboard Deployment]
        W75[Wave 7.5<br/>Benchmark Authoring]
        W8[Wave 8<br/>Tuning]
        W85[Wave 8.5<br/>Preview Recommendations]
    end

    subgraph "DAB 1: Metric Views"
        MV_YAML[Parameterized<br/>YAML Files]
        MANIFEST[manifest.json]
        REL_YML[relationships/domain.yml]
        FOREACH[forEach Task]
        REG[CREATE OR REPLACE VIEW<br/>WITH METRICS]
        RELTASK[register_relationships<br/>gated by enable_mv_relationships]
    end

    subgraph "DAB 2: Genie Agents"
        GS_JSON[.geniespace.json]
        GS_RES[genie_spaces Resource]
        DASH_JSON[Companion Dashboard<br/>.lvdash.json]
        DEPLOY[Agent + Dashboard Deployment]
    end

    PREV[docs/previews/<br/>capabilities.json + suggest files]

    subgraph "Unity Catalog"
        MV_UC[Registered<br/>Metric Views]
        PAGES[UC Pages]
        AGENTS[Genie Agents<br/>+ routers]
        UCREL[MV Relationships]
        WIKI[UC Wikis]
        AIBI[AI/BI Dashboard]
    end

    CAT --> W0
    VOL --> W2
    DASH --> W2
    CTX --> W1
    REPO --> W0
    FEAT --> W0

    W0 --> W1 --> W2 --> W3 --> W4 --> W5 --> W52 --> W55 --> W56 --> W6 --> W7 --> W75 --> W8 --> W85
    W0 -->|probe| PREV
    W85 -->|RECOMMENDATIONS.md| PREV

    W4 --> MV_YAML
    MV_YAML --> MANIFEST
    MANIFEST --> FOREACH
    FOREACH --> REG
    REG --> MV_UC
    W4 --> REL_YML
    REL_YML --> RELTASK
    RELTASK --> UCREL
    REL_YML --> DASH_JSON

    W55 --> PAGES
    W56 --> WIKI

    W6 --> GS_JSON
    GS_JSON --> GS_RES
    GS_RES --> DEPLOY
    DEPLOY --> AGENTS
    W6 --> DASH_JSON
    DASH_JSON --> DEPLOY
    DEPLOY --> AIBI
```

Build 2 (SDK 0.2.x): native BI import seed, relationship model, UC relationships, wikis, companion dashboard, routers and preview gating. See [L100](../../design/L100-genie-ontology-modeled-knowledge-sdk.md) and [Diagram 06](06_feature_tiers_and_flags.md). The SVG and HTML renders in `docs/diagrams/` were not regenerated for build 2.
