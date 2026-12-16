
# Astronaut
<img width="601" height="473" alt="Screenshot 2026-12-16 163102" src="https://github.com/user-attachments/assets/1cf0e9b0-f9e1-4c0d-b68f-ffe27fa8e026" />


Astronaut is a 2D action shooter built with Python and [pygame](https://www.pygame.org/). Fight off waves of alien enemies, take down the boss, and see how high you can get on the scoreboard.

## Gameplay

You play as an astronaut defending the ground. The game runs in repeating waves:

1. **Ground wave**: aliens walk in from the left and right edges. Defeat 10 to advance.
2. **Flying wave**: flying enemies spawn in and shoot at you. Defeat 10 to advance.
3. **Boss fight**: a boss moves across the top of the screen and fires at you. Shoot it 15 times to destroy it, then the waves start over.

You lose if you touch a ground enemy or get hit by an enemy bullet.

| Enemy | Points |
|-------|--------|
| Ground enemy | 1 |
| Flying enemy | 2 |

When the game ends, enter a name (up to 10 characters) to save your score. The scoreboard keeps the top 5.

## Controls

| Input | Action |
|-------|--------|
| `A` / `D` | Move left / right |
| `W` | Jump |
| Left mouse button | Shoot toward the cursor |
| `Enter` | Start game (menu) / save score (game over) |
| `Esc` | Skip saving your score (game over) |
| `Space` | Restart (after the scoreboard appears) |

## Getting Started

### Requirements

- Python 3.8 or newer
- pygame

### Install and run

```bash
git clone https://github.com/BEnriquez-code/Astronaut.git
cd Astronaut
pip install pygame
python Main.py
```

Run the game from the project folder, since the code loads assets and `scores.json` using relative paths.

## Project Structure

```
Astronaut/
├── Assets/          # Images, animations, and audio
├── Main.py          # Game loop, entities, and wave logic
├── scoreboard.py    # Loading and saving high scores
├── scores.json      # Saved high scores
└── README.md
```

## How It Works

- **Classes**: `GameObject` is an abstract base class. `Player`, `Enemy` (with `GroundEnemy`, `FlyingEnemy`, and `Boss`), and `Bullet` build on it.
- **Scoreboard**: `scoreboard.py` stores scores as JSON, keeps one entry per name, and sorts them highest first.

## Built With

- Python
- pygame
