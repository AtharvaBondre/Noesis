# External skill ecosystem source inventory

This inventory normalizes the source-level evidence from my 2026-07-15 survey
of the agent skill ecosystem under the
[candidate normalization protocol](../experiments/candidate-normalization/protocol.md).
It inventories sources, not candidate skills. A repository, directory, standard,
scanner, or marketplace becomes a route to child review; it is not itself a
candidate row.

Candidate rows that cite `research:2026-07-15-external-ecosystem-survey` are my
own skill ideas from this survey. They rest on the sources below and have no
upstream source of their own.

The **observed claim or evidence** columns below summarize the survey notes and
may drift. The **Noesis treatment** columns are Noesis conclusions. Only the
later live-refresh section records browser observations, all made on
2026-07-15. Nothing here was re-checked for the public release.

## Classification and treatment

- **Primary:** an official first-party repository or documentation source.
- **Specialist:** a focused maintainer, workflow, or platform source with narrow
  domain value.
- **Discovery:** an index, leaderboard, mirror, catalog, or community collection.
- **Scanner-or-standard:** a normative specification or a tool used to inspect
  candidate safety and provenance.

Formal child review means selecting named children, pinning an immutable revision,
recording license and content hash, inspecting executable surfaces, and evaluating
behavior before acceptance. A pinned companion remains secondary to its canonical
source. Discovery-only sources must route to the exact upstream child. Quarantine
means advancement is blocked until the stated provenance, license, safety, or
reproducibility condition is resolved.

## Sources named for the survey

| Source | Class | Observed claim or evidence from the survey notes | Noesis treatment |
| --- | --- | --- | --- |
| [google/skills](https://github.com/google/skills) | primary | Official Google Cloud and GKE catalog; the gcloud material describes validation, project and location scoping, data reduction, denylisting, and discovery workflows. | Formal child review; use the live commit below as a pin candidate and review only relevant GCP or GKE children. |
| [UI Skills](https://www.ui-skills.com/) | discovery | Curated routing for UI, accessibility, motion, React, Shadcn, design, and visual-quality sources. | Discovery only; follow each canonical upstream and never inherit trust from the directory. |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | discovery | Community catalog with Composio-backed automation and many third-party links. | Discovery only; require an exact upstream, immutable revision, and license before child review. |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | specialist | Maintainer collection organized around test, review, and ship workflows, with substantial overlap with existing skills. | Pinned companion; perform collision review before any formal child review. |
| [Claude Python Skills API](https://platform.claude.com/docs/en/api/python/beta/skills) | primary | Official beta documentation for creating, listing, retrieving, and deleting skills. | Pinned reference only; record API version and date, and do not treat endpoints as skill candidates. |
| [Claude Python Skills Versions API](https://platform.claude.com/docs/en/api/python/beta/skills/versions) | primary | Official beta documentation for skill-version creation, listing, retrieval, content download, and deletion. | Pinned reference only; use for lifecycle design, not candidate extraction. |
| [antonbabenko/terraform-skill](https://github.com/antonbabenko/terraform-skill) | specialist | Maintainer Terraform workflow with diagnose-first behavior, safe state operations, testing, CI/CD, security, and cross-cloud references. | Pinned companion to the official HashiCorp source; formal child review requires comparative overlap and provenance checks. |
| [anthropics/skills](https://github.com/anthropics/skills) | primary | Official specification and template examples plus production document skills; licensing differs across child directories. | Formal child review per directory; quarantine any child whose source-available terms or reuse boundary is unresolved. |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | primary | Official web-development catalog covering React, design, writing, React Native, transitions, composition, deployment, and Vercel optimization. | Formal child review; pin the exact child revision and collision-check local frontend skills. |
| [BehiSecc/awesome-claude-skills](https://github.com/BehiSecc/awesome-claude-skills) | discovery | Broad community category coverage with links to third-party entries. | Discovery only; verify each canonical upstream independently. |
| [supabase/agent-skills](https://github.com/supabase/agent-skills) | primary | Official focused skills with versioned releases and a generated well-known index. | Formal child review; prefer release pins and verify generated-index lineage. |
| [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills) | discovery | The named route redirected to the large sickn33/agentic-awesome-skills mirror, which presents release-pinned installation and provenance claims. | Quarantine as a bulk source; use only for discovery, trace every child upstream, and never bulk-install. |
| [RubixKube custom tenant skills](https://docs.rubixkube.ai/concepts/skills#custom-tenant-skills) | specialist | Platform pattern using explicit allowed tools, normal mutation approvals, per-save versions, and rollback. | Pinned reference pattern; use for safety design and do not extract the documentation page as a skill. |
| [UI Skills: Shadcn](https://www.ui-skills.com/skills/shadcn-ui/shadcn/) | discovery | Directory page routes to the Shadcn project and describes project discovery, dry-run or diff updates, composition, and accessibility. | Discovery only and collision review; existing Shadcn capability overlap must be resolved at the canonical upstream. |
| [SkillsMP](https://skillsmp.com/) | discovery | Very large indexed collection of SKILL.md files with creator, repository, and occupation routing. | Discovery only; assume high duplication and uneven quality until exact upstream review. |
| [skills.sh](https://skills.sh/) | discovery | Install and activity rankings with links to canonical repositories. | Discovery only; rankings are secondary signals, never safety, license, or behavior evidence. |
| [Langfuse Agent Skill docs](https://langfuse.com/docs/api-and-data-platform/features/agent-skill) | specialist | Official Langfuse documentation routes to its skills and describes tracing, prompts, datasets, scores, CLI, MCP, and progressive disclosure. | Pinned companion and reference; formally review named children from the linked canonical repository. |
| [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills) | primary | Official early-development repository with tests; the survey found no root license file. | Quarantine until child-level license and immutable revision are established, then perform formal child review. |
| [LangChain Skills article](https://www.langchain.com/blog/langchain-skills) | primary | Official article reports a large task-success improvement and demonstrates normal drift between article and repository inventories. | Reference only; preserve the claim as source-reported and require independent reproduction before using it as evaluation evidence. |
| [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) | specialist | The named route redirected to the large affaan-m/ECC cross-harness system, which warns about unofficial mirrors. | Quarantine for selective study only; pin the canonical source and review individual children instead of importing the system. |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | discovery | Hand-curated map of the Claude Code ecosystem. | Discovery only; follow canonical child sources. |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | specialist | High-fidelity prototype, slide, and animation workflow with Playwright checks and feedback loops; dependencies and remote assets widen the review surface. | Quarantine pending dependency, remote-asset, and license review; allow only a controlled isolated pilot afterward. |
| [MCP Market Skills](https://mcpmarket.com/tools/skills) | discovery | Commercial marketplace whose skill pages can display popularity inherited from a parent repository. | Discovery only; ignore displayed popularity as skill-level usage and require canonical upstream provenance. |

## Additional high-signal sources

| Source | Class | Observed claim or evidence from the survey notes | Noesis treatment |
| --- | --- | --- | --- |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | scanner-or-standard | Normative open specification and documentation baseline with separate code and documentation licensing. | Pin as the format standard; use for compatibility checks, while reviewing any example child separately. |
| [openai/plugins](https://github.com/openai/plugins) | primary | Official current Codex plugin examples; the older openai/skills source is deprecated and licensing can vary by plugin. | Formal child review per plugin with an immutable pin and license check; treat deprecated material as reference only. |
| [aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws) | primary | Official AWS-supported skills and plugins with pinned MCP dependency guidance and DevSecOps or release workflows. | Formal child review; use as a pinned companion only when an AWS workstream needs the exact capability. |
| [microsoft/skills](https://github.com/microsoft/skills) | primary | Official Microsoft skill source covering Azure SDK and Foundry workflows. | Formal child review; pin named children and keep provider-specific behavior distinct. |
| [microsoft/azure-skills](https://github.com/microsoft/azure-skills) | primary | Official Azure architecture, deployment, diagnostics, cost, and MCP-backed workflows. | Formal child review; preserve Azure-specific safety and input boundaries. |
| [hashicorp/agent-skills](https://github.com/hashicorp/agent-skills) | primary | Official Terraform and Packer skills under MPL-2.0. | Pinned canonical companion; formally compare relevant children with the maintainer Terraform source. |
| [huggingface/skills](https://github.com/huggingface/skills) | primary | Official Hub, dataset, evaluation, serving, and SageMaker workflows under Apache-2.0. | Formal child review when a matching ML workflow exists; pin only the selected child lineage. |
| [NVIDIA/skills](https://github.com/NVIDIA/skills) | primary | Official mirrored catalog with a verification workflow and a code-versus-documentation license split. | Formal child review; trace mirrored children to upstream and quarantine unresolved license splits. |
| [cloudflare/skills](https://github.com/cloudflare/skills) | primary | Official Workers, Agents SDK, Durable Objects, Wrangler, sandbox, MCP, and web-performance workflows. | Formal child review only for a matching Cloudflare need; preserve product-specific boundaries. |
| [mongodb/agent-skills](https://github.com/mongodb/agent-skills) | primary | Official MongoDB platform-specific catalog. | Formal child review only for a named MongoDB use case; otherwise retain as a pinned discovery route. |
| [elastic/agent-skills](https://github.com/elastic/agent-skills) | primary | Official Elastic platform-specific catalog. | Formal child review only for a named Elastic use case; otherwise retain as a pinned discovery route. |
| [getsentry/skills](https://github.com/getsentry/skills) | primary | Official Sentry platform-specific catalog. | Formal child review only for a named Sentry use case; collision-check existing observability workflows. |
| [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | scanner-or-standard | Static and optional semantic scanner with categorized patterns and SARIF output. | Pin as an isolated scanner companion; scanner findings inform human review and never establish acceptance alone. |
| [snyk/agent-scan](https://github.com/snyk/agent-scan) | scanner-or-standard | Agent, MCP, and skill inventory and security scanner; MCP discovery can activate configured commands. | Quarantine execution until isolated; pin the scanner and scan untrusted MCP configuration only in a sandbox. |
| [cisco-ai-defense/skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) | scanner-or-standard | Multi-engine scanner with CI support, dataflow analysis, stated limitations, and a human-review requirement. | Pin as an isolated scanner companion; retain human review and do not equate a clean scan with safe behavior. |

## Live refresh on 2026-07-15

### Observed facts

- All 23 named destinations were attempted; 22 resolved directly.
- The old `blog.langchain.com` URL produced a blank page. The canonical
  [LangChain Skills article](https://www.langchain.com/blog/langchain-skills)
  resolved with title and H1 `LangChain Skills`; its description reported task
  success increasing from 29% to 95%.
- [google/skills](https://github.com/google/skills) showed latest commit
  `4ce85f5cd2b1b5b17add0836a669d1119f4745d6` on 2026-07-15, 14.8k stars,
  Apache-2.0 licensing, and active development.
- [MCP Market Skills](https://mcpmarket.com/tools/skills) showed 293,523 skills.
  Its Netmiko SSH Automation page displayed 214,597 GitHub stars inherited from
  `affaan-m/ECC`.

### Noesis conclusions

- The canonical LangChain URL replaces the blank legacy route for future
  refreshes. The 29%-to-95% result remains an observed source claim, not an
  independently reproduced Noesis result.
- The refreshed Google repository is a high-signal primary source, but its live
  commit and license do not bypass formal child review.
- MCP Market totals are discovery metadata. Inherited parent-repository stars
  are not skill-level usage evidence and must not affect acceptance ranking.
