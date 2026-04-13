#!/usr/bin/env python3
"""Fetch and display jokes from the internet."""

import argparse
import json
import sys
import urllib.request
import urllib.error
from pathlib import Path


JOKES_API = "https://v2.jokeapi.dev/joke/{category}?blacklistFlags=nsfw,racist,sexist&amount={count}"
CATEGORIES = ["Any", "Programming", "Misc", "Dark", "Pun", "Spooky", "Christmas"]
FAVORITES_FILE = Path("favorites.json")

# ANSI color codes
CYAN_BOLD = "\033[1;36m"
YELLOW_BOLD = "\033[1;33m"
DIM = "\033[2m"
RESET = "\033[0m"
RED = "\033[31m"


def c(text: str, code: str) -> str:
    """Wrap text in an ANSI color code."""
    return f"{code}{text}{RESET}"


def fetch_jokes(count: int, category: str) -> list[dict]:
    url = JOKES_API.format(count=count, category=category)
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
    except urllib.error.URLError as e:
        print(c(f"Error fetching jokes: {e}", RED))
        sys.exit(1)

    jokes = data.get("jokes", [])
    # API returns a single joke dict (not wrapped in a list) when count=1
    if not jokes and "type" in data:
        jokes = [data]
    return jokes


def display_joke(joke: dict) -> None:
    """Print a joke, revealing the punchline on keypress for two-part jokes."""
    if joke["type"] == "twopart":
        print(c(f"Q: {joke['setup']}", RESET))
        input(c("  [Press Enter for punchline...]", DIM))
        print(c(f"A: {joke['delivery']}", YELLOW_BOLD))
    else:
        print(c(joke["joke"], YELLOW_BOLD))


def save_joke(joke: dict) -> None:
    favorites = []
    if FAVORITES_FILE.exists():
        try:
            favorites = json.loads(FAVORITES_FILE.read_text())
        except json.JSONDecodeError:
            pass
    favorites.append(joke)
    FAVORITES_FILE.write_text(json.dumps(favorites, indent=2))


def pick_category_interactive() -> str:
    print("Pick a category:")
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"  [{i}] {cat}")
    choice = input("Choice (default: Any): ").strip()
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(CATEGORIES):
            return CATEGORIES[idx]
    return "Any"


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and display jokes.")
    parser.add_argument("count", nargs="?", type=int, default=5,
                        help="Number of jokes to fetch (1-10, default: 5)")
    parser.add_argument("--category", "-c", choices=CATEGORIES,
                        help="Joke category (default: Any)")
    args = parser.parse_args()

    count = max(1, min(args.count, 10))
    category = args.category or pick_category_interactive()

    print(f"\nFetching {count} {category} joke(s)...\n")
    jokes = fetch_jokes(count, category)

    saved = 0
    for i, joke in enumerate(jokes, 1):
        print(c(f"--- Joke {i}/{len(jokes)} ---", CYAN_BOLD))
        display_joke(joke)
        print()

        action = input(c("[Enter] Next  [s] Save  [q] Quit  > ", DIM)).strip().lower()
        print()
        if action == "q":
            break
        if action == "s":
            save_joke(joke)
            saved += 1
            print(c(f"  Saved! ({saved} saved so far)", CYAN_BOLD))
            print()

    if saved:
        print(c(f"Done! {saved} joke(s) saved to {FAVORITES_FILE}.", CYAN_BOLD))


if __name__ == "__main__":
    main()
