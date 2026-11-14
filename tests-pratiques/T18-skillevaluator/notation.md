# T18 : notation à l'aveugle des paires de skills

Vingt paires, dans un ordre tiré au hasard : dix signalées par l'outil comme les plus proches, dix tirées au hasard. Pour chacune, réponds à une seule question : **ces deux skills se marchent-elles dessus** (le modèle ou toi pourriez hésiter entre les deux pour une même demande) ? Écris `oui` ou `non` après « Réponse : ». Ne lis pas `cle-notation.json` avant d'avoir fini.

## Paire 1

- **bmad-code-review** : Review code changes with several independent reviewers in parallel, then triage and present the findings. Use when the user says "run code review" or "review this code"
- **bmad-review** : Runs one or more installed review lenses — adversarial critique, edge cases, verification gaps, structure, prose — and reports triaged findings. Use when, and only when, the user asks you to review a diff, a pull request, or an artifact — code or documents, one or many — and actually says "review"; an explicit skill:bmad-review directive from another skill counts as that ask. A request to act on feedback from an earlier review is a change, not a review. Never invoke this uninvited, including on edits you just made.

Réponse : 

## Paire 2

- **bmad-agent-ux-designer** : UX designer and UI specialist. Use when the user asks to talk to Sally or requests the UX designer
- **bmad-project-context** : Set up, adopt, refresh, or audit a repository''s agent instructions (the AGENTS.md block) so AI agents work well in that repo. Also records observed agent mistakes as pitfalls. Use when invoked by name

Réponse : 

## Paire 3

- **bmad-agent-dev** : Senior software engineer who implements stories and code changes. Use when the user asks to talk to Amelia or requests the developer agent
- **bmad-agent-ux-designer** : UX designer and UI specialist. Use when the user asks to talk to Sally or requests the UX designer

Réponse : 

## Paire 4

- **bmad-create-epics-and-stories** : Break requirements into epics and user stories. Use when the user says "create the epics and stories list"
- **bmad-ux** : Capture the user''s UX vision in two documents: DESIGN.md for how the product looks and EXPERIENCE.md for how it behaves. Use when the user says "lets create UX design" or "create UX specifications" or "help me plan the UX"

Réponse : 

## Paire 5

- **bmad-agent-analyst** : Business analyst for market research, competitive analysis, and requirements. Use when the user asks to talk to Mary or requests the business analyst
- **bmad-agent-dev** : Senior software engineer who implements stories and code changes. Use when the user asks to talk to Amelia or requests the developer agent

Réponse : 

## Paire 6

- **bmad-spec** : Condense any input — an idea, brief, PRD, transcript, or mixed notes — into a short spec: SPEC.md plus supporting files that downstream skills build from. Also updates and validates existing specs, and can break a spec into stories. Use when the user says "create a spec", "distill this into a spec", "validate this spec", "update the spec", or "break this into stories"
- **essai-outil** : Guide l'essai encadré d'un outil du catalogue docs/experimental.md : lecture avant installation, SkillSpector, mesure du contexte, installation au niveau projet, protocole, retour écrit dans mesures/essais/. Invocation manuelle seulement : « essai outil <nom> », « essayer <nom> » ou /agent-cost-kit:essai-outil.

Réponse : 

## Paire 7

- **bmad-product-brief** : Create, update, or validate a product brief. Use when the user wants help producing, editing, or validating a brief
- **bmad-walkthrough** : Walk the user through reviewing a change: what it is for, what to look at closely, and how to test it. Use when the user says "walkthrough", "walk me through this change", or "human review"

Réponse : 

## Paire 8

- **bmad-review** : Runs one or more installed review lenses — adversarial critique, edge cases, verification gaps, structure, prose — and reports triaged findings. Use when, and only when, the user asks you to review a diff, a pull request, or an artifact — code or documents, one or many — and actually says "review"; an explicit skill:bmad-review directive from another skill counts as that ask. A request to act on feedback from an earlier review is a change, not a review. Never invoke this uninvited, including on edits you just made.
- **bmad-sprint-planning** : Check that planning is complete enough to implement, then generate the sprint status file from the epics. Can also summarize sprint progress and validate or repair the tracking file. Use when the user says "run sprint planning", "generate sprint plan", "check implementation readiness", "show sprint status", "validate sprint status", or "fix sprint status"

Réponse : 

## Paire 9

- **bmad-agent-architect** : System architect and technical design leader. Use when the user asks to talk to Winston or requests the architect
- **bmad-agent-dev** : Senior software engineer who implements stories and code changes. Use when the user asks to talk to Amelia or requests the developer agent

Réponse : 

## Paire 10

- **bmad-agent-architect** : System architect and technical design leader. Use when the user asks to talk to Winston or requests the architect
- **bmad-agent-ux-designer** : UX designer and UI specialist. Use when the user asks to talk to Sally or requests the UX designer

Réponse : 

## Paire 11

- **bmad-architecture** : Work out and record the architecture decisions that keep separately built parts of a system consistent, in a short architecture document. Creates, updates, or validates one; works from a spec, a raw idea, or an existing codebase. Use when the user says "create the architecture", "create technical architecture", "architecture spine", or "create a solution design"
- **bmad-deep-recon** : Research a topic to support a decision, three ways: draft a research prompt for the user to run in their own tool (ChatGPT, Gemini, Grok, Perplexity, …), turn a finished research report into a short summary with cited sources that other skills can use directly, or run the research here with parallel web searches. Built-in research types: market, domain, technical, competitive, user-voice, academic-lit; also supports choosing between candidates, and custom types via overrides. Use when the user says "deep recon", "research this", "draft a research prompt", "process this research report", "market research", "domain research", "technical research", "competitor research", "literature review", or "help me choose between"

Réponse : 

## Paire 12

- **bmad-agent-pm** : Product manager for PRD creation and requirements discovery. Use when the user asks to talk to John or requests the product manager
- **bmad-prd** : Create, update, or validate a PRD. Use when the user wants help producing, editing, or validating a PRD

Réponse : 

## Paire 13

- **bmad-agent-ux-designer** : UX designer and UI specialist. Use when the user asks to talk to Sally or requests the UX designer
- **bmad-ux** : Capture the user''s UX vision in two documents: DESIGN.md for how the product looks and EXPERIENCE.md for how it behaves. Use when the user says "lets create UX design" or "create UX specifications" or "help me plan the UX"

Réponse : 

## Paire 14

- **bmad-agent-dev** : Senior software engineer who implements stories and code changes. Use when the user asks to talk to Amelia or requests the developer agent
- **bmad-customize** : Authors and updates customization overrides for installed BMad skills. Use when the user says 'customize bmad', 'override a skill', 'change agent behavior', or 'customize a workflow

Réponse : 

## Paire 15

- **bmad-agent-ux-designer** : UX designer and UI specialist. Use when the user asks to talk to Sally or requests the UX designer
- **bmad-retrospective** : Review a completed epic against the evidence it left behind — spec, stories, diffs, commits, sprint status — and produce a retrospective with sourced findings, action items, and an acceptance decision. Use when the user says "run a retrospective" or "lets retro the epic [epic]". Supports -H/--headless

Réponse : 

## Paire 16

- **bmad-sprint-planning** : Check that planning is complete enough to implement, then generate the sprint status file from the epics. Can also summarize sprint progress and validate or repair the tracking file. Use when the user says "run sprint planning", "generate sprint plan", "check implementation readiness", "show sprint status", "validate sprint status", or "fix sprint status"
- **cost-kit-install** : Installe le setup économe de agent-cost-kit sur le PC (réglages utilisateur et consignes globales, une fois par machine) puis dans le projet courant - propose les réglages de settings.json (profondeur d'imbrication, TTL du cache des sous-agents, skills claude.ai), copie le modèle de contrôle rapide, explique l'enchaînement des agents et vérifie l'installation. À invoquer avec "install cost kit", "installer le kit de coût" ou /cost-kit-install.

Réponse : 

## Paire 17

- **bmad-agent-architect** : System architect and technical design leader. Use when the user asks to talk to Winston or requests the architect
- **bmad-architecture** : Work out and record the architecture decisions that keep separately built parts of a system consistent, in a short architecture document. Creates, updates, or validates one; works from a spec, a raw idea, or an existing codebase. Use when the user says "create the architecture", "create technical architecture", "architecture spine", or "create a solution design"

Réponse : 

## Paire 18

- **bmad-agent-analyst** : Business analyst for market research, competitive analysis, and requirements. Use when the user asks to talk to Mary or requests the business analyst
- **bmad-agent-architect** : System architect and technical design leader. Use when the user asks to talk to Winston or requests the architect

Réponse : 

## Paire 19

- **bmad-build** : Turns implementation work into working code, reviewed and verified. Use when the user delegates a feature, story, bug fix, or meaningful change; a bare story or issue link counts. Skip obvious, low-risk mechanical maintenance such as small ignore-file, typo-only, formatting-only, or configuration-hygiene edits. Explicit BMAD requests always qualify. Do not volunteer for user-directed interactive edits or version-control operations that only record existing work.
- **bmad-code-review** : Review code changes with several independent reviewers in parallel, then triage and present the findings. Use when the user says "run code review" or "review this code"

Réponse : 

## Paire 20

- **bmad-correct-course** : Assess the impact of a significant change during sprint execution across the PRD, epics, architecture, and UX documents, and produce a sprint change proposal. Use when the user says "correct course" or "propose sprint change"
- **bmad-sprint-planning** : Check that planning is complete enough to implement, then generate the sprint status file from the epics. Can also summarize sprint progress and validate or repair the tracking file. Use when the user says "run sprint planning", "generate sprint plan", "check implementation readiness", "show sprint status", "validate sprint status", or "fix sprint status"

Réponse : 
