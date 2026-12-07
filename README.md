# The Beautiful Game

The runnable match simulator is the Pygame watch-mode app. It generates two AI
teams from the existing player and skill model and simulates movement, passing,
dribbling, tackles, shots, saves, goals, fouls, penalties, and corners.

## Run

Requires Python 3.9 or newer.

```powershell
python -m pip install -r requirements.txt
python TBG.py
```

By default, the app runs a short 10-minute match for quick testing. Choose team
names, a simulation seed, and a different duration from the command line:

```powershell
python TBG.py --minutes 90 --home "Mandalore" --away "Yavin 4" --seed 42
```

Match durations from 2 to 120 simulated minutes are supported. The first and
second halves are split evenly.

## Controls

- **Space** or **Pause/Resume**: pause or resume
- **[ / ]**: decrease/increase simulation speed
- **1–4** or **Speed**: select/cycle simulation speed
- **R** or **Restart**: restart with the same teams
- **Esc** or **Exit**: close the game

The match screen shows the pitch, player positions, score and clock, team
statistics, and recent commentary. Close the window to exit as well.

## Tests

Run the simulator tests with:

```powershell
python -m unittest test_simulator -v
```

The older `TBG_Old.py`, Matplotlib plotter, and UAT scripts are exploratory
legacy code; `TBG.py` is the supported application entry point.
