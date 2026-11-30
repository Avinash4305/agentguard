# AgentGuard

A security firewall between autonomous AI agents and their tools. Before a tool call runs,
AgentGuard decides ALLOW / RESTRICT / ASK_HUMAN / BLOCK with explainable reasons.

## Architecture
Agent script -> Spring Boot backend (:8080) -> ML service (:8001) and Scanner service (:8002) -> Lab API (:8003)

See docs/CONTRACTS.md for all JSON formats.

## Team and ownership
| Folder | Owner |
|---|---|
| backend/ | Avinash |
| ml-service/ | Vamsi Krishna |
| scanner-service/, docs/ | Amjad Ali |

Only edit your own folder.

## Git workflow
1. `git checkout main && git pull`
2. `git checkout -b <area>/<task>` (example: `ml/intent-classifier`)
3. Work, then: `git add . && git commit -m "message"`
4. `git push -u origin <area>/<task>`
5. Open a Pull Request on GitHub and tag the lead.

**Never push directly to main.**

## Run everything
| Task | Mac | Windows |
|---|---|---|
| Create venv | python3.11 -m venv venv | py -3.11 -m venv venv |
| Activate | source venv/bin/activate | venv\Scripts\activate |
| Install | pip install -r requirements.txt | same |

Start order: lab API (8003), scanner (8002), ML (8001), backend (8080).
Each folder's README has its exact run command.
