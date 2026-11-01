#!/usr/bin/env python3
"""
MIT OCW 6.100L Automated Lecture & Assignment Tracker
=====================================================

Monitors YouTube watch history (via local browser SQLite history or optional
playlist export), tracks your progress across MIT 6.100L (Fall 2022), maps each
watched lecture to the official MIT OCW calendar, audits your GitHub solutions
repository for completed code, and sends daily notifications at 00:00 (midnight)
via Email, WhatsApp, SMS, or Ubuntu Desktop Notification.

Key Capabilities:
  - YouTube History Detection: Scans Chrome, Brave, Edge, Firefox (including Ubuntu Snap)
  - GitHub Repo Audit: Analyzes solutions in your GitHub repo (counts completed vs left)
  - Calendar Alignment: Tells you which Finger Exercises & Problem Sets are DUE NOW
  - Notifications: Ubuntu Desktop Alert, Email (Gmail SMTP), WhatsApp & SMS (Twilio)
"""

import os
import sys
import glob
import json
import sqlite3
import shutil
import tempfile
import argparse
import logging
import re
import smtplib
import subprocess
import urllib.request
import urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple, Set

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------

STATE_FILE = "ocw_progress_state.json"
CONFIG_FILE = "ocw_tracker_config.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Total mandatory finger exercises in MIT 6.100L (Fall 2022)
# Lectures 1–20, 22, 23 (22 total; Lec 21, 24, 25, 26 have none)
ALL_FE_LECTURES = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23}
ALL_PSETS = {0, 1, 2, 3, 4, 5}

# ---------------------------------------------------------------------------
# MIT 6.100L Fall 2022 Course Schedule & Calendar Mapping
# Derived directly from the official MIT OpenCourseWare 6.100L syllabus
# ---------------------------------------------------------------------------

MIT_6100L_CALENDAR = {
    1: {
        "title": "Introduction to Python: knowledge, machines, objects, types, variables, bindings, IDEs",
        "readings": "Ch 1, Ch 2.1–2.2",
        "finger_ex_out": "Lecture 1 Finger Exercises (mandatory)",
        "finger_ex_due": None,
        "pset_out": "Problem Set 0 (Installation & survey - ungraded)",
        "pset_due": None,
        "quiz": None,
    },
    2: {
        "title": "Core Elements of Programs: strings, input/output, f-strings, operators, branching, indentation",
        "readings": "Ch 2.3–2.4",
        "finger_ex_out": "Lecture 2 Finger Exercises",
        "finger_ex_due": "Lecture 1 Finger Exercises",
        "pset_out": "Problem Set 1 (Part A: House Hunting, Part B: Saving with a raise, Part C: Bisection)",
        "pset_due": None,
        "quiz": None,
    },
    3: {
        "title": "Program Flow: control flow, loops",
        "readings": "Ch 2.5–2.8",
        "finger_ex_out": "Lecture 3 Finger Exercises",
        "finger_ex_due": "Lecture 2 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 1",
    },
    4: {
        "title": "Iteration, Simple Programs: guess and check, binary, fractions",
        "readings": "Ch 3.1, 3.3",
        "finger_ex_out": "Lecture 4 Finger Exercises",
        "finger_ex_due": "Lecture 3 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
    5: {
        "title": "Simple Algorithms: approximation method, floats",
        "readings": "Ch 3.2–3.3",
        "finger_ex_out": "Lecture 5 Finger Exercises",
        "finger_ex_due": "Lecture 4 Finger Exercises",
        "pset_out": None,
        "pset_due": "Problem Set 1 Halfway Hand-in",
        "quiz": "Microquiz 2",
    },
    6: {
        "title": "Simple Algorithms: bisection search, Newton-Raphson",
        "readings": "Ch 3.4–3.5",
        "finger_ex_out": "Lecture 6 Finger Exercises",
        "finger_ex_due": "Lecture 5 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
    7: {
        "title": "Functions: decomposition, abstraction, specifications",
        "readings": "Ch 4.1–4.2",
        "finger_ex_out": "Lecture 7 Finger Exercises",
        "finger_ex_due": "Lecture 6 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 3",
    },
    8: {
        "title": "Functions: environments, scope, functions as objects",
        "readings": "Ch 4.3–4.6",
        "finger_ex_out": "Lecture 8 Finger Exercises",
        "finger_ex_due": "Lecture 7 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
    9: {
        "title": "Tuples and Lists",
        "readings": "Ch 5.1–5.3",
        "finger_ex_out": "Lecture 9 Finger Exercises",
        "finger_ex_due": "Lecture 8 Finger Exercises",
        "pset_out": "Problem Set 2 (Hangman Game)",
        "pset_due": "Problem Set 1 (Final Code & Testcases)",
        "quiz": "Microquiz 4",
    },
    10: {
        "title": "List Operations, Mutability: mutation, aliasing, tricky loops",
        "readings": "Ch 5.3–5.5",
        "finger_ex_out": "Lecture 10 Finger Exercises",
        "finger_ex_due": "Lecture 9 Finger Exercises",
        "pset_out": None,
        "pset_due": "Problem Set 2 Halfway Hand-in",
        "quiz": None,
    },
    11: {
        "title": "Aliasing and Cloning, List Comprehensions",
        "readings": "Ch 5.3–5.5",
        "finger_ex_out": "Lecture 11 Finger Exercises",
        "finger_ex_due": "Lecture 10 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 5",
    },
    12: {
        "title": "More Functions as Objects, Keyword Args, Glass/Black Box Testing & Debugging",
        "readings": "Ch 4.4, Ch 8",
        "finger_ex_out": "Lecture 12 Finger Exercises",
        "finger_ex_due": "Lecture 11 Finger Exercises",
        "pset_out": "Problem Set 3 (Word Game / Scrabble)",
        "pset_due": "Problem Set 2 (Final Hangman)",
        "quiz": None,
    },
    13: {
        "title": "Exceptions, Assertions",
        "readings": "Ch 9",
        "finger_ex_out": "Lecture 13 Finger Exercises",
        "finger_ex_due": "Lecture 12 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 6",
    },
    14: {
        "title": "Dictionaries: keys, values, mutability, iteration",
        "readings": "Ch 5.7",
        "finger_ex_out": "Lecture 14 Finger Exercises",
        "finger_ex_due": "Lecture 13 Finger Exercises",
        "pset_out": None,
        "pset_due": "Problem Set 3 Halfway Hand-in",
        "quiz": None,
    },
    15: {
        "title": "Recursion: iteration vs recursion, inductive reasoning",
        "readings": "Ch 6.1",
        "finger_ex_out": "Lecture 15 Finger Exercises",
        "finger_ex_due": "Lecture 14 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 7",
    },
    16: {
        "title": "Recursion: Fibonacci, non-numerics, lists, Towers of Hanoi",
        "readings": "Ch 6.2–6.4",
        "finger_ex_out": "Lecture 16 Finger Exercises",
        "finger_ex_due": "Lecture 15 Finger Exercises",
        "pset_out": "Problem Set 4 (Caesar Cipher / Decryption)",
        "pset_due": "Problem Set 3 (Final Word Game)",
        "quiz": None,
    },
    17: {
        "title": "Object Oriented Programming: data abstraction, classes, instances, methods",
        "readings": "Ch 10.1",
        "finger_ex_out": "Lecture 17 Finger Exercises",
        "finger_ex_due": "Lecture 16 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 8",
    },
    18: {
        "title": "Object Oriented Programming: dunder methods, examples",
        "readings": "Ch 10.1",
        "finger_ex_out": "Lecture 18 Finger Exercises",
        "finger_ex_due": "Lecture 17 Finger Exercises",
        "pset_out": None,
        "pset_due": "Problem Set 4 Halfway Hand-in",
        "quiz": None,
    },
    19: {
        "title": "Inheritance: hierarchies, subclasses, method overriding",
        "readings": "Ch 10.2",
        "finger_ex_out": "Lecture 19 Finger Exercises",
        "finger_ex_due": "Lecture 18 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
    20: {
        "title": "Inheritance: fitness tracker OOP example",
        "readings": "Ch 10.4",
        "finger_ex_out": "Lecture 20 Finger Exercises",
        "finger_ex_due": "Lecture 19 Finger Exercises",
        "pset_out": "Problem Set 5 (Simulation & Visualization)",
        "pset_due": "Problem Set 4 (Final Cipher)",
        "quiz": None,
    },
    21: {
        "title": "Complexity: measuring efficiency, timing programs, counting operations",
        "readings": "Ch 11",
        "finger_ex_out": None,
        "finger_ex_due": "Lecture 20 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 9",
    },
    22: {
        "title": "Complexity: Big-Oh notation, Big-Theta notation, relations & classes",
        "readings": "Ch 11",
        "finger_ex_out": "Lecture 22 Finger Exercises",
        "finger_ex_due": None,
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
    23: {
        "title": "Analyzing Complexity & Search: linear search, bisection search",
        "readings": "Ch 12.1",
        "finger_ex_out": "Lecture 23 Finger Exercises",
        "finger_ex_due": "Lecture 22 Finger Exercises",
        "pset_out": None,
        "pset_due": "Problem Set 5 Halfway Hand-in",
        "quiz": None,
    },
    24: {
        "title": "Sorting Algorithms: bogo, bubble, selection, merge sort",
        "readings": "Ch 12.2",
        "finger_ex_out": None,
        "finger_ex_due": "Lecture 23 Finger Exercises",
        "pset_out": None,
        "pset_due": None,
        "quiz": "Microquiz 10",
    },
    25: {
        "title": "Visualization Library (pylab/matplotlib)",
        "readings": "Ch 13",
        "finger_ex_out": None,
        "finger_ex_due": None,
        "pset_out": None,
        "pset_due": "Problem Set 5 (Final Simulation Project)",
        "quiz": None,
    },
    26: {
        "title": "Extras: memory layout, hashing, simulations, wrap-up",
        "readings": "Ch 12.3, Ch 17",
        "finger_ex_out": None,
        "finger_ex_due": None,
        "pset_out": None,
        "pset_due": None,
        "quiz": None,
    },
}

# ---------------------------------------------------------------------------
# GitHub Repository Auditor (Searches for completed FE & PS)
# ---------------------------------------------------------------------------

def parse_github_url(repo_url: str):
    """
    Extracts (owner, repo, branch, subpath) from GitHub URL or 'owner/repo' string.
    Supports URLs with subpaths like:
      https://github.com/dawoodiqbal184/cs300s/tree/main/MIT_6.100L
    """
    clean_url = repo_url.strip().rstrip("/")
    m = re.search(r"github\.com[/:]([^/]+)/([^/]+?)(?:\.git)?(?:/tree/([^/]+)(?:/(.+))?)?$", clean_url)
    if m:
        return m.group(1), m.group(2), m.group(3), m.group(4)
    parts = clean_url.split("/")
    if len(parts) == 2 and not clean_url.startswith("http"):
        return parts[0], parts[1], None, None
    return None


def fetch_github_repo_files(repo_url: str, token: Optional[str] = None, branch: Optional[str] = None) -> List[str]:
    """
    Fetches the recursive file tree from GitHub's REST API or local directory.
    Zero external dependencies (uses standard urllib).
    """
    expanded_path = os.path.expanduser(repo_url)
    if os.path.isdir(expanded_path):
        file_list = []
        for root, _, filenames in os.walk(expanded_path):
            if ".git" in root or "__pycache__" in root:
                continue
            for f in filenames:
                file_list.append(os.path.relpath(os.path.join(root, f), expanded_path))
        logging.info(f"Retrieved {len(file_list)} files from local directory: {expanded_path}")
        return file_list

    parsed = parse_github_url(repo_url)
    if not parsed:
        logging.error(f"Invalid GitHub repository URL: {repo_url}")
        return []

    owner, repo, url_branch, subpath = parsed
    effective_branch = branch or url_branch

    headers = {
        "User-Agent": "MIT-OCW-6.100L-Tracker",
        "Accept": "application/vnd.github.v3+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    if not effective_branch:
        repo_api_url = f"https://api.github.com/repos/{owner}/{repo}"
        try:
            req = urllib.request.Request(repo_api_url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                repo_data = json.loads(resp.read().decode("utf-8"))
                effective_branch = repo_data.get("default_branch", "main")
        except Exception as e:
            logging.warning(f"Could not fetch repo metadata ({e}); defaulting to 'main'")
            effective_branch = "main"

    tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{effective_branch}?recursive=1"
    try:
        req = urllib.request.Request(tree_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            tree_data = json.loads(resp.read().decode("utf-8"))
            tree_items = tree_data.get("tree", [])
            file_paths = [item["path"] for item in tree_items if item.get("type") in ("blob", "tree")]
            logging.info(f"Retrieved {len(file_paths)} files from GitHub repo '{owner}/{repo}' ({effective_branch})")
            
            if subpath:
                subpath_clean = subpath.strip("/")
                file_paths = [p for p in file_paths if p.startswith(subpath_clean + "/") or p == subpath_clean]
                logging.info(f"Filtered to {len(file_paths)} files inside subfolder '{subpath_clean}'")
                
            return file_paths
    except Exception as e:
        logging.error(f"Failed to fetch GitHub tree from '{tree_url}': {e}")
        return []

    owner, repo = parsed
    headers = {
        "User-Agent": "MIT-OCW-6.100L-Tracker",
        "Accept": "application/vnd.github.v3+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # Determine branch if not specified
    if not branch:
        repo_api_url = f"https://api.github.com/repos/{owner}/{repo}"
        try:
            req = urllib.request.Request(repo_api_url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                repo_data = json.loads(resp.read().decode("utf-8"))
                branch = repo_data.get("default_branch", "main")
        except Exception as e:
            logging.warning(f"Could not fetch repo metadata ({e}); defaulting to 'main'")
            branch = "main"

    tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
    try:
        req = urllib.request.Request(tree_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            tree_data = json.loads(resp.read().decode("utf-8"))
            tree_items = tree_data.get("tree", [])
            file_paths = [item["path"] for item in tree_items if item.get("type") in ("blob", "tree")]
            logging.info(f"Retrieved {len(file_paths)} files from GitHub repo '{owner}/{repo}' ({branch})")
            return file_paths
    except Exception as e:
        logging.error(f"Failed to fetch GitHub tree from '{tree_url}': {e}")
        return []


def audit_repository_progress(file_list: List[str]) -> Dict:
    """
    Inspects repository filenames to detect completed Finger Exercises (L1, L2... fe1...)
    and Problem Sets (ps0, ps1...).
    """
    completed_fe: Set[int] = set()
    completed_ps: Set[int] = set()

    for path in file_list:
        p_lower = path.lower()

        # Match L1, L2, L10, fe1, lec2, lecture_03, ex4
        fe_match = re.search(r"(?:^|[/_\s-])(?:l|fe|lec(?:ture)?|finger[_\s-]?ex(?:ercise)?|ex)[/_\s-]?0?([1-9]|1[0-9]|2[0-6])(?=[/_\.\s-]|$)", p_lower)
        if fe_match:
            lec = int(fe_match.group(1))
            if lec in ALL_FE_LECTURES:
                completed_fe.add(lec)

        # Match Problem Sets (e.g. ps0.py, ps1a.py, pset2/hangman.py, problem_set_3.py)
        ps_match = re.search(r"(?:pset|problem[_\s-]?set|ps)[/_\s-]?0?([0-5])[a-z]?(?=[/_\.\s-]|$)", p_lower)
        if ps_match:
            pset_num = int(ps_match.group(1))
            if pset_num in ALL_PSETS:
                completed_ps.add(pset_num)

    fe_left = sorted(list(ALL_FE_LECTURES - completed_fe))
    ps_left = sorted(list(ALL_PSETS - completed_ps))

    return {
        "fe_completed": sorted(list(completed_fe)),
        "fe_completed_count": len(completed_fe),
        "fe_total_count": len(ALL_FE_LECTURES),
        "fe_left": fe_left,
        "fe_left_count": len(fe_left),
        "ps_completed": sorted(list(completed_ps)),
        "ps_completed_count": len(completed_ps),
        "ps_total_count": len(ALL_PSETS),
        "ps_left": ps_left,
        "ps_left_count": len(ps_left),
    }


def compute_historical_backlog(highest_lec: int, completed_fe: Set[int], completed_ps: Set[int]) -> Dict:
    """
    Computes all previous Finger Exercises and Problem Sets that should have been
    completed by highest_lec, and identifies which specific ones are MISSING.
    """
    # In 6.100L, Lecture k finger exercise is due before Lecture k+1.
    expected_fe = {lec for lec in ALL_FE_LECTURES if lec < highest_lec}
    missing_fe = sorted(list(expected_fe - completed_fe))
    completed_fe_so_far = sorted(list(expected_fe & completed_fe))

    # Expected Problem Sets up to current milestone
    expected_ps = set()
    if highest_lec >= 1:
        expected_ps.add(0) # PS 0 (Installation & survey)
    if highest_lec >= 9:
        expected_ps.add(1) # PS 1 Final due at Lec 9
    if highest_lec >= 12:
        expected_ps.add(2) # PS 2 Final due at Lec 12
    if highest_lec >= 16:
        expected_ps.add(3) # PS 3 Final due at Lec 16
    if highest_lec >= 20:
        expected_ps.add(4) # PS 4 Final due at Lec 20
    if highest_lec >= 25:
        expected_ps.add(5) # PS 5 Final due at Lec 25

    missing_ps = sorted(list(expected_ps - completed_ps))
    completed_ps_so_far = sorted(list(expected_ps & completed_ps))

    return {
        "expected_fe": sorted(list(expected_fe)),
        "missing_fe": missing_fe,
        "completed_fe_so_far": completed_fe_so_far,
        "missing_fe_labels": [f"L{x}" for x in missing_fe],
        "completed_fe_labels": [f"L{x}" for x in completed_fe_so_far],
        "expected_ps": sorted(list(expected_ps)),
        "missing_ps": missing_ps,
        "missing_ps_labels": [f"PS {x}" for x in missing_ps],
        "completed_ps_labels": [f"PS {x}" for x in completed_ps_so_far],
    }


# ---------------------------------------------------------------------------
# Browser History Detection & Extraction (With Full Ubuntu & Snap Support)
# ---------------------------------------------------------------------------

def get_browser_history_paths() -> List[Tuple[str, str]]:
    paths = []
    home = os.path.expanduser("~")

    # Windows
    localappdata = os.environ.get("LOCALAPPDATA", "")
    appdata = os.environ.get("APPDATA", "")
    if sys.platform.startswith("win"):
        if localappdata:
            paths.append(("Chrome", os.path.join(localappdata, r"Google\Chrome\User Data\Default\History")))
            paths.append(("Brave", os.path.join(localappdata, r"BraveSoftware\Brave-Browser\User Data\Default\History")))
            paths.append(("Edge", os.path.join(localappdata, r"Microsoft\Edge\User Data\Default\History")))
        if appdata:
            firefox_base = os.path.join(appdata, r"Mozilla\Firefox\Profiles")
            if os.path.exists(firefox_base):
                for p in glob.glob(os.path.join(firefox_base, "*", "places.sqlite")):
                    paths.append(("Firefox", p))

    # macOS
    elif sys.platform == "darwin":
        paths.append(("Chrome", os.path.join(home, "Library/Application Support/Google/Chrome/Default/History")))
        paths.append(("Brave", os.path.join(home, "Library/Application Support/BraveSoftware/Brave-Browser/Default/History")))
        paths.append(("Edge", os.path.join(home, "Library/Application Support/Microsoft Edge/Default/History")))
        firefox_base = os.path.join(home, "Library/Application Support/Firefox/Profiles")
        if os.path.exists(firefox_base):
            for p in glob.glob(os.path.join(firefox_base, "*", "places.sqlite")):
                paths.append(("Firefox", p))

    # Linux (Ubuntu, Debian, Fedora, Arch)
    else:
        paths.append(("Chrome", os.path.join(home, ".config/google-chrome/Default/History")))
        paths.append(("Chromium", os.path.join(home, ".config/chromium/Default/History")))
        paths.append(("Brave", os.path.join(home, ".config/BraveSoftware/Brave-Browser/Default/History")))
        paths.append(("Edge", os.path.join(home, ".config/microsoft-edge/Default/History")))

        for p in glob.glob(os.path.join(home, ".mozilla/firefox/*/places.sqlite")):
            paths.append(("Firefox", p))

        # Ubuntu Snap packages
        snap_firefox = os.path.join(home, "snap/firefox/common/.mozilla/firefox")
        if os.path.exists(snap_firefox):
            for p in glob.glob(os.path.join(snap_firefox, "*/places.sqlite")):
                paths.append(("Firefox (Ubuntu Snap)", p))

        snap_chromium = os.path.join(home, "snap/chromium/current/.config/chromium/Default/History")
        if os.path.exists(snap_chromium):
            paths.append(("Chromium (Ubuntu Snap)", snap_chromium))

        snap_brave = os.path.join(home, "snap/brave/current/.config/BraveSoftware/Brave-Browser/Default/History")
        if os.path.exists(snap_brave):
            paths.append(("Brave (Ubuntu Snap)", snap_brave))

    return [(b, p) for b, p in paths if os.path.exists(p)]


def extract_lecture_number(title: str, url: str) -> Optional[int]:
    text = f"{title} {url}"
    is_mit_6100l = bool(
        re.search(r"6\.100L|6\.100\b", text, re.IGNORECASE) or
        ("mit" in text.lower() and ("introduction to cs" in text.lower() or "programming using python" in text.lower()))
    )
    if not is_mit_6100l:
        return None

    match = re.search(r"\b(?:Lecture|Lec\.?)\s*([0-9]{1,2})\b", text, re.IGNORECASE)
    if match:
        lec_num = int(match.group(1))
        if 1 <= lec_num <= 26:
            return lec_num
    return None


def query_browser_history_for_lectures(since_hours: int = 24) -> Set[int]:
    watched_lectures: Set[int] = set()
    history_files = get_browser_history_paths()

    if not history_files:
        logging.warning("No standard browser history database found.")
        return watched_lectures

    since_time = datetime.now(timezone.utc) - timedelta(hours=since_hours)
    chrome_epoch_offset = 11644473600

    for browser_name, db_path in history_files:
        temp_dir = tempfile.mkdtemp()
        temp_db = os.path.join(temp_dir, "history_copy.sqlite")
        try:
            shutil.copy2(db_path, temp_db)
            conn = sqlite3.connect(temp_db)
            cursor = conn.cursor()

            if "Firefox" in browser_name:
                cutoff_micros = int(since_time.timestamp() * 1_000_000)
                query = """
                    SELECT url, title, last_visit_date
                    FROM moz_places
                    WHERE (url LIKE '%youtube.com/watch%' OR url LIKE '%youtu.be%')
                      AND last_visit_date >= ?
                """
                cursor.execute(query, (cutoff_micros,))
            else:
                cutoff_chrome = int((since_time.timestamp() + chrome_epoch_offset) * 1_000_000)
                query = """
                    SELECT url, title, last_visit_time
                    FROM urls
                    WHERE (url LIKE '%youtube.com/watch%' OR url LIKE '%youtu.be%')
                      AND last_visit_time >= ?
                """
                cursor.execute(query, (cutoff_chrome,))

            rows = cursor.fetchall()
            for url, title, _ in rows:
                title = title or ""
                lec = extract_lecture_number(title, url)
                if lec:
                    watched_lectures.add(lec)
                    logging.info(f"Detected watched lecture {lec} in {browser_name}: '{title}'")

            conn.close()
        except Exception as e:
            logging.debug(f"Could not read {browser_name} history: {e}")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    return watched_lectures


# ---------------------------------------------------------------------------
# State Management
# ---------------------------------------------------------------------------

def load_state() -> Dict:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Failed to read state file: {e}")
    return {
        "highest_lecture_watched": 0,
        "completed_lectures": [],
        "last_run_timestamp": None,
    }


def save_state(state: Dict):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


# ---------------------------------------------------------------------------
# Evaluation & Progress Synthesis
# ---------------------------------------------------------------------------

def evaluate_progress(newly_watched: Set[int], state: Dict, repo_audit: Optional[Dict] = None) -> Dict:
    all_completed = set(state.get("completed_lectures", [])) | newly_watched
    highest_lec = max(all_completed) if all_completed else state.get("highest_lecture_watched", 0)

    active_finger_ex_due = []
    active_pset_due = []
    new_finger_ex_assigned = []
    new_pset_assigned = []
    upcoming_tasks = []

    # Check due items from calendar
    if highest_lec > 0 and highest_lec in MIT_6100L_CALENDAR:
        current_info = MIT_6100L_CALENDAR[highest_lec]
        if current_info.get("finger_ex_due"):
            active_finger_ex_due.append(current_info["finger_ex_due"])
        if current_info.get("pset_due"):
            active_pset_due.append(current_info["pset_due"])
        if current_info.get("finger_ex_out"):
            new_finger_ex_assigned.append(current_info["finger_ex_out"])
        if current_info.get("pset_out"):
            new_pset_assigned.append(current_info["pset_out"])

        next_lec = highest_lec + 1
        if next_lec in MIT_6100L_CALENDAR:
            next_info = MIT_6100L_CALENDAR[next_lec]
            if next_info.get("finger_ex_due"):
                upcoming_tasks.append(f"At Lecture {next_lec}: {next_info['finger_ex_due']} will be DUE")
            if next_info.get("pset_due"):
                upcoming_tasks.append(f"At Lecture {next_lec}: {next_info['pset_due']} will be DUE")

    # Reconciliation between what is due and what is actually in GitHub
    reconciliation_alerts = []
    if repo_audit:
        fe_in_repo = set(repo_audit["fe_completed"])
        # Check if the due finger exercise is committed in repo
        for due_fe_str in active_finger_ex_due:
            m = re.search(r"Lecture\s*(\d+)", due_fe_str)
            if m:
                target_lec = int(m.group(1))
                if target_lec in fe_in_repo:
                    reconciliation_alerts.append(f"[OK] Lecture {target_lec} Finger Exercise is COMMITTED in repo.")
                else:
                    reconciliation_alerts.append(f"[MISSING] Lecture {target_lec} Finger Exercise is DUE but NOT in repo yet!")

    backlog = None
    if repo_audit and highest_lec > 1:
        backlog = compute_historical_backlog(
            highest_lec=highest_lec,
            completed_fe=set(repo_audit["fe_completed"]),
            completed_ps=set(repo_audit["ps_completed"])
        )

    return {
        "newly_watched": sorted(list(newly_watched)),
        "all_completed": sorted(list(all_completed)),
        "highest_lecture": highest_lec,
        "active_finger_ex_due": active_finger_ex_due,
        "active_pset_due": active_pset_due,
        "new_finger_ex_assigned": new_finger_ex_assigned,
        "new_pset_assigned": new_pset_assigned,
        "upcoming_tasks": upcoming_tasks,
        "repo_audit": repo_audit,
        "backlog": backlog,
        "reconciliation_alerts": reconciliation_alerts,
    }


# ---------------------------------------------------------------------------
# Notification Senders
# ---------------------------------------------------------------------------

def send_ubuntu_desktop_notification(report: Dict) -> bool:
    notify_send_path = shutil.which("notify-send")
    if not notify_send_path:
        return False

    title = f"MIT 6.100L: Lecture {report['highest_lecture']}/26 Status"
    summary_parts = []
    if report["active_finger_ex_due"]:
        summary_parts.append(f"DUE: {', '.join(report['active_finger_ex_due'])}")
    if report["active_pset_due"]:
        summary_parts.append(f"DUE: {', '.join(report['active_pset_due'])}")
    if report.get("repo_audit"):
        r = report["repo_audit"]
        summary_parts.append(f"Repo: FE {r['fe_completed_count']}/{r['fe_total_count']}, PS {r['ps_completed_count']}/{r['ps_total_count']}")

    body = "\n".join(summary_parts) if summary_parts else "All caught up on 6.100L!"
    try:
        subprocess.run([notify_send_path, "-a", "MIT 6.100L Tracker", "-u", "normal", title, body], check=False)
        logging.info("Triggered Ubuntu desktop notification.")
        return True
    except Exception as e:
        logging.debug(f"Desktop notification failed: {e}")
        return False


def send_email_notification(report: Dict, config: Dict) -> bool:
    email_cfg = config.get("email", {})
    if not email_cfg.get("enabled", False):
        return False

    smtp_host = email_cfg.get("smtp_host", "smtp.gmail.com")
    smtp_port = email_cfg.get("smtp_port", 465)
    sender = email_cfg.get("sender_email")
    password = email_cfg.get("sender_password")
    recipient = email_cfg.get("recipient_email")

    if not sender or not password or not recipient:
        logging.warning("Email notification skipped: missing credentials.")
        return False

    subject = f"MIT 6.100L Daily Briefing: Lecture {report['highest_lecture']}/26 Status"

    body_lines = [
        f"MIT OCW 6.100L Daily Progress Report ({datetime.now().strftime('%Y-%m-%d')})",
        "=" * 55,
        f"Highest Lecture Watched: Lecture {report['highest_lecture']} of 26",
    ]
    if report["newly_watched"]:
        body_lines.append(f"Lectures Watched Today: {', '.join(f'Lecture {l}' for l in report['newly_watched'])}")
    else:
        body_lines.append("No new lectures logged in YouTube history today.")

    # GitHub Repo Audit Section
    if report.get("repo_audit"):
        ra = report["repo_audit"]
        body_lines.extend([
            "\n" + "-" * 55,
            "GITHUB CODE AUDIT (Completed vs Remaining):",
            f"  * Finger Exercises Done: {ra['fe_completed_count']}/{ra['fe_total_count']} (Remaining: {ra['fe_left_count']})",
            f"    - Completed: {ra['fe_completed']}",
            f"    - Remaining to Do: {ra['fe_left']}",
            f"  * Problem Sets Done:     {ra['ps_completed_count']}/{ra['ps_total_count']} (Remaining: {ra['ps_left_count']})",
            f"    - Completed: {['PS ' + str(x) for x in ra['ps_completed']]}",
            f"    - Remaining to Do: {['PS ' + str(x) for x in ra['ps_left']]}",
        ])

    # Calendar Due Now
    body_lines.extend(["\n" + "-" * 55, "CALENDAR STATUS (Deadlines & Assignments):"])
    if report["active_finger_ex_due"]:
        for item in report["active_finger_ex_due"]:
            body_lines.append(f"  * [DUE NOW]: {item}")
    else:
        body_lines.append("  * No finger exercises due today.")

    if report["active_pset_due"]:
        for item in report["active_pset_due"]:
            body_lines.append(f"  * [DUE NOW]: {item}")
    else:
        body_lines.append("  * No problem sets due at this milestone.")

    if report.get("reconciliation_alerts"):
        body_lines.append("\n[Repo Verification]:")
        for alert in report["reconciliation_alerts"]:
            body_lines.append(f"  * {alert}")

    if report["new_finger_ex_assigned"] or report["new_pset_assigned"]:
        body_lines.append("\n[Newly Assigned to Start]:")
        for item in report["new_finger_ex_assigned"]:
            body_lines.append(f"  * {item}")
        for item in report["new_pset_assigned"]:
            body_lines.append(f"  * {item}")

    if report["upcoming_tasks"]:
        body_lines.append("\n[Next Lecture Preview]:")
        for task in report["upcoming_tasks"]:
            body_lines.append(f"  * {task}")

    body_lines.append("\nMIT OCW Course Link: https://ocw.mit.edu/courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.attach(MIMEText("\n".join(body_lines), "plain"))

    # Use direct SSL on port 465, or STARTTLS on port 587
    try:
        if int(smtp_port) == 465:
            with smtplib.SMTP_SSL(smtp_host, 465, timeout=15) as server:
                server.login(sender, password)
                server.sendmail(sender, recipient, msg.as_string())
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.starttls()
                server.login(sender, password)
                server.sendmail(sender, recipient, msg.as_string())
        logging.info(f"Email notification successfully sent to {recipient} (via port {smtp_port})")
        return True
    except Exception as e:
        if int(smtp_port) != 465:
            logging.info(f"Port {smtp_port} failed ({e}); falling back to direct SSL (port 465)...")
            try:
                with smtplib.SMTP_SSL(smtp_host, 465, timeout=15) as server:
                    server.login(sender, password)
                    server.sendmail(sender, recipient, msg.as_string())
                logging.info(f"Email notification successfully sent to {recipient} (via SSL port 465)")
                return True
            except Exception as e2:
                logging.error(f"Failed to send email: {e2}")
                return False
        else:
            logging.error(f"Failed to send email: {e}")
            return False


def send_discord_webhook(report: Dict, config: Dict) -> bool:
    """
    Sends rich embedded notification to a Discord channel via webhook.
    Works instantly on Discord mobile and desktop apps.
    """
    discord_cfg = config.get("discord", {})
    if not discord_cfg.get("enabled", False):
        return False

    webhook_url = discord_cfg.get("webhook_url")
    if not webhook_url:
        logging.warning("Discord notification skipped: missing webhook_url.")
        return False

    logging.info("Delivering notification via Discord Webhook...")

    # Color: Red if there is a missing backlog, else Blue/Green
    has_backlog = bool(report.get("backlog") and report["backlog"].get("missing_fe"))
    color = 0xef4444 if has_backlog else 0x3b82f6

    fields = []
    if report.get("backlog"):
        b = report["backlog"]
        missing_fe_str = ", ".join(b["missing_fe_labels"]) if b["missing_fe"] else "None (All up to date!)"
        missing_ps_str = ", ".join(b["missing_ps_labels"]) if b["missing_ps"] else "None (All up to date!)"
        fields.append({
            "name": f"🚨 Missing Work Backlog (Up to Lec {report['highest_lecture']})",
            "value": f"**Missing FE:** {missing_fe_str}\n**Missing PS:** {missing_ps_str}",
            "inline": False
        })

    due_today = []
    if report["active_finger_ex_due"]:
        due_today.extend(report["active_finger_ex_due"])
    if report["active_pset_due"]:
        due_today.extend(report["active_pset_due"])
    fields.append({
        "name": "⏰ Due Today",
        "value": "\n".join(f"• {x}" for x in due_today) if due_today else "None due today.",
        "inline": False
    })

    assigned = []
    if report["new_finger_ex_assigned"]:
        assigned.extend(report["new_finger_ex_assigned"])
    if report["new_pset_assigned"]:
        assigned.extend(report["new_pset_assigned"])
    if assigned:
        fields.append({
            "name": "📚 Newly Assigned to Start",
            "value": "\n".join(f"• {x}" for x in assigned),
            "inline": False
        })

    if report.get("repo_audit"):
        ra = report["repo_audit"]
        fields.append({
            "name": "📊 GitHub Repository Total",
            "value": f"Finger Exercises: {ra['fe_completed_count']}/{ra['fe_total_count']}\nProblem Sets: {ra['ps_completed_count']}/{ra['ps_total_count']}",
            "inline": True
        })

    payload = {
        "username": "MIT 6.100L Tracker",
        "avatar_url": "https://ocw.mit.edu/static_shared/images/ocw_mast.png",
        "embeds": [{
            "title": f"MIT 6.100L Daily Briefing: Lecture {report['highest_lecture']}/26",
            "url": "https://ocw.mit.edu/courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/",
            "color": color,
            "fields": fields,
            "footer": {"text": f"MIT OCW 6.100L Tracker • {datetime.now().strftime('%Y-%m-%d %H:%M')}"}
        }]
    }

    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=req_data,
        headers={"Content-Type": "application/json", "User-Agent": "MIT-OCW-Tracker/1.0"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if resp.status in (200, 204):
                logging.info("SUCCESS: Notification delivered to Discord!")
                return True
    except Exception as e:
        logging.error(f"Failed to send Discord notification: {e}")
        return False
    return False


def generate_html_dashboard(report: Dict, filename: str = "dashboard.html") -> str:
    """
    Generates a standalone, beautiful HTML dashboard with dark mode, interactive
    filters, backlog badges, and syllabus checklist that can be opened in any browser.
    """
    highest_lec = report["highest_lecture"]
    pct = int((highest_lec / 26) * 100) if highest_lec else 0

    repo_audit = report.get("repo_audit") or {}
    backlog = report.get("backlog") or {}
    fe_done = set(repo_audit.get("fe_completed", []))
    ps_done = set(repo_audit.get("ps_completed", []))

    missing_fe = set(backlog.get("missing_fe", []))
    missing_ps = set(backlog.get("missing_ps", []))

    # Build Table Rows
    rows_html = []
    for lec_num in range(1, 27):
        lec_info = MIT_6100L_CALENDAR[lec_num]
        title = lec_info["title"]
        readings = lec_info["readings"]

        # Finger exercise status
        has_fe = lec_num in ALL_FE_LECTURES
        if not has_fe:
            fe_badge = '<span class="badge badge-neutral">No Exercise</span>'
            fe_status = "none"
        elif lec_num in fe_done:
            fe_badge = f'<span class="badge badge-success">✓ L{lec_num} in Git</span>'
            fe_status = "done"
        elif lec_num in missing_fe:
            fe_badge = f'<span class="badge badge-danger">⚠ L{lec_num} Missing (Overdue)</span>'
            fe_status = "missing"
        elif lec_num == highest_lec - 1 or (highest_lec in MIT_6100L_CALENDAR and lec_info.get("finger_ex_due")):
            fe_badge = f'<span class="badge badge-warning">⚡ Due Now</span>'
            fe_status = "due"
        elif lec_num == highest_lec:
            fe_badge = f'<span class="badge badge-info">+ Assigned Today</span>'
            fe_status = "assigned"
        else:
            fe_badge = f'<span class="badge badge-neutral">Upcoming</span>'
            fe_status = "upcoming"

        # Problem set status
        pset_due = lec_info.get("pset_due")
        pset_out = lec_info.get("pset_out")
        pset_text = []
        if pset_due:
            pset_text.append(f'<div class="ps-due"><b>DUE:</b> {pset_due}</div>')
        if pset_out:
            pset_text.append(f'<div class="ps-out"><b>OUT:</b> {pset_out}</div>')
        pset_html = "".join(pset_text) if pset_text else '<span class="text-muted">—</span>'

        is_current = (lec_num == highest_lec)
        current_cls = "row-current" if is_current else ""
        row_filter_cls = f"row-status-{fe_status}"

        rows_html.append(f"""
        <tr class="{current_cls} {row_filter_cls}" data-status="{fe_status}">
            <td class="col-lec"><b>L{lec_num}</b> {'<span class="badge badge-current">CURRENT</span>' if is_current else ''}</td>
            <td class="col-title">{title}</td>
            <td class="col-readings text-muted">{readings}</td>
            <td class="col-fe">{fe_badge}</td>
            <td class="col-ps">{pset_html}</td>
        </tr>
        """)

    table_rows = "".join(rows_html)

    # Missing summaries
    missing_fe_badges = "".join(f'<span class="pill pill-danger">L{x}</span>' for x in sorted(list(missing_fe))) if missing_fe else '<span class="text-success">Zero missing exercises! All caught up.</span>'
    missing_ps_badges = "".join(f'<span class="pill pill-danger">PS {x}</span>' for x in sorted(list(missing_ps))) if missing_ps else '<span class="text-success">All assigned problem sets are in Git!</span>'

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MIT OCW 6.100L Progress Dashboard</title>
<style>
:root {{
    --bg-dark: #0f172a;
    --card-bg: #1e293b;
    --card-border: #334155;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --primary: #3b82f6;
    --danger: #ef4444;
    --success: #10b981;
    --warning: #f59e0b;
    --info: #06b6d4;
}}
* {{ box-sizing: border-box; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg-dark);
    color: var(--text-main);
    margin: 0;
    padding: 32px 20px;
    line-height: 1.5;
}}
.container {{ max-width: 1100px; margin: 0 auto; }}
.header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--card-border);
    padding-bottom: 20px;
    margin-bottom: 28px;
}}
.header h1 {{ margin: 0; font-size: 26px; font-weight: 700; color: #fff; }}
.header-meta {{ color: var(--text-muted); font-size: 14px; text-align: right; }}

.grid-stats {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
}}
.card {{
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 12px;
    padding: 20px;
}}
.card-stat h3 {{ margin: 0 0 6px 0; font-size: 13px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); }}
.card-stat .val {{ font-size: 28px; font-weight: 800; color: #fff; }}

.progress-container {{ margin-bottom: 28px; }}
.progress-bar-bg {{ background: #334155; height: 14px; border-radius: 9999px; overflow: hidden; margin-top: 8px; }}
.progress-bar-fill {{ background: linear-gradient(90deg, #3b82f6, #60a5fa); height: 100%; width: {pct}%; border-radius: 9999px; transition: width 0.4s ease; }}

.card-alert {{
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.3);
    margin-bottom: 24px;
}}
.card-alert h2 {{ margin: 0 0 10px 0; font-size: 18px; color: #fca5a5; display: flex; align-items: center; gap: 8px; }}
.pill-list {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }}
.pill {{ padding: 4px 10px; border-radius: 6px; font-size: 13px; font-weight: 700; }}
.pill-danger {{ background: rgba(239, 68, 68, 0.25); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.5); }}

.filter-bar {{
    display: flex;
    gap: 10px;
    margin-bottom: 16px;
    align-items: center;
}}
.btn-filter {{
    background: #334155;
    color: #e2e8f0;
    border: none;
    padding: 8px 16px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
}}
.btn-filter.active {{ background: var(--primary); color: #fff; }}

table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 12px;
    overflow: hidden;
}}
th, td {{ padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--card-border); vertical-align: top; }}
th {{ background: #162032; color: var(--text-muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; }}
tr:last-child td {{ border-bottom: none; }}
.row-current {{ background: rgba(59, 130, 246, 0.08); border-left: 4px solid var(--primary); }}

.badge {{ display: inline-block; padding: 4px 10px; border-radius: 9999px; font-size: 12px; font-weight: 600; }}
.badge-success {{ background: rgba(16, 185, 129, 0.2); color: #6ee7b7; }}
.badge-danger {{ background: rgba(239, 68, 68, 0.2); color: #fca5a5; }}
.badge-warning {{ background: rgba(245, 158, 11, 0.2); color: #fde68a; }}
.badge-info {{ background: rgba(6, 182, 212, 0.2); color: #a5f3fc; }}
.badge-neutral {{ background: #334155; color: #94a3b8; }}
.badge-current {{ background: var(--primary); color: #fff; margin-left: 6px; font-size: 10px; }}

.ps-due {{ color: #fca5a5; margin-bottom: 4px; }}
.ps-out {{ color: #93c5fd; }}
.text-muted {{ color: var(--text-muted); }}
.text-success {{ color: #6ee7b7; }}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <div>
            <h1>MIT OCW 6.100L Progress Dashboard</h1>
            <div style="color: var(--primary); font-weight: 600; margin-top: 4px;">Introduction to Computer Science and Programming in Python</div>
        </div>
        <div class="header-meta">
            <div>Last Scan: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
            <div>Target: <code>cs300s/MIT_6.100L</code></div>
        </div>
    </div>

    <div class="grid-stats">
        <div class="card card-stat">
            <h3>Lecture Milestone</h3>
            <div class="val">{highest_lec} <span style="font-size: 16px; color: var(--text-muted);">/ 26</span></div>
        </div>
        <div class="card card-stat">
            <h3>Finger Exercises in Git</h3>
            <div class="val">{len(fe_done)} <span style="font-size: 16px; color: var(--text-muted);">/ 22</span></div>
        </div>
        <div class="card card-stat">
            <h3>Problem Sets in Git</h3>
            <div class="val">{len(ps_done)} <span style="font-size: 16px; color: var(--text-muted);">/ 6</span></div>
        </div>
        <div class="card card-stat">
            <h3>Missing Backlog</h3>
            <div class="val" style="color: {'#ef4444' if (missing_fe or missing_ps) else '#10b981'};">{len(missing_fe) + len(missing_ps)} items</div>
        </div>
    </div>

    <div class="card progress-container">
        <div style="display: flex; justify-content: space-between; font-weight: 600; font-size: 14px;">
            <span>Course Progress</span>
            <span>{pct}% ({highest_lec}/26 Lectures)</span>
        </div>
        <div class="progress-bar-bg">
            <div class="progress-bar-fill"></div>
        </div>
    </div>

    <!-- Alert for Missing Backlog -->
    <div class="card card-alert">
        <h2>⚠️ Attention: Incomplete Work Up to Lecture {highest_lec}</h2>
        <div style="margin-bottom: 8px;">
            <b>Missing Finger Exercises:</b>
            <div class="pill-list">{missing_fe_badges}</div>
        </div>
        <div>
            <b>Missing Problem Sets:</b>
            <div class="pill-list">{missing_ps_badges}</div>
        </div>
    </div>

    <!-- Filter Buttons -->
    <div class="filter-bar">
        <span style="font-size: 13px; font-weight: 600; color: var(--text-muted);">Filter Matrix:</span>
        <button class="btn-filter active" onclick="filterTable('all', this)">All (26)</button>
        <button class="btn-filter" onclick="filterTable('missing', this)">Missing Backlog Only</button>
        <button class="btn-filter" onclick="filterTable('done', this)">Completed in Git</button>
    </div>

    <!-- Matrix Table -->
    <table>
        <thead>
            <tr>
                <th style="width: 100px;">Lecture</th>
                <th>Topic & Concepts</th>
                <th style="width: 140px;">Readings</th>
                <th style="width: 220px;">Finger Exercise Status</th>
                <th style="width: 240px;">Problem Set Schedule</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
</div>

<script>
function filterTable(filter, btn) {{
    document.querySelectorAll('.btn-filter').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const rows = document.querySelectorAll('tbody tr');
    rows.forEach(row => {{
        const status = row.getAttribute('data-status');
        if (filter === 'all') {{
            row.style.display = '';
        }} else if (filter === 'missing') {{
            row.style.display = (status === 'missing' || status === 'due') ? '' : 'none';
        }} else if (filter === 'done') {{
            row.style.display = (status === 'done') ? '' : 'none';
        }}
    }});
}}
</script>
</body>
</html>"""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    primary_path = os.path.join(script_dir, filename)
    
    # Save in script root, subfolder, and directly to Ubuntu Desktop
    targets = [primary_path, os.path.join(os.getcwd(), filename)]
    sub_folder = os.path.join(script_dir, "MIT_6.100L")
    if os.path.isdir(sub_folder):
        targets.append(os.path.join(sub_folder, filename))
    
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop", "MIT 6.100L Dashboard.html")
    targets.append(desktop_path)
        
    for path in set(targets):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(html_content)
        except Exception:
            pass
            
    logging.info(f"Generated visual HTML dashboard: {primary_path}")
    return primary_path


def send_ntfy_push(title: str, body: str, config: Dict) -> bool:
    """
    Sends instant mobile push notifications via ntfy.sh.
    100% free, open source, zero sign-up, no phone numbers, no passwords.
    """
    ntfy_cfg = config.get("ntfy", {})
    # If not explicitly disabled, default to enabled with topic dawood-mit-6100l
    if ntfy_cfg.get("enabled") is False:
        return False

    topic = ntfy_cfg.get("topic") or "dawood-mit-6100l"
    logging.info(f"Delivering notification to phone via https://ntfy.sh/{topic}...")

    # Use official ntfy JSON publishing API (preserves full multi-line text, urgent priority, icons)
    payload = {
        "topic": topic,
        "title": title,
        "message": body,
        "priority": 5,
        "tags": ["mortar_board", "books"]
    }
    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://ntfy.sh/",
        data=req_data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "MIT-OCW-Tracker/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if resp.status == 200:
                logging.info(f"SUCCESS: Notification delivered to your phone via ntfy (topic: {topic})")
                return True
    except Exception as e:
        logging.error(f"Failed to send ntfy push notification: {e}")
        return False
    return False


def send_telegram_message(body: str, config: Dict) -> bool:
    """
    Sends notification directly to your phone via Telegram Bot API.
    100% free, official, instant, and never throttled.
    """
    tg_cfg = config.get("telegram", {})
    if not tg_cfg.get("enabled", False):
        return False

    token = tg_cfg.get("bot_token")
    chat_id = tg_cfg.get("chat_id")

    if not token or not chat_id:
        logging.warning("Telegram notification skipped: missing bot_token or chat_id.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": body
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                logging.info(f"Telegram notification successfully sent to {chat_id}")
                return True
    except Exception as e:
        logging.error(f"Failed to send Telegram message: {e}")
        return False
    return False


def send_callmebot_whatsapp(body: str, config: Dict) -> bool:
    """
    Sends WhatsApp message directly to your phone via CallMeBot free API.
    Zero signup, free, personal gateway.
    """
    cmb_cfg = config.get("whatsapp", {})
    if not cmb_cfg.get("enabled", False):
        return False

    phone = cmb_cfg.get("phone")
    apikey = cmb_cfg.get("apikey")

    if not phone or not apikey:
        logging.warning("WhatsApp (CallMeBot) notification skipped: missing phone or apikey.")
        return False

    clean_phone = phone.strip().replace(" ", "").replace("-", "")
    encoded_body = urllib.parse.quote(body)
    url = f"https://api.callmebot.com/whatsapp.php?phone={clean_phone}&text={encoded_body}&apikey={apikey}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MIT-OCW-Tracker/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp_content = resp.read().decode("utf-8")
            if "Message queued" in resp_content or "OK" in resp_content or resp.status == 200:
                logging.info(f"WhatsApp notification successfully sent to {clean_phone}")
                return True
    except Exception as e:
        logging.error(f"Failed to send WhatsApp message via CallMeBot: {e}")
        return False
    return False


def send_twilio_message(body: str, config: Dict, channel: str = "whatsapp") -> bool:
    twilio_cfg = config.get("twilio", {})
    if not twilio_cfg.get(f"{channel}_enabled", False):
        return False

    account_sid = twilio_cfg.get("account_sid")
    auth_token = twilio_cfg.get("auth_token")
    from_number = twilio_cfg.get(f"from_{channel}")
    to_number = twilio_cfg.get(f"to_{channel}")

    if not account_sid or not auth_token or not from_number or not to_number:
        logging.warning(f"Twilio {channel} notification skipped: missing configuration.")
        return False

    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
    data = urllib.parse.urlencode({
        "From": from_number,
        "To": to_number,
        "Body": body,
    }).encode("utf-8")

    req = urllib.request.Request(url, data=data, method="POST")
    import base64
    auth_b64 = base64.b64encode(f"{account_sid}:{auth_token}".encode("utf-8")).decode("utf-8")
    req.add_header("Authorization", f"Basic {auth_b64}")

    try:
        with urllib.request.urlopen(req) as resp:
            if resp.status in (200, 201):
                logging.info(f"Twilio {channel} notification successfully sent.")
                return True
    except Exception as e:
        logging.error(f"Failed to send Twilio {channel} notification: {e}")
        return False
    return False


def format_short_message(report: Dict) -> str:
    lines = [
        f"MIT 6.100L Update ({datetime.now().strftime('%b %d')})",
        f"Highest Lecture: {report['highest_lecture']}/26",
    ]
    if report["newly_watched"]:
        lines.append(f"Watched: Lec {', '.join(map(str, report['newly_watched']))}")

    # Backlog of all missing work up until today
    if report.get("backlog"):
        b = report["backlog"]
        lines.append(f"\n[MISSING UNTIL LEC {report['highest_lecture']}]:")
        if b["missing_fe"]:
            lines.append(f"- Missing FE: {', '.join(b['missing_fe_labels'])} ({len(b['completed_fe_so_far'])}/{len(b['expected_fe'])} done)")
        else:
            lines.append(f"- All FE up to Lec {report['highest_lecture']-1} are complete!")
        if b["missing_ps"]:
            lines.append(f"- Missing Psets: {', '.join(b['missing_ps_labels'])}")
        elif b["expected_ps"]:
            lines.append("- All due Problem Sets are complete!")
    elif report.get("repo_audit"):
        ra = report["repo_audit"]
        lines.append(f"GitHub: FE {ra['fe_completed_count']}/{ra['fe_total_count']} done, PS {ra['ps_completed_count']}/{ra['ps_total_count']} done")

    lines.append("\n[DUE NOW]:")
    due_items = report["active_finger_ex_due"] + report["active_pset_due"]
    if due_items:
        lines.extend([f"- {item}" for item in due_items])
    else:
        lines.append("- None")

    if report.get("reconciliation_alerts"):
        lines.extend([f"* {a}" for a in report["reconciliation_alerts"]])

    if report["new_finger_ex_assigned"] or report["new_pset_assigned"]:
        lines.append("\n[ASSIGNED]:")
        lines.extend([f"+ {item}" for item in report["new_finger_ex_assigned"]])
        lines.extend([f"+ {item}" for item in report["new_pset_assigned"]])

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main Execution Cycle
# ---------------------------------------------------------------------------

def run_tracker(simulate_lectures: Optional[List[int]] = None, github_repo_override: Optional[str] = None):
    logging.info("Starting MIT 6.100L lecture & GitHub tracking check...")
    state = load_state()

    config = {}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                raw_text = f.read()
                # Automatically strip accidental trailing commas before closing braces/brackets
                cleaned_text = re.sub(r",\s*([\]}])", r"\g<1>", raw_text)
                config = json.loads(cleaned_text)
        except Exception as e:
            logging.error(f"Failed to read config file: {e}")

    # 1. Audit GitHub Repository
    github_cfg = config.get("github", {})
    repo_url = github_repo_override or github_cfg.get("repo_url")
    repo_audit = None

    if repo_url and (github_cfg.get("enabled", True) or github_repo_override):
        logging.info(f"Auditing GitHub repository: {repo_url}")
        files = fetch_github_repo_files(
            repo_url=repo_url,
            token=github_cfg.get("token"),
            branch=github_cfg.get("branch")
        )
        if files:
            repo_audit = audit_repository_progress(files)
            logging.info(f"GitHub Audit Result: {repo_audit['fe_completed_count']}/22 Finger Ex, {repo_audit['ps_completed_count']}/6 Psets")

    # 2. Extract Watched Lectures
    if simulate_lectures is not None:
        newly_watched = set(simulate_lectures)
        logging.info(f"Using simulated watched lectures: {sorted(list(newly_watched))}")
    else:
        newly_watched = query_browser_history_for_lectures(since_hours=24)

    # 3. Evaluate Progress & Reconcile
    report = evaluate_progress(newly_watched, state, repo_audit=repo_audit)

    short_msg = format_short_message(report)
    print("\n" + "=" * 50)
    print(short_msg)
    print("=" * 50 + "\n")

    # 4. Dispatch Notifications & Generate Visual UI Dashboard
    generate_html_dashboard(report)
    send_ubuntu_desktop_notification(report)
    send_discord_webhook(report, config)
    send_ntfy_push(f"MIT 6.100L: Lec {report['highest_lecture']}/26 Status", short_msg, config)
    send_email_notification(report, config)
    send_telegram_message(short_msg, config)
    send_callmebot_whatsapp(short_msg, config)
    send_twilio_message(short_msg, config, channel="whatsapp")
    send_twilio_message(short_msg, config, channel="sms")

    # 5. Persist State
    state["highest_lecture_watched"] = report["highest_lecture"]
    state["completed_lectures"] = report["all_completed"]
    state["last_run_timestamp"] = datetime.now(timezone.utc).isoformat()
    if repo_audit:
        state["last_repo_audit"] = {
            "fe_completed": repo_audit["fe_completed"],
            "ps_completed": repo_audit["ps_completed"],
        }
    save_state(state)
    logging.info("Tracking cycle complete. State updated.")


def run_daemon_loop(github_repo_override=None):
    """
    Runs continuously as a background service and executes automatically
    every midnight at 00:00:00 without needing any cron or manual commands.
    """
    import time
    logging.info("Starting background daemon. Tracker is armed and will run automatically every night at 00:00:00...")
    while True:
        now = datetime.now()
        tomorrow = now.date() + timedelta(days=1)
        next_run = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 0, 5)
        seconds_to_wait = (next_run - now).total_seconds()
        hrs = int(seconds_to_wait // 3600)
        mins = int((seconds_to_wait % 3600) // 60)
        logging.info(f"Next automated check scheduled for {next_run.strftime('%Y-%m-%d %H:%M:%S')} (in {hrs} hours, {mins} minutes). Sleeping...")
        time.sleep(seconds_to_wait)
        try:
            logging.info("Midnight reached! Executing automated MIT 6.100L tracking cycle...")
            run_tracker(github_repo_override=github_repo_override)
        except Exception as e:
            logging.error(f"Error in automated run: {e}")


def main():
    parser = argparse.ArgumentParser(description="MIT 6.100L Lecture, GitHub & Due Date Tracker for Ubuntu/Linux")
    parser.add_argument("--run-now", action="store_true", help="Run a history and GitHub scan immediately")
    parser.add_argument("--daemon", action="store_true", help="Run continuously in background and trigger automatically every midnight at 00:00:00")
    parser.add_argument("--test-lecture", type=int, nargs="+", help="Simulate watching specific lecture numbers (e.g. --test-lecture 2 3)")
    parser.add_argument("--github-repo", type=str, help="GitHub repository URL to audit (overrides config)")
    parser.add_argument("--init-config", action="store_true", help="Generate a template ocw_tracker_config.json")
    args = parser.parse_args()

    if args.init_config:
        template = {
            "github": {
                "enabled": True,
                "repo_url": "https://github.com/dawoodiqbal184/cs300s/tree/main/MIT_6.100L",
                "branch": "main",
                "token": ""
            },
            "discord": {
                "enabled": False,
                "webhook_url": "https://discord.com/api/webhooks/your_webhook_id/your_webhook_token"
            },
            "ntfy": {
                "enabled": True,
                "topic": "dawood-mit-6100l"
            },
            "whatsapp": {
                "enabled": True,
                "phone": "+923xxxxxxxxx",
                "apikey": "your_callmebot_api_key"
            },
            "email": {
                "enabled": True,
                "smtp_host": "smtp.gmail.com",
                "smtp_port": 465,
                "sender_email": "your_email@gmail.com",
                "sender_password": "your_16_char_app_password",
                "recipient_email": "your_destination_email@gmail.com"
            },
            "twilio": {
                "whatsapp_enabled": False,
                "sms_enabled": False,
                "account_sid": "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
                "auth_token": "your_twilio_auth_token",
                "from_whatsapp": "whatsapp:+14155238886",
                "to_whatsapp": "whatsapp:+1234567890",
                "from_sms": "+1415xxxxxxx",
                "to_sms": "+1234567890"
            }
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(template, f, indent=2)
        print(f"Generated sample configuration file at '{CONFIG_FILE}'. Fill in your details.")
        return

    if args.daemon:
        run_daemon_loop(github_repo_override=args.github_repo)
        return

    run_tracker(simulate_lectures=args.test_lecture, github_repo_override=args.github_repo)


if __name__ == "__main__":
    main()