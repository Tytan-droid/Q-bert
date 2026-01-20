# Q*bert — Trio Project

A Q*bert remake in Python/Pygame featuring an interactive menu, multiple enemies, platforms, scoring, and two playable AIs.

## Installation

Prerequisites:
- Python 3.10+ (Windows recommended)
- pip

Steps (Windows PowerShell):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

Ensure the `images/`, `sounds/`, `fonts/`, and `models/` folders are present (game assets).

## Launching the Game

- Launch the Pygame version (with graphics and sound):

```powershell
python jeu_pygame.py
```

- Alternatives (optional):
	- Terminal version: `python jeu_terminal.py`

## Main Menu

- Menu navigation: arrow keys (Q*bert moves on the mini-board in the menu).
- Validate/Choose: Space or Enter.
- Quit: Esc.

Displayed Options:
- "Lancer une partie" (Start Game): starts a manual game.
- "IA : Algo Simpliste / Astar" (AI: Simple Algo / Astar): toggles the AI type (validate with Space/Enter).
- "Tester une IA" (Test AI): starts a game with the active AI.

## In-Game Controls

- Up Arrow: jump top-left.
- Right Arrow: jump top-right.
- Down Arrow: jump bottom-right.
- Left Arrow: jump bottom-left.
- Esc: return to menu.

## Available AIs

The game offers two selectable AIs from the menu:

- Simple Algo: targets the nearest unexplored tile in "Q*bert" distance, avoiding dangerous tiles if possible (basic enemy awareness). Implements a greedy strategy by searching for the closest tile and choosing a safe direction.
- Astar: Pathfinding based on A* (function provided by the astar module), chooses an optimal direction towards a target while considering safety and board structure.

Activation:
- Choose the AI type via the "IA : …" option in the menu.
- Select "Tester une IA" to start a game controlled by the AI.

## Project Structure

- Main Pygame entry point: `jeu_pygame.py`
- AI and utilities: `astar.py`
- Other modes: `jeu_terminal.py`
- Assets: `images/`, `sounds/`, `fonts/`, `models/`


