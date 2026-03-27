#!/usr/bin/env python3
"""
Create 7 Safeguard Linear tickets.
Usage: LINEAR_API_KEY=lin_api_xxx python3 create_safeguard_tickets.py
"""

import os
import sys
import json
import urllib.request
import urllib.error

API_KEY = os.environ.get("LINEAR_API_KEY")
if not API_KEY:
    print("Error: LINEAR_API_KEY environment variable not set")
    sys.exit(1)

API_URL = "https://api.linear.app/graphql"

TICKETS = [
    {
        "title": "[Safeguard] Confirm Glide attendees + submit names to Mitul",
        "priority": 1,  # Urgent
        "dueDate": "2026-03-28",
        "assignee_name": "val",
        "description": (
            "Finalize attendee list (Eran, Fanni + remaining from 11 sponsor passes). "
            "Reply to Mitul's thread with names + emails.\n\n"
            "- T-Mobile: 4 confirmed (Mike Grant, Eric Rector, Camille Pappas, Reid Erickson)\n"
            "- Verizon: TBD — awaiting Matt Windt\n"
            "- Glide: Eran, Fanni + ?\n\n"
            "Must submit before Breakthru profiles open Mar 30. "
            "All 11 passes must use the same company name spelling."
        ),
    },
    {
        "title": "[Safeguard] Designate Breakthru Meeting Representatives (5+ reps)",
        "priority": 2,  # High
        "dueDate": "2026-03-30",
        "assignee_name": "val",
        "description": (
            "5+ Meeting Representatives required across 3 orgs (1 rep per 10 meetings / 60 total). "
            "Org Admin assigns via MyExperience Page.\n\n"
            "- Coordinate with Aya Yamaguchi (T-Mobile) and Matt Windt (Verizon)\n"
            "- Deadline: March 30 before meeting request window opens Apr 17"
        ),
    },
    {
        "title": "[Safeguard] Book hotel accommodations at The Broadmoor",
        "priority": 2,  # High
        "dueDate": "2026-04-04",
        "assignee_name": "val",
        "description": (
            "Book rooms for all Glide attendees using the Safeguard housing link. "
            "Rooms running low per Kat Townsend — book ASAP.\n\n"
            "- Review cancellation policy before booking\n"
            "- Event dates: May 3–6, 2026 · The Broadmoor, Colorado Springs, CO\n"
            "- Contact: Kat Townsend (katherine@safeguardevent.com)"
        ),
    },
    {
        "title": "[Safeguard] Coordinate carrier drink selections (TMo + VZ)",
        "priority": 3,  # Medium
        "dueDate": "2026-04-04",
        "assignee_name": "val",
        "description": (
            "Each of the 3 sponsors picks 1 specialty cocktail or mocktail + branded name "
            "for the Closing Reception.\n\n"
            "- Mitul looped in Aya (T-Mobile) + Matt/Priyanka (Verizon) — no response yet\n"
            "- Nudge carriers for their selections\n"
            "- Recommend one brand picks mocktail\n"
            "- Kat's drink menu shared Mar 23\n"
            "- Glide's pick: TBD — Val to decide and create branded name\n"
            "- Deadline to reply to Kat: April 6"
        ),
    },
    {
        "title": "[Safeguard] Jeep tour attendee priority ranking",
        "priority": 3,  # Medium
        "dueDate": "2026-04-11",
        "assignee_name": "rebeka",
        "description": (
            "Rank attendees High / Medium / Deny for Jeep tours.\n\n"
            "- Monday & Tuesday, 3–6pm (22 total tours)\n"
            "- 10–15 prospects per tour based on priority ranking\n"
            "- Coordinate with demand team on target accounts\n"
            "- Sponsors can participate in other activities when not hosting"
        ),
    },
    {
        "title": "[Safeguard] Review & approve design proofs (photo wall, bars, napkins, menus)",
        "priority": 3,  # Medium
        "dueDate": "2026-04-18",
        "assignee_name": "val",
        "description": (
            "Safeguard team will share digital design proofs for review:\n\n"
            "- Custom Photo Wall (co-branded Glide / T-Mobile / Verizon)\n"
            "- Bar branding (4–5 bars, co-branded)\n"
            "- Branded drink menus (1 per bar)\n"
            "- Branded napkins (equal parts Glide/TMo/VZ logos)\n\n"
            "Review for correct logos and brand compliance. "
            "Depends on brand approvals (OPEM-217, EVE-7) being finalized first."
        ),
    },
    {
        "title": "[Safeguard] Follow up with Mitul on music/DJ options",
        "priority": 4,  # Low
        "dueDate": "2026-04-11",
        "assignee_name": "val",
        "description": (
            "Mitul was to provide music/DJ options after Mar 15 (ops team return) — no update yet.\n\n"
            "- Vibe: Colorado mountain feel for 40–50 yr old fraud/compliance audience\n"
            "- Contact: Mitul Parmar (mitul@safeguardevent.com)"
        ),
    },
]

PRIORITY_LABELS = {1: "Urgent", 2: "High", 3: "Medium", 4: "Low"}


def gql(query, variables=None):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Authorization": API_KEY, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
        if "errors" in data:
            raise RuntimeError(data["errors"])
        return data["data"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode()}")


def get_teams():
    data = gql("{ teams { nodes { id name key } } }")
    return data["teams"]["nodes"]


def get_team_members(team_id):
    data = gql(
        "query($id: String!) { team(id: $id) { members { nodes { id name email } } } }",
        {"id": team_id},
    )
    return data["team"]["members"]["nodes"]


def get_projects(team_id):
    data = gql(
        "query($id: String!) { team(id: $id) { projects { nodes { id name } } } }",
        {"id": team_id},
    )
    return data["team"]["projects"]["nodes"]


def create_issue(team_id, project_id, title, description, priority, due_date, assignee_id):
    mutation = """
    mutation CreateIssue($input: IssueCreateInput!) {
      issueCreate(input: $input) {
        success
        issue { id identifier title url }
      }
    }
    """
    inp = {
        "teamId": team_id,
        "title": title,
        "description": description,
        "priority": priority,
        "dueDate": due_date,
    }
    if project_id:
        inp["projectId"] = project_id
    if assignee_id:
        inp["assigneeId"] = assignee_id

    data = gql(mutation, {"input": inp})
    return data["issueCreate"]["issue"]


def find_member(members, name_fragment):
    name_fragment = name_fragment.lower()
    for m in members:
        if name_fragment in m["name"].lower() or name_fragment in m.get("email", "").lower():
            return m
    return None


def main():
    print("Connecting to Linear...")

    teams = get_teams()
    print(f"Found {len(teams)} teams: {[t['key'] for t in teams]}")

    # Find EVE team
    eve_team = next((t for t in teams if t["key"].upper() == "EVE"), None)
    if not eve_team:
        print("Available teams:", [(t["key"], t["name"]) for t in teams])
        team_key = input("EVE team not found. Enter team key to use: ").strip()
        eve_team = next((t for t in teams if t["key"].upper() == team_key.upper()), None)
        if not eve_team:
            print("Team not found, exiting.")
            sys.exit(1)

    print(f"Using team: {eve_team['name']} ({eve_team['key']})")

    members = get_team_members(eve_team["id"])
    print(f"Team members: {[m['name'] for m in members]}")

    projects = get_projects(eve_team["id"])
    safeguard_project = next(
        (p for p in projects if "safeguard" in p["name"].lower()), None
    )
    if safeguard_project:
        print(f"Project: {safeguard_project['name']}")
    else:
        print(f"No Safeguard project found. Available: {[p['name'] for p in projects]}")
        safeguard_project = None

    project_id = safeguard_project["id"] if safeguard_project else None

    print("\nCreating tickets...\n")
    created = []
    for i, t in enumerate(TICKETS, 1):
        member = find_member(members, t["assignee_name"])
        assignee_id = member["id"] if member else None
        assignee_name = member["name"] if member else f"(not found: {t['assignee_name']})"

        issue = create_issue(
            team_id=eve_team["id"],
            project_id=project_id,
            title=t["title"],
            description=t["description"],
            priority=t["priority"],
            due_date=t["dueDate"],
            assignee_id=assignee_id,
        )
        created.append(issue)
        print(
            f"  [{i}/7] {issue['identifier']} — {issue['title']}\n"
            f"         Priority: {PRIORITY_LABELS[t['priority']]} | Due: {t['dueDate']} | Assignee: {assignee_name}\n"
            f"         {issue['url']}\n"
        )

    print(f"Done — {len(created)} tickets created.")


if __name__ == "__main__":
    main()
