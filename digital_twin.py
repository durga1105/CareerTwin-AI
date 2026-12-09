import json, os

DATA_FILE = "user_profile.json"

def create_default_profile():
    return {"name": "", "career_goal": "", "target_months": 6,
            "current_skills": [], "daily_available_hours": 2,
            "learning_history": [], "weekly_progress": []}

def save_profile(profile):
    with open(DATA_FILE, "w") as f:
        json.dump(profile, f, indent=2)
    print("Profile saved!")

def load_profile():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return create_default_profile()

def setup_profile_interactive():
    p = create_default_profile()
    p["name"] = input("Un peru enna? ")
    p["career_goal"] = input("Un career goal enna? (eg: AI Engineer) ")
    p["target_months"] = int(input("Evlo maasathula reach pannanum? (number) "))
    skills = input("Ippo irukkura skills? (comma separate): ")
    p["current_skills"] = [s.strip() for s in skills.split(",") if s.strip()]
    p["daily_available_hours"] = float(input("Dhinamum evlo mani neram? "))
    save_profile(p)
    return p

if __name__ == "__main__":
    print("=== CareerTwin: Digital Twin Setup ===")
    print(json.dumps(setup_profile_interactive(), indent=2))
