import json, os
import anthropic
from digital_twin import load_profile, save_profile

def load_api_key():
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if key:
        return key
    if os.path.isfile("apikey.txt"):
        with open("apikey.txt", "r") as f:
            return f.read().strip()
    return None

api_key = load_api_key()
if not api_key:
    print("API key kidaikkala. Key-ah set pannittu thirumba run pannunga.")
    raise SystemExit

client = anthropic.Anthropic(api_key=api_key)

def build_prompt(p):
    skills = ", ".join(p["current_skills"]) or "None yet"
    return f"""You are a career mentor AI. Reply ONLY in JSON, no markdown.

User: {p['name']}
Goal: {p['career_goal']}
Target: {p['target_months']} months
Current skills: {skills}
Daily time: {p['daily_available_hours']} hours

JSON format:
{{"missing_skills": ["..."], "learning_order": ["..."],
 "weekly_plan": [{{"week": 1, "focus": "...", "daily_task": "..."}}],
 "success_probability": "e.g. 75%", "reason": "1-2 sentences"}}

Give only 4 weeks in weekly_plan."""

def run_planner_agent(p):
    print("Planning Agent vela panuthu...")
    msg = client.messages.create(
        model="claude-sonnet-4-6", max_tokens=1500,
        messages=[{"role": "user", "content": build_prompt(p)}])
    text = msg.content[0].text.strip().replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        print("JSON parse aagala:\n", text)
        return None

def display_plan(plan):
    print("\n" + "=" * 50 + "\nUN PERSONALIZED CAREER PLAN\n" + "=" * 50)
    print("\nMissing Skills:")
    for s in plan.get("missing_skills", []): print("  -", s)
    print("\nLearning Order:")
    for i, s in enumerate(plan.get("learning_order", []), 1): print(f"  {i}. {s}")
    print("\nWeekly Plan:")
    for w in plan.get("weekly_plan", []):
        print(f"  Week {w['week']}: {w['focus']}\n     Daily: {w['daily_task']}")
    print("\nSuccess Probability:", plan.get("success_probability", "N/A"))
    print("Reason:", plan.get("reason", ""))

if __name__ == "__main__":
    profile = load_profile()
    if not profile.get("career_goal"):
        print("Profile illa! Munnadi digital_twin.py run pannunga.")
    else:
        plan = run_planner_agent(profile)
        if plan:
            display_plan(plan)
            profile["latest_plan"] = plan
            save_profile(profile)
