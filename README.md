# CareerTwin AI (FREE version)

**Digital Twin + Multi-Agent Career Planner.** API venaam, key venaam, internet venaam, bana venaam.
Python mattum podhum.

## Run panna (3 steps)

1. `careertwin.py` file-ah oru folder-la vainga (eg: `C:\careertwin`)
2. Antha folder-la address bar-la `cmd` type panni Enter
3. `python careertwin.py`

Menu varum. Muthalla **8** (demo data) type panni paarunga, apram **6** (dashboard).

## Menu

| Option | Enna pannum |
|---|---|
| 1 | Profile create (peru, goal, months, daily hours, skills) |
| 2 | Plan paarkka |
| 3 | Weekly progress log pannina, system **auto re-plan** pannum |
| 4 | What-if simulation ("dhinamum 6 hrs padicha chance evlo?") |
| 5 | Research Agent: topic search + free resources |
| 6 | HTML dashboard (browser-la open aagum) |
| 7 | Calendar (.ics) file, Google Calendar-la import pannalam |
| 8 | Demo data load (viva-ku) |

## 6 Agents

| Agent | Velai |
|---|---|
| Planner | Goal-ah weekly plan-ah break pannum, skill dependency order-la |
| Researcher | Knowledge base-la keyword search, free resources suggest pannum |
| Predictor | Success probability kanakkidum (explainable formula) |
| Evaluator | Planned vs actual compare, behind / burnout detect |
| Recommender | Next best action, "evlo hrs/day venum" sollum |
| Execution | Plan-ah calendar events-ah maathum |

Orchestrator ella agents-yum order-la run panni, ovvoru agent-oda message-yum "Agent activity log"-la kaattum
(explainability).

**Feedback loop:** progress log -> Evaluator -> Predictor -> Planner re-plan -> Digital Twin update.

## Predictor eppadi velai seiyum

```
available = weeks_left x 6 days x daily_hours
effective = available x consistency      (consistency = last 4 weeks adherence)
ratio     = effective / needed_hours
probability = 1 / (1 + e^(-5 x (ratio - 0.95)))
```

## Honest limitations (report-la ezhuthunga, examiner-ku nalla impression)

- Probability **heuristic formula**, trained ML model illa. Real user data serndha piragu, regression / XGBoost
  model-ah replace pannalam (Future Scope).
- Skill hours estimates **average values**. Ovvoru manushanukkum maarum.
- Researcher agent offline knowledge base use pannuthu. Future-la web search / RAG add pannalam.
- "Theriyum" nu sonna skill-ku 70% mudinjathu-nu assume pannuthu. Future-la quiz-based assessment add pannalam.

## Future Scope (report-ku)

1. LLM integration (open-source model, free-ah local-la) natural language plan explanation-ku
2. Trained prediction model (real progress data-la)
3. Web / mobile UI (Streamlit, React)
4. Voice interface
5. More roles and skills in knowledge base

## Viva-la sollunga

"Naan oru Digital Twin-ah (user skills, time, consistency) create panni, 6 specialised agents mathiri
orchestrate pannirukken. System feedback loop-la plan-ah auto-matic-ah adapt pannum, probability-ku
explanation tharum. LLM cost illama local-ah run aagum, so privacy-yum safe."
