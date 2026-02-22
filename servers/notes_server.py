"""
MCP Notes Server — a simple CRUD notes server.

Tools: create_note, list_notes, get_note, delete_note
Resources: notes://all, notes://{note_id}

Stores notes as JSON files in a notes_data/ directory.

Run standalone:  uv run python servers/notes_server.py
"""

import json
import uuid
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Notes Server")

NOTES_DIR = Path(__file__).parent.parent / "notes_data"
NOTES_DIR.mkdir(exist_ok=True)


def _load_notes() -> dict:
    """Load all notes from disk."""
    notes = {}
    for f in NOTES_DIR.glob("*.json"):
        data = json.loads(f.read_text())
        notes[data["id"]] = data
    return notes


def _save_note(note: dict):
    """Save a note to disk."""
    path = NOTES_DIR / f"{note['id']}.json"
    path.write_text(json.dumps(note, indent=2))


# ── Tools ─────────────────────────────────────────────────────────────────

@mcp.tool()
def create_note(title: str, content: str) -> str:
    """Create a new note.

    Args:
        title: Note title.
        content: Note body text.
    """
    note_id = str(uuid.uuid4())[:8]
    note = {"id": note_id, "title": title, "content": content}
    _save_note(note)
    return f"Created note '{title}' with id: {note_id}"


@mcp.tool()
def list_notes() -> str:
    """List all notes (id and title only)."""
    notes = _load_notes()
    if not notes:
        return "No notes found."
    lines = [f"  {n['id']}: {n['title']}" for n in notes.values()]
    return f"Notes ({len(notes)}):\n" + "\n".join(lines)


@mcp.tool()
def get_note(note_id: str) -> str:
    """Get a note by its ID.

    Args:
        note_id: The note identifier.
    """
    notes = _load_notes()
    note = notes.get(note_id)
    if not note:
        return f"Note '{note_id}' not found."
    return f"Title: {note['title']}\nContent: {note['content']}"


@mcp.tool()
def delete_note(note_id: str) -> str:
    """Delete a note by its ID.

    Args:
        note_id: The note identifier.
    """
    path = NOTES_DIR / f"{note_id}.json"
    if not path.exists():
        return f"Note '{note_id}' not found."
    path.unlink()
    return f"Deleted note '{note_id}'."


# ── Resources ─────────────────────────────────────────────────────────────

@mcp.resource("notes://all")
def all_notes() -> str:
    """Get all notes."""
    notes = _load_notes()
    if not notes:
        return "No notes."
    parts = []
    for n in notes.values():
        parts.append(f"[{n['id']}] {n['title']}\n{n['content']}")
    return "\n\n".join(parts)


@mcp.resource("notes://{note_id}")
def note_by_id(note_id: str) -> str:
    """Get a specific note by ID."""
    notes = _load_notes()
    note = notes.get(note_id)
    if not note:
        return f"Note '{note_id}' not found."
    return f"Title: {note['title']}\nContent: {note['content']}"


if __name__ == "__main__":
    mcp.run()
