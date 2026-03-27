#!/usr/bin/env python3
"""
Create 7 Linear tickets for Safeguard AI Deepdive Retreat 2026.
Team: EVE | Project: Safeguard AI Deepdive Retreat

Usage:
    LINEAR_API_KEY=<your_key> python3 create_safeguard_tickets.py

Get your API key at: https://linear.app/settings/api
"""

import os
import json
import urllib.request
import urllib.error
from datetime import date

LINEAR_API_URL = "https://api.linear.app/graphql"
API_KEY = os.environ.get("LINEAR_API_KEY", "")

# Linear priority values
PRIORITY = {"urgent": 1, "high": 2, "medium": 3, "low": 4}

TICKETS = [
    {
        "title": "[Safeguard] Confirm Glide attendees + submit names to Mitul",
        "priority": PRIORITY["urgent"],
        "dueDate": "2026-03-28",
        "description": (
            "Finalize attendee list (Eran, Fanni + remaining from 11 passes). "
            "Reply to Mitul's thread with names + emails. "
            "T-Mobile has 4 confirmed (Mike Grant, Eric Rector, Camille Pappas, Reid Erickson). "
            "Verizon TBD — awaiting Matt Windt. "
            "Must submit before Breakthru profiles open Mar 30.\n\n"
            "**Contact:** Mitul Parmar — mitul@safeguardevent.com"
        ),
    },
    {
        "title": "[Safeguard] Designate Breakthru Meeting Representatives (5+ reps)",
        "priority": PRIORITY["high"],
        "dueDate": "2026-03-30",
        "description": (
            "5+ Meeting Reps required across 3 orgs (1 rep per 10 meetings / 60 total). "
            "Org Admin assigns via MyExperience Page. "
            "Coordinate with Aya Yamaguchi (T-Mobile) and Matt Windt (Verizon).\n\n"
            "**Platform:** Breakthru (MyExperience Page)\n"
            "**T-Mobile contact:** Aya Yamaguchi — Ayako.Yamaguchi1@t-mobile.com\n"
            "**Verizon contact:** Matt Windt — matthew.windt@verizon.com"
        ),
    },
    {
        "title": "[Safeguard] Book hotel accommodations at The Broadmoor",
        "priority": PRIORITY["high"],
        "dueDate": "2026-04-04",
        "description": (
            "Book rooms for all Glide attendees using the Safeguard housing link. "
            "Rooms are running low per Kat Townsend. Review cancellation policy before booking.\n\n"
            "**Venue:** The Broadmoor, Colorado Springs, CO\n"
            "**Event dates:** May 3–6, 2026\n"
            "**Contact:** Kat Townsend (VP Logistics) — katherine@safeguardevent.com"
        ),
    },
    {
        "title": "[Safeguard] Coordinate carrier drink selections (TMo + VZ)",
        "priority": PRIORITY["medium"],
        "dueDate": "2026-04-04",
        "description": (
            "Each sponsor picks 1 cocktail or mocktail + a branded name for the Closing Reception. "
            "Mitul looped in Aya (T-Mobile) and Matt/Priyanka (Verizon) — no responses yet. "
            "Nudge for selections. Recommend one brand picks a mocktail.\n\n"
            "Kat's drink menu was shared Mar 23. Glide's pick is still TBD — Val to decide and create branded name.\n\n"
            "**Deadline:** April 6 — reply to Kat with Glide's drink + branded name\n"
            "**Contact:** Mitul Parmar — mitul@safeguardevent.com"
        ),
    },
    {
        "title": "[Safeguard] Jeep tour attendee priority ranking",
        "priority": PRIORITY["medium"],
        "dueDate": "2026-04-11",
        "description": (
            "Rank attendees High / Medium / Deny for Jeep tours. "
            "Tours run Mon & Tue (May 4–5), 3–6pm — 22 total tours, 10–15 prospects per tour. "
            "Coordinate with demand team on target accounts.\n\n"
            "**Owner:** Rebeka\n"
            "**Note:** Sponsors can participate in other activities when not hosting tours."
        ),
    },
    {
        "title": "[Safeguard] Review & approve design proofs (photo wall, bars, napkins, menus)",
        "priority": PRIORITY["medium"],
        "dueDate": "2026-04-18",
        "description": (
            "Safeguard team will share digital design proofs for review:\n"
            "- Custom photo wall (co-branded Glide / T-Mobile / Verizon)\n"
            "- Bar branding (4–5 bars, co-branded)\n"
            "- Branded drink menus (1 per bar)\n"
            "- Branded napkins (equal Glide / TMo / VZ logos)\n\n"
            "Review for correct logos and brand usage. "
            "**Depends on:** brand approvals from T-Mobile (OPEM-217) and Verizon (EVE-7).\n\n"
            "**Contact:** Safeguard design team via Mitul or Kat"
        ),
    },
    {
        "title": "[Safeguard] Follow up with Mitul on music/DJ options",
        "priority": PRIORITY["low"],
        "dueDate": "2026-04-11",
        "description": (
            "Mitul was to provide music/DJ options after Mar 15 (ops team return) — no update received yet. "
            "Follow up and confirm options.\n\n"
            "**Audience:** ~40–50 year old fraud and compliance professionals\n"
            "**Vibe:** Colorado mountain atmosphere\n\n"
            "**Contact:** Mitul Parmar — mitul@safeguardevent.com"
        ),
    },
]


def graphql(query: str, variables: dict) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        LINEAR_API_URL,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": API_KEY},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def get_team_id(key: str = "EVE") -> str:
    data = graphql("{ teams { nodes { id key name } } }", {})
    for team in data["data"]["teams"]["nodes"]:
        if team["key"].upper() == key.upper():
            return team["id"]
    teams = [t["key"] for t in data["data"]["teams"]["nodes"]]
    raise ValueError(f"Team '{key}' not found. Available teams: {teams}")


def get_project_id(team_id: str, name_fragment: str = "Safeguard") -> str | None:
    query = """
    query($teamId: String!) {
        team(id: $teamId) {
            projects { nodes { id name } }
        }
    }
    """
    data = graphql(query, {"teamId": team_id})
    for project in data["data"]["team"]["projects"]["nodes"]:
        if name_fragment.lower() in project["name"].lower():
            return project["id"]
    print(f"  [warn] No project matching '{name_fragment}' found — tickets will be created without a project.")
    return None


def get_member_id(team_id: str, display_name: str) -> str | None:
    query = """
    query($teamId: String!) {
        team(id: $teamId) {
            members { nodes { id name displayName } }
        }
    }
    """
    data = graphql(query, {"teamId": team_id})
    name_lower = display_name.lower()
    for m in data["data"]["team"]["members"]["nodes"]:
        if name_lower in m.get("displayName", "").lower() or name_lower in m.get("name", "").lower():
            return m["id"]
    return None


def create_issue(team_id: str, project_id: str | None, assignee_id: str | None, ticket: dict) -> str:
    mutation = """
    mutation($input: IssueCreateInput!) {
        issueCreate(input: $input) {
            success
            issue { id identifier title url }
        }
    }
    """
    inp = {
        "teamId": team_id,
        "title": ticket["title"],
        "description": ticket["description"],
        "priority": ticket["priority"],
        "dueDate": ticket["dueDate"],
    }
    if project_id:
        inp["projectId"] = project_id
    if assignee_id:
        inp["assigneeId"] = assignee_id

    data = graphql(mutation, {"input": inp})
    result = data["data"]["issueCreate"]
    if not result["success"]:
        raise RuntimeError(f"Failed to create issue: {ticket['title']}")
    issue = result["issue"]
    return issue["identifier"], issue["url"]


def main():
    if not API_KEY:
        print("Error: LINEAR_API_KEY environment variable is not set.")
        print("Get your key at https://linear.app/settings/api")
        return

    print("Fetching EVE team...")
    team_id = get_team_id("EVE")
    print(f"  Team ID: {team_id}")

    print("Fetching Safeguard project...")
    project_id = get_project_id(team_id, "Safeguard")
    print(f"  Project ID: {project_id or '(none — will skip project)'}")

    print("Fetching assignee IDs...")
    val_id = get_member_id(team_id, "val")
    rebeka_id = get_member_id(team_id, "rebeka")
    print(f"  Val: {val_id or '(not found)'}")
    print(f"  Rebeka: {rebeka_id or '(not found)'}")

    # Map assignee name → member ID
    assignees = {"val": val_id, "rebeka": rebeka_id}
    ticket_assignees = ["val", "val", "val", "val", "rebeka", "val", "val"]

    print(f"\nCreating {len(TICKETS)} tickets...\n")
    for i, (ticket, assignee_name) in enumerate(zip(TICKETS, ticket_assignees), 1):
        assignee_id = assignees.get(assignee_name)
        identifier, url = create_issue(team_id, project_id, assignee_id, ticket)
        print(f"  [{i}/7] {identifier} — {ticket['title']}")
        print(f"         {url}")

    print("\nDone.")


if __name__ == "__main__":
    main()
