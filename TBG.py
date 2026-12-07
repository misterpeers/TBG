"""Application entry point for The Beautiful Game football simulator."""

from __future__ import annotations

from typing import Optional

from TBG_Pygame import PygameMatch, main


def the_beautiful_game(
    competition: str = "Friendly",
    match_id: int = 1,
    minutes: int = 10,
    home_name: Optional[str] = None,
    away_name: Optional[str] = None,
    seed: Optional[int] = None,
) -> tuple[int, int]:
    """Launch a match and return the final home/away score."""
    app = PygameMatch(
        minutes=minutes,
        home_name=home_name,
        away_name=away_name,
        seed=seed,
        competition=competition,
        match_id=match_id,
    )
    app.run()
    return app.simulator.result


if __name__ == "__main__":
    raise SystemExit(main())
