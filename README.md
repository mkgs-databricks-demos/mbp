# mbp
Matt's Best Practices for Working with Databricks

| Folder | Topic |
|---|---|
| [workspace-architecture](workspace-architecture/docs/document.md) | Enterprise workspace architecture and governance reference: environments, Unity Catalog, storage, identity, networking, compute, CI/CD overview, DR |
| [developer-user-isolation-in-uc](developer-user-isolation-in-uc/docs/uc-naming-convention-reference.md) | Unity Catalog naming convention per environment, developer schema isolation, zero-hardcoding rule, grants |
| [sdlc-best-practices](sdlc-best-practices/README.md) | SDLC deep dive with Declarative Automation Bundles and GitHub Actions, including a complete example bundle and a bundle vs Terraform vs REST API comparison |
| [genie-build-waves](genie-build-waves) | Bundle for orchestrating parallel build waves |
| [unity-gateway](unity-gateway/README.md) | Registering and governing external MCP servers in Unity Gateway: auth options, permissions, invocation, pitfalls. Includes a Robinhood MCP example (proxy app for providers that only accept a loopback OAuth redirect) and a builder Genie One MCP pattern (design in a production Genie One, build in a development workspace) |
| [genie-ontology-modeled-knowledge-sdk](genie-ontology-modeled-knowledge-sdk/README.md) | SDK for automating Genie Ontology standup: metric view synthesis and registration, Genie Agent curation, UC Pages and tuning, run with genie-build-waves and Declarative Automation Bundles |

Suggested reading order: workspace architecture, then UC naming, then SDLC best practices.
