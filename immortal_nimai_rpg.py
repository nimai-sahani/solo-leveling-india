#!/usr/bin/env python3
"""
Mission: IMMORTAL NIMAI - RPG-style Console Life Tracker
Features:
* Persistent save (nimai_save.json)
* 7 core categories with default missions
* Ability to add custom missions
* Daily login, log completed missions, track enemies (relapses)
* XP, Levels, Streaks, Modes, Daily Summary report
* Mix of spiritual-warrior and tech-warrior tone & ASCII HUD
Author: Generated for user 'Nimai'
"""

import json
import os
from datetime import date, datetime, timedelta
import random
import textwrap

SAVE_FILE = "nimai_save.json"
LEVEL_EXP = 200  # XP per level

CORE_CATEGORIES = [
    "Discipline", "Body", "Mind", "Knowledge", "Spiritual Power", "Wealth", "Influence"
]

# Default missions
DEFAULT_MISSIONS = [
    {"id": "m1", "title": "Wake up at 5:00 AM", "cat": "Discipline", "xp": 10, "freq": "daily"},
    {"id": "m2", "title": "Meditate 10 minutes", "cat": "Spiritual Power", "xp": 10, "freq": "daily"},
    {"id": "m3", "title": "Workout / Gym 45-60 min", "cat": "Body", "xp": 15, "freq": "daily"},
    {"id": "m4", "title": "Clean diet (no junk) for the day", "cat": "Body", "xp": 12, "freq": "daily"},
    {"id": "m5", "title": "Deep learning: 2+ hours focused study", "cat": "Knowledge", "xp": 25, "freq": "daily"},
    {"id": "m6", "title": "Create content (voiceover/short script)", "cat": "Influence", "xp": 18, "freq": "daily"},
    {"id": "m7", "title": "Journaling / Reflection (write 3 things)", "cat": "Mind", "xp": 8, "freq": "daily"},
    {"id": "m8", "title": "7+ hours quality sleep", "cat": "Discipline", "xp": 12, "freq": "daily"},
    {"id": "m9", "title": "Cold shower or contrast bath", "cat": "Spiritual Power", "xp": 6, "freq": "daily"},
]

# Enemies (relapses) and penalties
ENEMIES = {
    "p_m": {"name": "Porn / Masturbation", "penalty": 30},
    "cigarette": {"name": "Cigarette / Nasha", "penalty": 30},
    "junk_food": {"name": "Junk Food", "penalty": 10},
    "oversleep": {"name": "Oversleep", "penalty": 5},
    "binge_watch": {"name": "Binge Watching", "penalty": 10},
    "procrastinate": {"name": "Procrastination", "penalty": 8},
}

MOTIVATIONAL_QUOTES = [
    "You are both monk and engineer—build stillness and systems.",
    "Small daily wins compound into legendary transformations.",
    "Discipline is your true power source. Recharge it daily.",
    "Play the long game. Today adds to your legend.",
    "Iron in the body, iron in the mind; steel your heart.",
    "Ship code, lift weights, sit and breathe—repeat."
]

def today_str():
    """Returns today's date in ISO format."""
    return date.today().isoformat()

def default_state():
    """Returns the initial state dictionary."""
    cats = {c: {"xp": 0, "level": 1} for c in CORE_CATEGORIES}
    missions = {m["id"]: m for m in DEFAULT_MISSIONS}
    return {
        "player": {"name": "Nimai", "created": datetime.now().isoformat()},
        "cats": cats,
        "missions": missions,
        "custom_missions": {},  # user-added missions
        "daily_logs": {},  # date -> {"completed":[ids], "enemies":[keys], "xp_gain":int}
        "streak": 0,
        "last_active": None,
        "modes": {"monk_mode": False, "focus_mode": False, "reward_mode": False},
        "total_xp": 0
    }

def load_state(path=SAVE_FILE):
    """Loads state from JSON file or returns default state on failure/absence."""
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception as e:
            print("Failed to load save, starting fresh:", e)
            return default_state()
    return default_state()

def save_state(state, path=SAVE_FILE):
    """Saves the current state to the JSON file."""
    with open(path, "w") as f:
        json.dump(state, f, indent=2)
    print(f"[Saved to {path}]")

def add_xp_to_category(state, cat, amount):
    """Adds XP to a category, handling level-ups."""
    if cat not in state["cats"]:
        return False
    
    state["cats"][cat]["xp"] += amount
    state["total_xp"] += amount
    
    leveled = False
    while state["cats"][cat]["xp"] >= LEVEL_EXP:
        state["cats"][cat]["xp"] -= LEVEL_EXP
        state["cats"][cat]["level"] += 1
        leveled = True
    return leveled

def ensure_today_log(state):
    """Ensures a log entry exists for today and returns it."""
    d = today_str()
    if d not in state["daily_logs"]:
        state["daily_logs"][d] = {"completed": [], "enemies": [], "xp_gain": 0}
    return state["daily_logs"][d]

def mark_mission_done(state, mission_id):
    """Logs a completed mission and rewards XP."""
    dlog = ensure_today_log(state)
    all_missions = {**state["missions"], **state["custom_missions"]}
    
    if mission_id not in all_missions:
        print("Unknown mission id.")
        return 0
    if mission_id in dlog["completed"]:
        print("Already completed today.")
        return 0
    
    mission = all_missions[mission_id]
    xp = mission.get("xp", 0)
    
    # focus_mode doubles knowledge xp
    if state["modes"].get("focus_mode") and mission["cat"] == "Knowledge":
        xp = int(xp * 2)
    
    dlog["completed"].append(mission_id)
    dlog["xp_gain"] += xp
    
    leveled_up = add_xp_to_category(state, mission["cat"], xp)
    
    message = f"Completed: {mission['title']} (+{xp} XP to {mission['cat']})"
    if leveled_up:
        message += f" | **{mission['cat']} LEVELED UP to {state['cats'][mission['cat']]['level']}!**"

    print(message)
    return xp

def log_enemy_relapse(state, enemy_key):
    """Logs an enemy (relapse) and applies XP penalty, resetting streak/mode."""
    if enemy_key not in ENEMIES:
        print("Unknown enemy key.")
        return
    
    dlog = ensure_today_log(state)
    penalty = ENEMIES[enemy_key]["penalty"]
    
    dlog["enemies"].append(enemy_key)
    dlog["xp_gain"] -= penalty
    
    # Apply penalty across categories (e.g., Discipline)
    add_xp_to_category(state, "Discipline", -penalty)
    
    state["streak"] = 0
    
    # disable monk_mode if relapse of certain types
    if enemy_key in ("p_m", "cigarette"):
        state["modes"]["monk_mode"] = False
        print("[MONK MODE TERMINATED] by severe relapse.")

    print(f"Relapse logged: {ENEMIES[enemy_key]['name']} (-{penalty} XP and Streak Reset)")

def daily_transition(state):
    """Updates streak and mode status based on yesterday's logs."""
    last = state.get("last_active")
    today = date.today()
    last_date = None

    if last:
        try:
            last_date = datetime.fromisoformat(last).date()
        except Exception:
            pass
    
    # If last active was yesterday, check if yesterday was successful (no enemies, at least 1 mission)
    if last_date == today - timedelta(days=1):
        y = (today - timedelta(days=1)).isoformat()
        ylog = state["daily_logs"].get(y, {"completed": [], "enemies": []})
        
        if len(ylog["enemies"]) == 0 and len(ylog["completed"]) > 0:
            state["streak"] += 1
            print(f"[DAILY CHECK] Streak continued! ({state['streak']} days)")
        else:
            state["streak"] = 0
            print("[DAILY CHECK] Streak broken. Resetting.")
    
    # If gap is more than 1 day or no previous activity, reset streak
    elif last_date != today:
        state["streak"] = 0
        if last_date is not None:
             print("[DAILY CHECK] Gap detected. Streak reset.")
             
    # check monk mode activation for 7-day streak
    if state["streak"] >= 7 and not state["modes"]["monk_mode"]:
        state["modes"]["monk_mode"] = True
        print("[MONK MODE UNLOCKED] 7-day streak achieved! Knowledge XP doubled.")

    state["last_active"] = datetime.now().isoformat()
    if last_date != today:
        print(f"\nWelcome back, Warrior Nimai. Total XP: {state['total_xp']}.")


def show_header(state):
    """Displays the RPG-style ASCII header and current stats."""
    art = r"""
        __ _ _ __ ___ __ _ _ __ ___ __ _ _ __ ___ 
       / _` | '__/ __/ _` | '__/ __/ _` | '__/ __|
      | (_| | | | (_| (_| | | | (_| (_| | | | (__ 
       \__,_|_|  \___\__,_|_|  \___\__,_|_|  \___|
       -= I M M O R T A L   N I M A I =-
    """
    print(art)
    
    modes = ', '.join([m for m, v in state['modes'].items() if v]) or 'None'
    print(f"Player: {state['player']['name']} | Streak: {state['streak']} days | Modes: {modes}")
    print("-" * 60)

def list_missions(state):
    """Lists all available missions."""
    print("\n--- Default Missions ---")
    for m in state["missions"].values():
        status = " (DONE)" if m['id'] in ensure_today_log(state)['completed'] else ""
        print(f"{m['id']}: {m['title']} [{m['cat']}] - {m['xp']} XP{status}")

    if state["custom_missions"]:
        print("\n--- Your Custom Missions ---")
        for m in state["custom_missions"].values():
            status = " (DONE)" if m['id'] in ensure_today_log(state)['completed'] else ""
            print(f"{m['id']}: {m['title']} [{m['cat']}] - {m['xp']} XP{status}")

def add_custom_mission(state):
    """Allows the user to add a new mission."""
    mid = "c" + str(len(state["custom_missions"]) + 1)
    title = input("Mission Title: ").strip()
    
    print(f"Available Categories: {', '.join(CORE_CATEGORIES)}")
    cat = input("Category (choose one): ").strip()
    if cat not in CORE_CATEGORIES:
        print(f"Invalid category '{cat}'. Defaulting to 'Mind'.")
        cat = "Mind"
        
    xp = input("XP reward (default 10): ").strip()
    try:
        xp = int(xp)
    except:
        xp = 10
        
    state["custom_missions"][mid] = {"id": mid, "title": title, "cat": cat, "xp": xp, "freq": "custom"}
    print(f"Added custom mission {mid}: {title} ({xp} XP) to {cat}")

def view_daily_summary(state):
    """Displays the results and progress for the current day."""
    d = today_str()
    dlog = state["daily_logs"].get(d, None)
    
    if not dlog:
        print("No entries for today yet.")
        return
        
    print("\n=== Today's Summary (The Warrior's Report) ===")
    all_m = {**state["missions"], **state["custom_missions"]}
    
    print("\n--- Missions Completed ---")
    if dlog["completed"]:
        for mid in dlog["completed"]:
            m = all_m.get(mid)
            if m:
                print(f"| + {m['title']} (+{m['xp']} XP)")
    else:
        print("No missions completed. The shield rests.")
        
    print("\n--- Enemies Encountered (Relapses) ---")
    if dlog["enemies"]:
        for ek in dlog["enemies"]:
            print(f"| - {ENEMIES[ek]['name']} (-{ENEMIES[ek]['penalty']} XP)")
    else:
        print("The path was clear. Zero relapses.")
        
    print(f"\nNet XP Change: {dlog['xp_gain']}")
    
    # show category XP and levels
    print("\n--- Category Progress ---")
    for c, data in state["cats"].items():
        progress_bar = '#' * (data['xp'] * 20 // LEVEL_EXP)
        print(f"| {c}: Lvl {data['level']:<2} | XP {data['xp']:<3}/{LEVEL_EXP} [{progress_bar:<20}]")
        
    # motivational quote
    print("\n" + textwrap.fill(random.choice(MOTIVATIONAL_QUOTES), 60))
    print("============================================\n")

def view_last_n_days(state, n=7):
    """Displays a streak history of the last N days."""
    today = date.today()
    print(f"\n--- History (Last {n} Days) ---")
    for i in range(n):
        d = (today - timedelta(days=i)).isoformat()
        log = state["daily_logs"].get(d)
        
        status = "SUCCESS" if log and len(log['enemies']) == 0 and len(log['completed']) > 0 else "FAIL"
        
        if not log:
            print(f"{d} -> NO ENTRY (Fail)")
        else:
            print(f"{d} -> Missions: {len(log['completed'])}, Relapses: {len(log['enemies'])}, Net XP: {log['xp_gain']} [{status}]")

def toggle_mode(state):
    """Allows user to toggle specific game modes."""
    print("\n--- Toggle Modes ---")
    keys = list(state["modes"].keys())
    for i, k in enumerate(keys, start=1):
        status = "ACTIVE" if state["modes"][k] else "INACTIVE"
        print(f" {i}) {k.replace('_', ' ').title()} - {status}")
        
    sel = input("Select mode number to toggle (or Enter to cancel): ").strip()
    if not sel:
        return
        
    try:
        seln = int(sel)
        key = keys[seln - 1]
        
        # Special check for monk_mode
        if key == "monk_mode" and not state["modes"][key] and state["streak"] < 7:
            print("Monk Mode requires a 7-day streak to activate manually. Continue the path!")
            return

        state["modes"][key] = not state["modes"][key]
        print(f"Toggled {key} -> {'ACTIVE' if state['modes'][key] else 'INACTIVE'}")
    except Exception:
        print("Invalid selection.")

def quick_full_day(state):
    """Marks several core missions as completed in one go."""
    combos = {
        "m2": "Meditation",
        "m3": "Workout",
        "m4": "Clean diet",
        "m5": "Deep learning",
        "m7": "Journaling"
    }
    
    total = 0
    print("\n--- Logging Full Day Combo ---")
    
    # Use mission IDs directly for better robustness
    for mid in combos:
        total += mark_mission_done(state, mid)
        
    print(f"\nFull Day combo logged. Total XP gained: {total}")

def main_menu():
    """Main application loop."""
    state = load_state()
    daily_transition(state)
    save_state(state) # Save after transition update

    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        show_header(state)
        
        print("\n[MAIN ARSENAL MENU]")
        print("1) List available missions (See Status)")
        print("2) Mark mission completed (Gain XP)")
        print("3) Log enemy relapse (Suffer Penalty)")
        print("4) Add custom mission (Forge New Goal)")
        print("5) View today's summary (Warrior's Report)")
        print("6) View last 7 days (History)")
        print("7) Toggle modes (Monk/Focus/Reward)")
        print("8) Quick: Log Core Day Combo")
        print("9) Save & Exit (Stand Down)")
        
        choice = input("\nChoose option: ").strip()

        if choice == "1":
            list_missions(state)
            input("\nEnter to return to menu...")
        elif choice == "2":
            list_missions(state)
            mid = input("Enter mission id to mark done (e.g., m1 or c1): ").strip()
            if mid:
                mark_mission_done(state, mid)
                save_state(state)
            input("Enter to continue...")
        elif choice == "3":
            print("\nEnemies:")
            for k, v in ENEMIES.items():
                print(f" {k}: {v['name']} (-{v['penalty']} XP)")
            ek = input("Enter enemy key to log (e.g., p_m): ").strip()
            if ek:
                log_enemy_relapse(state, ek)
                save_state(state)
            input("Enter to continue...")
        elif choice == "4":
            add_custom_mission(state)
            save_state(state)
            input("Enter to continue...")
        elif choice == "5":
            view_daily_summary(state)
            input("Enter to continue...")
        elif choice == "6":
            view_last_n_days(state, 7)
            input("Enter to continue...")
        elif choice == "7":
            toggle_mode(state)
            save_state(state)
            input("Enter to continue...")
        elif choice == "8":
            quick_full_day(state)
            save_state(state)
            input("Enter to continue...")
        elif choice == "9":
            save_state(state)
            print("Stay strong, bro. See you tomorrow. :)")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == '__main__':
    main_menu()
