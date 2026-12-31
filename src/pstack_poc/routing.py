"""Deterministic playbook routing over cataloged trigger phrases."""

from __future__ import annotations

from dataclasses import dataclass

from .domain import Catalog, Playbook, RequestError, normalize_text


@dataclass(frozen=True)
class RouteResult:
    playbook: Playbook
    matched_triggers: tuple[str, ...]
    selection: str

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.playbook.id,
            "title": self.playbook.title,
            "purpose": self.playbook.purpose,
            "checkpoints": list(self.playbook.checkpoints),
            "matched_triggers": list(self.matched_triggers),
            "selection": self.selection,
        }


def route_playbook(
    catalog: Catalog,
    goal: str,
    *,
    override: str | None = None,
) -> RouteResult:
    """Select one playbook by explicit override or highest phrase score.

    A tie at the top score is clarified rather than guessed. Trigger matching is
    a case-insensitive phrase containment check; phrases score by squared word
    count so a specific multi-word phrase outranks an incidental short one.
    """
    if override is not None:
        playbook = catalog.playbook(override)
        if playbook is None:
            available = ", ".join(p.id for p in catalog.playbooks)
            raise RequestError(
                [f"unknown playbook {override!r}; choose one of: {available}"]
            )
        return RouteResult(playbook=playbook, matched_triggers=(), selection="manual_override")

    normalized_goal = normalize_text(goal).casefold()
    scored: list[tuple[int, Playbook, tuple[str, ...]]] = []
    for playbook in catalog.playbooks:
        matches = tuple(
            trigger
            for trigger in playbook.triggers
            if trigger.casefold() in normalized_goal
        )
        score = sum(len(trigger.split()) ** 2 for trigger in matches)
        if score > 0:
            scored.append((score, playbook, matches))

    if not scored:
        raise RequestError(
            [
                "no playbook matched the goal; name a workflow such as feature, bug fix, "
                "investigation, or refactoring, or set the playbook override"
            ]
        )

    scored.sort(key=lambda item: (-item[0], item[1].id))
    top_score = scored[0][0]
    winners = [item for item in scored if item[0] == top_score]
    if len(winners) > 1:
        ids = ", ".join(item[1].id for item in winners)
        raise RequestError(
            [f"ambiguous playbook match ({ids}); set the playbook override to choose one"]
        )

    _, playbook, matches = winners[0]
    ordered_matches = tuple(
        sorted(matches, key=lambda phrase: (-len(phrase.split()), -len(phrase), phrase))
    )
    return RouteResult(
        playbook=playbook,
        matched_triggers=ordered_matches,
        selection="trigger_match",
    )
