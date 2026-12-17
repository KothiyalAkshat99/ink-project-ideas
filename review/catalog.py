"""Read, validate, and move the shared project cards."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

CATALOG = Path(__file__).resolve().parents[1] / "catalog"
STATUSES = ("pending", "accept", "reject")
COLLECTIONS = ("short", "long-horizon", "greenfield", "shortlist", "new50", "next50", "more50")
KINDS = ("add", "support", "optimise", "remove", "refactor", "reliability")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require_text(record, *keys):
    for key in keys:
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty text")


def validate_card(card, slug):
    if not isinstance(card, dict) or card.get("id") != slug or card.get("version") != 1:
        raise ValueError("card must use version 1 and its id must match its filename")
    if card.get("collection") not in COLLECTIONS:
        raise ValueError("unknown collection")
    require_text(card, "title", "source", "about", "persona")
    source = urlsplit(card["source"])
    allowed_sources = {"github.com", "product-idea-shortlist.parichaymago.chatgpt.site"}
    in_repo = (card["collection"] == "new50" and re.fullmatch(r"new-ideas-50/README\.md#\d+", card["source"])) or (
        card["collection"] == "next50" and re.fullmatch(r"next-ideas-50/README\.md#\d+", card["source"])) or (
        card["collection"] == "more50" and re.fullmatch(r"more-ideas-50/README\.md#\d+", card["source"]))
    if not in_repo and (source.scheme != "https" or source.hostname not in allowed_sources):
        raise ValueError("source must point to GitHub, the published shortlist, or <new|next|more>-ideas-50/README.md#<n>")
    stack = card.get("stack")
    if not isinstance(stack, dict):
        raise ValueError("stack must be an object")
    require_text(stack, "language", "marker", "build", "test", "starter")
    milestones = card.get("milestones")
    if not isinstance(milestones, list) or len(milestones) != 10:
        raise ValueError("expected ten milestones")
    themes = set()
    for number, milestone in enumerate(milestones, 1):
        try:
            require_text(milestone, "theme", "intent", "fixtures", "check")
            if milestone["theme"] in themes:
                raise ValueError("repeated theme")
            themes.add(milestone["theme"])
            if milestone.get("kind") not in KINDS:
                raise ValueError("unknown milestone kind")
            followups = milestone.get("followups", [])
            if not isinstance(followups, list):
                raise ValueError("followups must be a list")
            for turn in followups:
                require_text(turn, "when", "intent", "check")
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError(f"milestone {number}: {exc}") from exc


def card_paths(root):
    found = {}
    for status in STATUSES:
        folder = root / status
        if not folder.is_dir() or folder.is_symlink():
            raise ValueError(f"missing catalog folder: {folder}")
        for path in sorted(folder.glob("*.json")):
            if not SLUG.fullmatch(path.stem) or path.is_symlink():
                raise ValueError(f"invalid card filename: {path}")
            if path.stem in found:
                raise ValueError(f"duplicate project id: {path.stem}")
            found[path.stem] = (status, path)
    return found


def read_card(path):
    try:
        card = read_json(path)
        validate_card(card, path.stem)
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc
    return card


def list_cards(root):
    cards = []
    for status, path in card_paths(root).values():
        card = read_card(path)
        summary = {key: card[key] for key in ("id", "title", "collection", "about")}
        cards.append(dict(summary, status=status))
    return sorted(cards, key=lambda card: card["title"].casefold())


def locate_card(root, slug):
    if not SLUG.fullmatch(slug):
        raise ValueError("invalid project id")
    result = card_paths(root).get(slug)
    if result is None:
        raise FileNotFoundError(slug)
    return result


def decide(root, slug, destination):
    if destination not in ("accept", "reject"):
        raise ValueError("choose accept or reject")
    current, path = locate_card(root, slug)
    if current != destination:
        target = root / destination / path.name
        if target.exists() or target.is_symlink():
            raise ValueError("a card with this id already exists in the destination")
        path.rename(target)
    return destination
