"""
CareerTwin AI - Digital Twin + Multi-Agent Career Planner
100% FREE: API venaam, key venaam, internet venaam. Python mattum podhum.

Run: python careertwin.py
"""
import html
import json
import math
import os
import re
import webbrowser
from datetime import date, datetime, timedelta, timezone

DATA_FILE = "careertwin_data.json"
DAYS_PER_WEEK = 6          # 1 rest day
WEEKS_PER_MONTH = 4.345
KNOWN_CREDIT = 0.7         # theriyum-nu sonna skill-la 70% mudinjathu-nu eduthukkurom

# ======================================================================
# KNOWLEDGE BASE (Researcher Agent idha use pannum)
# ======================================================================
SKILLS = {
    "python": {"hours": 40, "task": "Solve 3 small problems daily + build one mini script",
               "project": "Mini project: CLI expense tracker",
               "resources": ["Python official tutorial (python.org)", "Kaggle Learn: Python"]},
    "git": {"hours": 10, "task": "Practice commit, branch, merge on a small repo",
            "project": "Push all your projects to GitHub",
            "resources": ["Git official book (git-scm.com/book)", "GitHub Skills"]},
    "numpy/pandas": {"hours": 30, "task": "Clean and analyse one dataset per day",
                     "project": "Mini project: analyse a Kaggle dataset",
                     "resources": ["Kaggle Learn: Pandas", "pandas official user guide"]},
    "statistics": {"hours": 30, "task": "Study one concept + solve 5 problems",
                   "project": "Mini project: A/B test analysis on sample data",
                   "resources": ["Khan Academy Statistics", "StatQuest (YouTube)"]},
    "sql": {"hours": 25, "task": "Write 10 queries daily on a practice database",
            "project": "Mini project: sales database report queries",
            "resources": ["SQLBolt", "Mode SQL Tutorial"]},
    "data visualization": {"hours": 15, "task": "Recreate one chart daily (matplotlib/seaborn)",
                           "project": "Mini project: dashboard of a public dataset",
                           "resources": ["Kaggle Learn: Data Visualization", "matplotlib gallery"]},
    "machine learning": {"hours": 60, "task": "One algorithm per day: theory + scikit-learn code",
                         "project": "Project: predictive model with full evaluation report",
                         "resources": ["scikit-learn user guide", "Andrew Ng ML Specialization (audit)", "Kaggle Learn: Intro to ML"]},
    "deep learning": {"hours": 60, "task": "Build and train one small neural network per week",
                      "project": "Project: image classifier (PyTorch/TensorFlow)",
                      "resources": ["fast.ai Practical Deep Learning", "PyTorch official tutorials"]},
    "llms & prompt engineering": {"hours": 30, "task": "Experiment with prompts and structured outputs",
                                  "project": "Mini project: text summariser using an open model",
                                  "resources": ["Hugging Face course", "Prompt engineering guides (docs of model providers)"]},
    "rag": {"hours": 30, "task": "Build retrieval step: chunk, embed, search",
            "project": "Project: question-answering over your own notes (RAG)",
            "resources": ["Hugging Face NLP course", "ChromaDB / FAISS documentation"]},
    "ai agents": {"hours": 30, "task": "Design agent roles + tool calling flow",
                  "project": "Project: multi-agent workflow (planner + researcher + critic)",
                  "resources": ["LangGraph documentation", "CrewAI documentation"]},
    "fastapi": {"hours": 20, "task": "Build one endpoint per day with validation",
                "project": "Mini project: serve a model through a REST API",
                "resources": ["FastAPI official tutorial"]},
    "mlops & deployment": {"hours": 35, "task": "Dockerize + deploy one model",
                           "project": "Project: deploy your model with Docker + CI",
                           "resources": ["Docker getting started", "Made With ML (MLOps)"]},
    "html/css/javascript": {"hours": 50, "task": "Rebuild one real web page daily",
                            "project": "Mini project: personal portfolio site",
                            "resources": ["MDN Web Docs", "freeCodeCamp Responsive Web Design"]},
    "react": {"hours": 40, "task": "Build one component daily, then combine",
              "project": "Project: task manager web app",
              "resources": ["React official docs (react.dev)"]},
}

ROLES = {
    "ai engineer": ["python", "git", "numpy/pandas", "statistics", "machine learning", "deep learning",
                    "llms & prompt engineering", "rag", "ai agents", "fastapi", "mlops & deployment"],
    "ml engineer": ["python", "git", "numpy/pandas", "statistics", "sql", "machine learning",
                    "deep learning", "fastapi", "mlops & deployment"],
    "data scientist": ["python", "numpy/pandas", "statistics", "sql", "data visualization",
                       "machine learning", "deep learning"],
    "data analyst": ["sql", "python", "numpy/pandas", "statistics", "data visualization"],
    "web developer": ["git", "html/css/javascript", "react", "python", "fastapi", "sql"],
}

ALIASES = {
    "ml": "machine learning", "dl": "deep learning", "pandas": "numpy/pandas", "numpy": "numpy/pandas",
    "js": "html/css/javascript", "javascript": "html/css/javascript", "html": "html/css/javascript",
    "css": "html/css/javascript", "llm": "llms & prompt engineering", "llms": "llms & prompt engineering",
    "prompt engineering": "llms & prompt engineering", "stats": "statistics", "data viz": "data visualization",
    "mlops": "mlops & deployment", "deployment": "mlops & deployment", "agents": "ai agents",
    "neural networks": "deep learning",
}


def resolve_role(goal):
    g = goal.lower()
    for r in ROLES:
        if r in g:
            return r
    if "data scien" in g:
        return "data scientist"
    if "analyst" in g:
        return "data analyst"
    if re.search(r"web|full ?stack|front ?end|react", g):
        return "web developer"
    if re.search(r"\bml\b|machine", g):
        return "ml engineer"
    return "ai engineer"


def normalize_skill(text):
    t = text.lower().strip()
    if not t:
        return None
    if t in SKILLS:
        return t
    if t in ALIASES:
        return ALIASES[t]
    if len(t) >= 4:
        for name in SKILLS:
            if t in name or name in t:
                return name
    return None


# ======================================================================
# AGENTS
# ======================================================================
class PlannerAgent:
    """Goal-ah weekly plan-ah break pannum."""

    @staticmethod
    def build(twin, hours_done, start_week, daily):
        known = set(twin["skills"])
        remaining = []
        for s in ROLES[twin["role"]]:
            h = SKILLS[s]["hours"] * ((1 - KNOWN_CREDIT) if s in known else 1)
            remaining.append([s, h])
        left = hours_done                     # ippo varaikkum padicha hours-ah order-la kazhikkurom
        for item in remaining:
            take = min(item[1], left)
            item[1] -= take
            left -= take
        queue = [r for r in remaining if r[1] > 0.01]
        needed = sum(h for _, h in queue)
        cap = daily * DAYS_PER_WEEK
        weeks, w = [], start_week
        while queue and len(weeks) < 200:
            room, hours, focus, finished = cap, 0.0, [], []
            while queue and room > 0.01:
                s, h = queue[0]
                take = min(h, room)
                queue[0][1] -= take
                room -= take
                hours += take
                if s not in focus:
                    focus.append(s)
                if queue[0][1] <= 0.01:
                    finished.append(s)
                    queue.pop(0)
            weeks.append({"week": w, "focus": focus, "hours": round(hours, 1),
                          "task": SKILLS[focus[0]]["task"],
                          "milestones": [SKILLS[s]["project"] for s in finished]})
            w += 1
        missing = [s for s in ROLES[twin["role"]] if s not in known]
        return {"weeks": weeks, "needed_hours": round(needed, 1), "missing": missing}


class ResearcherAgent:
    """Knowledge base-la resources thedum (offline RAG-style keyword search)."""

    @staticmethod
    def find(skill):
        return SKILLS.get(skill, {}).get("resources", [])

    @staticmethod
    def search(query, top=3):
        q = set(re.findall(r"[a-z0-9+#]+", query.lower()))
        scored = []
        for name, d in SKILLS.items():
            text = " ".join([name, d["task"], d["project"]] + d["resources"]).lower()
            words = set(re.findall(r"[a-z0-9+#]+", text))
            score = len(q & words)
            if score:
                scored.append((score, name))
        scored.sort(reverse=True)
        return [n for _, n in scored[:top]]


class EvaluatorAgent:
    """Progress check pannum, behind-a irundha detect pannum."""

    @staticmethod
    def evaluate(progress):
        if not progress:
            return {"status": "No data yet", "consistency": 0.75, "adherence": None,
                    "burnout": False, "trend": "n/a",
                    "note": "Weekly progress log pannunga, appo accurate-a evaluate pannuven."}
        ratios = [min(p["actual"] / p["planned"], 1.0) if p["planned"] > 0 else 0.0 for p in progress]
        recent = ratios[-4:]
        adherence = sum(recent) / len(recent)
        if adherence >= 0.85:
            status = "On track"
        elif adherence >= 0.6:
            status = "Slightly behind"
        else:
            status = "Behind"
        trend = "steady"
        if len(ratios) >= 2:
            diff = ratios[-1] - ratios[-2]
            trend = "improving" if diff > 0.05 else "declining" if diff < -0.05 else "steady"
        burnout = (len(progress) >= 2 and
                   all(p["planned"] > 0 and p["actual"] > 1.3 * p["planned"] for p in progress[-2:]))
        return {"status": status, "consistency": max(0.2, adherence), "adherence": round(adherence * 100),
                "burnout": burnout, "trend": trend,
                "note": f"Last {len(recent)} week(s) adherence {round(adherence * 100)}%, trend {trend}."}


class PredictorAgent:
    """Success probability kanakkidum (explainable formula)."""

    @staticmethod
    def predict(needed, weeks_left, daily, consistency):
        available = weeks_left * DAYS_PER_WEEK * daily
        effective = available * consistency
        if needed <= 0:
            return {"prob": 98.0, "ratio": 9.9, "available": available, "effective": effective,
                    "required_daily": 0.0, "why": "Ella skills-um mudinjiduchi."}
        ratio = effective / needed
        prob = 100 / (1 + math.exp(-5 * (ratio - 0.95)))
        prob = max(2.0, min(98.0, prob))
        target_ratio = 0.95 + math.log(4) / 5      # ~80% probability-ku thevaiyaana ratio
        denom = weeks_left * DAYS_PER_WEEK * consistency
        required_daily = round(target_ratio * needed / denom, 1) if denom > 0 else None
        why = (f"Thevaiyaana neram {round(needed)} hrs. Ungaluku kidaikkura effective neram "
               f"{round(effective)} hrs ({weeks_left} weeks x {DAYS_PER_WEEK} days x {daily} hrs x "
               f"consistency {round(consistency * 100)}%). Ratio {ratio:.2f} => {prob:.0f}% chance.")
        return {"prob": round(prob, 1), "ratio": round(ratio, 2), "available": round(available),
                "effective": round(effective), "required_daily": required_daily, "why": why}


class RecommenderAgent:
    """Next best action sollum."""

    @staticmethod
    def advise(plan, pred, ev, daily):
        adv = []
        if plan["weeks"]:
            nxt = plan["weeks"][0]
            adv.append(f"Indha week focus: {', '.join(nxt['focus'])} ({nxt['hours']} hrs)")
            adv.append("Daily task: " + nxt["task"])
            res = ResearcherAgent.find(nxt["focus"][0])
            if res:
                adv.append("Resource: " + res[0])
        else:
            adv.append("Ella skills-um complete! Portfolio projects + interview prep-ku poga.")
        if pred["prob"] < 70 and pred["required_daily"]:
            adv.append(f"Success chance kammi. Dhinamum {pred['required_daily']} hrs padicha ~80% aagum "
                       f"(ippo {daily} hrs).")
        if ev["status"] in ("Behind", "Slightly behind") and plan["weeks"] and pred["prob"] < 80:
            adv.append(f"Behind-a irukkinga: konjam low-priority skill ('{plan['weeks'][-1]['focus'][-1]}') "
                       "trim pannalam allathu deadline extend pannalam.")
        if ev["burnout"]:
            adv.append("Burnout risk: planned-ah vida romba padikkureenga. 1-2 rest days edungo.")
        return adv


class ExecutionAgent:
    """Plan-ah calendar (.ics) file-ah maathum - Google Calendar-la import pannalam."""

    @staticmethod
    def export_ics(twin, path="careertwin_plan.ics"):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CareerTwin//EN"]
        start = date.today()
        for i, w in enumerate(twin["plan"]["weeks"]):
            d = start + timedelta(days=7 * i)
            summary = f"CareerTwin Week {w['week']}: {', '.join(w['focus'])} ({w['hours']} hrs)"
            summary = summary.replace(",", "\\,")
            lines += ["BEGIN:VEVENT", f"UID:careertwin-{w['week']}-{d:%Y%m%d}@local", f"DTSTAMP:{stamp}",
                      f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}",
                      f"SUMMARY:{summary}", "END:VEVENT"]
        lines.append("END:VCALENDAR")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write("\r\n".join(lines) + "\r\n")
        return path


# ======================================================================
# ORCHESTRATOR (ella agents-yum order-la run pannum)
# ======================================================================
def run_agents(twin, daily_override=None, persist=True):
    log = []
    daily = daily_override or twin["daily_hours"]
    progress = twin.get("progress", [])
    elapsed = len(progress)
    done = sum(p["actual"] for p in progress)
    total_weeks = max(1, round(twin["months"] * WEEKS_PER_MONTH))
    weeks_left = max(total_weeks - elapsed, 0)

    plan = PlannerAgent.build(twin, done, elapsed + 1, daily)
    log.append(f"[Planner] Role '{twin['role']}'. Remaining {plan['needed_hours']} hrs, "
               f"{len(plan['weeks'])} weeks plan ({daily} hrs x {DAYS_PER_WEEK} days/week).")
    if plan["weeks"] and elapsed + len(plan["weeks"]) > total_weeks:
        log.append(f"[Planner] Warning: plan {elapsed + len(plan['weeks'])} weeks aagum, "
                   f"deadline {total_weeks} weeks.")

    first = plan["weeks"][0]["focus"][0] if plan["weeks"] else None
    if first:
        log.append(f"[Researcher] '{first}'-ku resources: " + "; ".join(ResearcherAgent.find(first)))

    ev = EvaluatorAgent.evaluate(progress)
    log.append(f"[Evaluator] Status: {ev['status']}. {ev['note']}")

    pred = PredictorAgent.predict(plan["needed_hours"], weeks_left, daily, ev["consistency"])
    log.append("[Predictor] " + pred["why"])

    advice = RecommenderAgent.advise(plan, pred, ev, daily)
    log.append("[Recommender] " + " | ".join(advice))

    result = {"plan": plan, "prediction": pred, "evaluation": ev, "advice": advice, "log": log,
              "weeks_left": weeks_left, "total_weeks": total_weeks, "elapsed": elapsed}
    if persist:
        twin.update({"plan": plan, "prediction": pred, "evaluation": ev, "advice": advice, "log": log,
                     "weeks_left": weeks_left, "total_weeks": total_weeks})
        hist = twin.setdefault("history", [])
        entry = {"week": elapsed, "prob": pred["prob"]}
        if hist and hist[-1]["week"] == elapsed:
            hist[-1] = entry
        else:
            hist.append(entry)
        save_twin(twin)
    return result


# ======================================================================
# STORAGE
# ======================================================================
def load_twin():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return None


def save_twin(twin):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(twin, f, indent=2)


# ======================================================================
# HTML DASHBOARD
# ======================================================================
def export_html(twin, path="careertwin_dashboard.html"):
    e = html.escape
    pred, ev, plan = twin["prediction"], twin["evaluation"], twin["plan"]
    prob = pred["prob"]
    rows = "".join(
        f"<tr><td>{w['week']}</td><td>{e(', '.join(w['focus']))}</td><td>{w['hours']}</td>"
        f"<td>{e(w['task'])}</td><td>{e('; '.join(w['milestones']))}</td></tr>"
        for w in plan["weeks"][:26])
    bars = ""
    for p in twin.get("progress", []):
        pw = min(100, round(p["planned"] / max(p["planned"], p["actual"], 1) * 100))
        aw = min(100, round(p["actual"] / max(p["planned"], p["actual"], 1) * 100))
        bars += (f"<div class='wk'><b>Week {p['week']}</b>"
                 f"<div class='bar'><i style='width:{pw}%;background:#94a3b8'></i></div>"
                 f"<div class='bar'><i style='width:{aw}%;background:#2563eb'></i></div>"
                 f"<small>planned {p['planned']} hrs / actual {p['actual']} hrs</small></div>")
    hist = twin.get("history", [])
    pts = ""
    if len(hist) >= 2:
        n = len(hist) - 1
        pts = " ".join(f"{20 + i * 260 / n:.0f},{110 - h['prob'] * 0.9:.0f}" for i, h in enumerate(hist))
        chart = f"<svg viewBox='0 0 300 120' width='100%'><polyline fill='none' stroke='#2563eb' stroke-width='3' points='{pts}'/></svg>"
    else:
        chart = "<p>Innum 2 weeks progress log pannunga - appo trend graph varum.</p>"
    logs = "".join(f"<li>{e(x)}</li>" for x in twin["log"])
    adv = "".join(f"<li>{e(x)}</li>" for x in twin["advice"])
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CareerTwin AI Dashboard</title>
<style>
:root{{--bg:#f8fafc;--card:#fff;--tx:#0f172a;--mut:#64748b;--bd:#e2e8f0}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f172a;--card:#1e293b;--tx:#f1f5f9;--mut:#94a3b8;--bd:#334155}}}}
body{{font-family:system-ui,Segoe UI,Arial;background:var(--bg);color:var(--tx);margin:0;padding:20px}}
.wrap{{max-width:1000px;margin:auto}} h1{{margin:0 0 4px}} .sub{{color:var(--mut);margin-bottom:16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:16px;margin-bottom:12px}}
.gauge{{width:120px;height:120px;border-radius:50%;margin:auto;display:grid;place-items:center;
background:conic-gradient(#2563eb {prob}%,var(--bd) 0)}}
.gauge span{{background:var(--card);width:90px;height:90px;border-radius:50%;display:grid;place-items:center;font-size:24px;font-weight:700}}
table{{width:100%;border-collapse:collapse;font-size:14px}} th,td{{text-align:left;padding:6px;border-bottom:1px solid var(--bd)}}
.tw{{overflow-x:auto}} .bar{{background:var(--bd);height:8px;border-radius:4px;margin:3px 0}} .bar i{{display:block;height:8px;border-radius:4px}}
.wk{{margin-bottom:10px}} small{{color:var(--mut)}} li{{margin-bottom:6px}}
</style></head><body><div class="wrap">
<h1>CareerTwin AI</h1><div class="sub">{e(twin['name'])} &middot; Goal: {e(twin['role'].title())} &middot; Target {twin['months']:g} months</div>
<div class="grid">
<div class="card"><div class="gauge"><span>{prob:.0f}%</span></div><p style="text-align:center">Success probability</p></div>
<div class="card"><h3>Status</h3><p>{e(ev['status'])}</p><small>{e(ev['note'])}</small></div>
<div class="card"><h3>Remaining</h3><p>{plan['needed_hours']} hrs</p><small>{twin['weeks_left']} weeks left of {twin['total_weeks']}</small></div>
</div>
<div class="card"><h3>Why this prediction? (Explainable AI)</h3><p>{e(pred['why'])}</p></div>
<div class="card"><h3>Next best actions</h3><ul>{adv}</ul></div>
<div class="card"><h3>Weekly plan</h3><div class="tw"><table><tr><th>Week</th><th>Focus</th><th>Hours</th><th>Daily task</th><th>Milestone</th></tr>{rows}</table></div></div>
<div class="card"><h3>Progress (grey = planned, blue = actual)</h3>{bars or '<p>Progress innum log aagala.</p>'}</div>
<div class="card"><h3>Success probability trend</h3>{chart}</div>
<div class="card"><h3>Agent activity log</h3><ul>{logs}</ul></div>
</div></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    return path


# ======================================================================
# CLI
# ======================================================================
def ask_float(prompt, default, minimum=0.5):
    raw = input(prompt).strip()
    try:
        v = float(raw)
        if v >= minimum:
            return v
    except ValueError:
        pass
    print(f"  (Number puriyala, default {default} eduthukkuren)")
    return default


def setup_profile(old=None):
    print("\n--- Digital Twin Profile ---")
    name = input("Un peru enna? ").strip() or "Student"
    goal = input("Career goal? (AI Engineer / ML Engineer / Data Scientist / Data Analyst / Web Developer) ").strip() or "AI Engineer"
    months = ask_float("Evlo maasathula reach pannanum? (number) ", 6, 0.5)
    daily = ask_float("Dhinamum evlo mani neram padikka mudiyum? ", 3)
    raw = input("Ippo theriyum skills? (comma separate, eg: Python, ML) ")
    skills, ignored = [], []
    for part in raw.split(","):
        c = normalize_skill(part)
        if c and c not in skills:
            skills.append(c)
        elif part.strip() and not c:
            ignored.append(part.strip())
    role = resolve_role(goal)
    if ignored:
        print("  Indha skills catalog-la illa, ignore pannitten:", ", ".join(ignored))
    print(f"  Role: {role.title()} | Known skills: {', '.join(skills) or 'none'}")
    twin = {"name": name, "goal": goal, "role": role, "months": months, "daily_hours": daily,
            "skills": skills, "progress": (old or {}).get("progress", []),
            "history": (old or {}).get("history", [])}
    run_agents(twin)
    return twin


def show(twin):
    plan, pred, ev = twin["plan"], twin["prediction"], twin["evaluation"]
    print("\n" + "=" * 60)
    print(f"{twin['name']} -> {twin['role'].title()}   (target {twin['months']:g} months)")
    print("=" * 60)
    print(f"Success probability : {pred['prob']}%")
    print(f"Status              : {ev['status']}")
    print(f"Remaining           : {plan['needed_hours']} hrs, {twin['weeks_left']} weeks left")
    print("\nWeekly plan:")
    for w in plan["weeks"][:8]:
        print(f"  Week {w['week']}: {', '.join(w['focus'])}  [{w['hours']} hrs]")
        print(f"      Daily task: {w['task']}")
        for m in w["milestones"]:
            print(f"      Milestone : {m}")
    if len(plan["weeks"]) > 8:
        print(f"  ... innum {len(plan['weeks']) - 8} weeks (dashboard-la full plan irukku)")
    print("\nWhy? ", pred["why"])
    print("\nNext best actions:")
    for a in twin["advice"]:
        print("  -", a)


def log_progress(twin):
    default_planned = twin["plan"]["weeks"][0]["hours"] if twin["plan"]["weeks"] else twin["daily_hours"] * DAYS_PER_WEEK
    planned = ask_float(f"Indha week planned hours? (default {default_planned}) ", default_planned, 0.1)
    actual = ask_float("Actual-a evlo mani neram padichinga? ", 0.0, 0.0)
    twin["progress"].append({"week": len(twin["progress"]) + 1, "planned": planned, "actual": actual})
    res = run_agents(twin)
    print(f"\n[Evaluator] {res['evaluation']['status']} - {res['evaluation']['note']}")
    print(f"[Predictor] Success chance ippo {res['prediction']['prob']}%")
    print("[Planner] Plan auto re-plan aayiduchi. 'View plan' paarunga.")


def what_if(twin):
    new_daily = ask_float(f"What-if: dhinamum evlo mani neram? (ippo {twin['daily_hours']}) ", twin["daily_hours"])
    base = twin["prediction"]["prob"]
    res = run_agents(twin, daily_override=new_daily, persist=False)
    print(f"\nSimulation: {twin['daily_hours']} hrs -> {base}%   |   {new_daily} hrs -> {res['prediction']['prob']}%")
    print(f"Plan length: {len(res['plan']['weeks'])} weeks")


def load_demo():
    twin = {"name": "Demo Student", "goal": "AI Engineer", "role": "ai engineer", "months": 4,
            "daily_hours": 4, "skills": ["python", "machine learning"],
            "progress": [{"week": 1, "planned": 24, "actual": 22}, {"week": 2, "planned": 24, "actual": 18},
                         {"week": 3, "planned": 24, "actual": 20}, {"week": 4, "planned": 24, "actual": 12}],
            "history": []}
    saved = twin["progress"]
    twin["progress"] = []
    for i in range(len(saved)):          # history-ku progress padi padiya add pannurom
        twin["progress"].append(saved[i])
        run_agents(twin)
    return twin


def main():
    twin = load_twin()
    print("\n  CareerTwin AI - Digital Twin + Multi-Agent Career Planner (FREE)")
    while True:
        print("\n1) Profile create/update   2) View plan        3) Log weekly progress (auto re-plan)")
        print("4) What-if simulation      5) Research topic    6) Export dashboard (HTML)")
        print("7) Export calendar (.ics)  8) Load demo data    0) Exit")
        c = input("Choice: ").strip()
        if c == "0":
            break
        if c == "1":
            twin = setup_profile(twin)
            show(twin)
        elif c == "8":
            twin = load_demo()
            print("Demo data load aachu (4 weeks progress).")
            show(twin)
        elif c == "5":
            q = input("Enna topic? (eg: neural networks, sql, react) ")
            hits = ResearcherAgent.search(q)
            if not hits:
                print("  Ethuvum kidaikkala. Vera words try pannunga.")
            for h in hits:
                print(f"  {h}: " + "; ".join(ResearcherAgent.find(h)))
        elif twin is None:
            print("Munnadi option 1 (profile) allathu 8 (demo) run pannunga.")
        elif c == "2":
            show(twin)
        elif c == "3":
            log_progress(twin)
        elif c == "4":
            what_if(twin)
        elif c == "6":
            p = export_html(twin)
            print("Dashboard ready:", os.path.abspath(p))
            webbrowser.open("file://" + os.path.abspath(p))
        elif c == "7":
            print("Calendar file ready:", os.path.abspath(ExecutionAgent.export_ics(twin)))
            print("Google Calendar -> Settings -> Import & export-la idha import pannalam.")
        else:
            print("Theriyatha choice.")


if __name__ == "__main__":
    main()
