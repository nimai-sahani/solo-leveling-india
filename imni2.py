#!/usr/bin/env python3
"""
Mission: IMMORTAL NIMAI - RPG-style Console Life Tracker
Features:
* Persistent save (nimai_save.json)
* 7 core categories with default missions
* NEW: Overall Player Level and Path (Job) System.
* NEW: Daily Gate Challenge (High XP for clearing all core missions).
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
LEVEL_EXP = 200  # XP per category level
OVERALL_LEVEL_BASE_XP = 1000  # XP needed to reach Overall Level 2
OVERALL_LEVEL_INCREMENT = 500  # Additional XP needed per subsequent overall level
DAILY_GATE_XP = 100 # Large bonus for clearing the Daily Gate

CORE_CATEGORIES = [
    "Discipline", "Body", "Mind", "Knowledge", "Spiritual Power", "Wealth", "Influence"
]

# Paths (Jobs) define permanent category bonuses (Solo Leveling style)
PATHS = {
    "Monk": {"bonus_cat": "Spiritual Power", "multiplier": 1.25, "desc": "Focuses on inner strength and consistency. Higher spiritual gains."},
    "Engineer": {"bonus_cat": "Knowledge", "multiplier": 1.25, "desc": "Focuses on deep work and systems thinking. Faster knowledge acquisition."},
    "Innovator": {"bonus_cat": "Influence", "multiplier": 1.25, "desc": "Focuses on creation and outreach. Boosts external impact."},
}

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

def get_xp_for_next_overall_level(level):
    """Calculates XP required for the next overall level."""
    return OVERALL_LEVEL_BASE_XP + (level - 1) * OVERALL_LEVEL_INCREMENT

def check_overall_level_up(state):
    """Checks and handles overall player level up based on total_xp."""
    leveled = False
    current_level = state["overall_level"]
    
    while state["total_xp"] >= get_xp_for_next_overall_level(current_level):
        state["overall_level"] += 1
        current_level += 1
        leveled = True
    
    if leveled:
        print(f"\n[SYSTEM ALERT] *** WARRIOR NIMAI HAS REACHED OVERALL LEVEL {state['overall_level']}! ***")
    return leveled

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
        "total_xp": 0,
        "overall_level": 1,        # NEW: Overall Level
        "current_path": None,      # NEW: Player's chosen Path/Job
    }

def load_state(path=SAVE_FILE):
    """Loads state from JSON file or returns default state on failure/absence."""
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                state = json.load(f)
                # Ensure new RPG fields exist on load from old saves
                if 'overall_level' not in state: state['overall_level'] = 1
                if 'current_path' not in state: state['current_path'] = None
                return state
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
    """Adds XP to a category, handling level-ups and overall level checks."""
    if cat not in state["cats"]:
        return False
    
    # Ensure XP doesn't go below 0 for categories, but allow negative total XP if penalized heavily
    state["cats"][cat]["xp"] = max(0, state["cats"][cat]["xp"] + amount)
    state["total_xp"] += amount
    
    # Check overall level up after XP is added
    check_overall_level_up(state)
    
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
        # NEW: Add gate_cleared status to daily log
        state["daily_logs"][d] = {"completed": [], "enemies": [], "xp_gain": 0, "gate_cleared": False} 
    return state["daily_logs"][d]

def mark_mission_done(state, mission_id):
    """Logs a completed mission and rewards XP, applying path and mode bonuses."""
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
    
    # 1. Apply Path Bonus (if chosen)
    path_key = state.get("current_path")
    if path_key:
        path_data = PATHS[path_key]
        if mission["cat"] == path_data["bonus_cat"]:
            bonus_xp = int(xp * (path_data["multiplier"] - 1))
            xp += bonus_xp
            print(f"[PATH BONUS] +{bonus_xp} XP from Path of the {path_key}!")
    
    # 2. Apply Focus Mode Bonus (stacks with path)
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
        print(f"\nWelcome back, Warrior Nimai. Total XP: {state['total_xp']} (Level {state['overall_level']}).")


def show_header(state):
    """Displays the RPG-style ASCII header and current stats, including level and path."""
    art = r"""
        __ _ _ __ ___ __ _ _ __ ___ __ _ _ __ ___ 
       / _` | '__/ __/ _` | '__/ __/ _` | '__/ __/
      | (_| | | | (_| (_| | | | (_| (_| | | | (__ 
       \__,_|_|  \___\__,_|_|  \___\__,_|_|  \___|
       -= I M M O R T A L   N I M A I =-
    """
    print(art)
    
    path_name = state.get("current_path") or "Pathless"
    next_xp = get_xp_for_next_overall_level(state["overall_level"])
    
    print(f"Player: {state['player']['name']} | Level: {state['overall_level']} | Path: {path_name}")
    print(f"Total XP: {state['total_xp']} | XP to Next Lvl: {max(0, next_xp - state['total_xp'])}")
    
    modes = ', '.join([m for m, v in state['modes'].items() if v]) or 'None'
    print(f"Streak: {state['streak']} days | Active Modes: {modes}")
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
        # Handle zero XP gracefully
        xp_frac = data['xp'] / LEVEL_EXP if LEVEL_EXP > 0 else 0
        progress_bar = '#' * int(xp_frac * 20)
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
            gate_status = "CLEARED" if log.get("gate_cleared") else "OPEN"
            print(f"{d} -> Missions: {len(log['completed'])}, Relapses: {len(log['enemies'])}, Net XP: {log['xp_gain']} [Gate: {gate_status}, Day: {status}]")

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
        
        # Special check for monk_mode (requires streak to activate manually)
        if key == "monk_mode" and not state["modes"][key] and state["streak"] < 7:
            print("Monk Mode requires a 7-day streak to activate manually. Continue the path!")
            return

        state["modes"][key] = not state["modes"][key]
        print(f"Toggled {key} -> {'ACTIVE' if state['modes'][key] else 'INACTIVE'}")
    except Exception:
        print("Invalid selection.")

def show_path_selection(state):
    """Allows the user to select their permanent Path/Job."""
    if state.get("current_path"):
        path_data = PATHS[state["current_path"]]
        print(f"\n[SYSTEM] You are currently on the Path of the {state['current_path']}.")
        print(f"Permanent Bonus: 25% XP in {path_data['bonus_cat']}")
        return

    print("\n[SYSTEM] *** CHOOSE YOUR IMMORTAL PATH ***")
    print("This choice is permanent and determines your primary growth bonus.")
    keys = list(PATHS.keys())
    for i, (name, data) in enumerate(PATHS.items(), 1):
        print(f" {i}) Path of the {name} | Bonus: 25% XP in {data['bonus_cat']} | {data['desc']}")
        
    try:
        choice = int(input("Enter number of the path you choose: ").strip())
        path_key = keys[choice - 1]
        state["current_path"] = path_key
        print(f"\n*** PATH SET: You are now a Warrior of the {path_key}! Go forth and conquer! ***")
    except (ValueError, IndexError):
        print("Invalid selection. Try again.")

def start_daily_gate(state):
    """Checks if all core daily missions (m1-m9) are complete. Rewards huge XP if so."""
    dlog = ensure_today_log(state)
    
    # Get all default daily mission IDs (m1 through m9)
    core_daily_ids = [mid for mid in state["missions"] if state["missions"][mid].get("freq") == "daily"]
    completed_core_ids = set(dlog["completed"]) & set(core_daily_ids)
    
    if len(completed_core_ids) == len(core_daily_ids):
        # Gate Cleared!
        print("\n[GATE CLEARED] *** SYSTEM: DAILY GATE SUCCESS! ***")
        
        # Prevent double-dipping the gate XP
        if not dlog.get("gate_cleared"):
            print(f"All {len(core_daily_ids)} Core Missions complete. Rewarding {DAILY_GATE_XP} XP to 'Wealth' (the reward cache).")
            add_xp_to_category(state, "Wealth", DAILY_GATE_XP)
            dlog["gate_cleared"] = True
            
            # 30% chance for a minor surprise encounter (enemy attack)
            if random.random() < 0.3: 
                enemy_key = random.choice(list(ENEMIES.keys()))
                print(f"\n[SURPRISE ENCOUNTER] But wait! A minor {ENEMIES[enemy_key]['name']} enemy slipped through the gate! Combat initiated...")
                log_enemy_relapse(state, enemy_key)
            
            print("\nGate secured. You may now stand down, Warrior.")
            
        else:
            print("Gate already reported cleared for today. Energy stored.")
            
    else:
        missing_count = len(core_daily_ids) - len(completed_core_ids)
        print(f"[GATE STATUS] The Daily Gate is still open. Missing {missing_count} Core Mission(s) to clear the challenge.")
        
def main_menu():
    """Main application loop."""
    state = load_state()
    daily_transition(state)
    
    # NEW: Path selection on first run
    if not state.get("current_path"):
        os.system('cls' if os.name == 'nt' else 'clear')
        show_header(state)
        show_path_selection(state)
        input("\nPath selected. Press Enter to proceed to Main Arsenal...")
    
    save_state(state) # Save after transition update

    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        show_header(state)
        
        print("\n[MAIN ARSENAL MENU]")
        print("0) Select/View Path (Job)")
        print("1) List available missions (See Status)")
        print("2) Mark mission completed (Gain XP)")
        print("3) Log enemy relapse (Suffer Penalty)")
        print("4) Add custom mission (Forge New Goal)")
        print("5) View today's summary (Warrior's Report)")
        print("6) View last 7 days (History)")
        print("7) Toggle modes (Monk/Focus/Reward)")
        print("8) **GATE CHALLENGE** (Clear all daily missions for huge XP)")
        print("9) Save & Exit (Stand Down)")
        
        choice = input("\nChoose option: ").strip()

        if choice == "0":
            show_path_selection(state)
            input("Enter to continue...")
        elif choice == "1":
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
            start_daily_gate(state)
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
