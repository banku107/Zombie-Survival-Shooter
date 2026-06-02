# DEAD ZONE - Zombie Survival

A top-down zombie survival shooter built with Python and Pygame.  
*Grade 10 Summative — demonstrates arrays, for loops, and while loops.*

---

## Gameplay

Survive waves of zombies for as long as possible. Each wave spawns more zombies that move faster. Score points by killing zombies — higher waves mean more points per kill.

## Controls

| Action | Key / Input |
|--------|-------------|
| Move | WASD or Arrow Keys |
| Aim | Mouse |
| Shoot | Left Click or SPACE |
| Quit / Pause | ESC |

## Requirements

- Python 3.x
- Pygame

Install Pygame with:

```bash
pip install pygame
```

## Running the Game

```bash
python calc.py
```

## Features

- Wave-based zombie spawning (waves grow larger and faster)
- Obstacle map with 14 crates for cover
- Player slides along walls instead of stopping dead
- Shoot cooldown system (15-frame delay between shots)
- HUD showing HP, current wave, kills, and score
- Main menu and game-over screen with Play Again option

## Scoring

- Each zombie kill earns `10 × current wave` points
- Zombies deal 1 HP of damage per frame of contact
- Player starts with 100 HP

## Project Structure

All logic is contained in `calc.py`, organized into 27 named functions executed in a defined order (see the docstring at the top of the file for the full execution map).
