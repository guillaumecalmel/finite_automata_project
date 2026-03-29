# Finite Automata Project — EFREI P2 INT 2025/2026

Operations on Finite Automata — Python implementation.

## Project structure

```
automata_project/
├── main.py                     ← entry point, interactive menu
├── automaton.py                ← Automaton class, file reading, display
├── analysis.py                 ← is_deterministic / is_complete / is_standard
├── operations.py               ← standardize / complete / determinize / minimize
├── recognition.py              ← word recognition / complementary automaton
├── generate_automata_files.py  ← generates all fa01.txt … fa44.txt
└── automata/                   ← folder containing all .txt automaton files
    ├── fa01.txt
    ├── fa02.txt
    └── ...
```

## How to run

### 1. First time only — generate the automata files
```bash
# Windows
py generate_automata_files.py

# Mac / Linux
python3 generate_automata_files.py
```
This creates the `automata/` folder with one `.txt` file per automaton (fa01.txt to fa44.txt).

### 2. Choose your interface

#### Option A: Web Interface (Recommended)
This provides a visual "Automata Studio" in your browser.
```bash
# Windows
py server.py

# Mac / Linux
python3 server.py
```
Then open [http://localhost:8000](http://localhost:8000) in your web browser.

#### Option B: Terminal (CLI)
This runs the interactive menu directly in your console.
```bash
# Windows
py main.py

# Mac / Linux
python3 main.py
```
Then enter the number of the automaton you want to study (e.g. `6` for FA #06).

### 3. Interactive menu (CLI mode)
Once an automaton is loaded in CLI mode, you get a menu:
```
1. Display the FA
2. Analyze (deterministic / complete / standard)
3. Standardize
4. Determinize and complete → CDFA
5. Minimize CDFA → MCDFA
6. Word recognition
7. [BONUS] Complementary automaton
0. Choose another automaton
```

## File format (.txt)

```
2          ← number of symbols in alphabet (2 → {a, b})
5          ← number of states (numbered 0 to 4)
1 0        ← number of initial states, then their numbers
1 4        ← number of final states, then their numbers
6          ← number of transitions
0a0        ← transition: state 0 --a--> state 0
0b0
0a1
1b2
2a3
3a4
```

For epsilon transitions, use `*` as the symbol: `0*1` means state 0 --ε--> state 1.

## Requirements

- Python 3.6 or later
- No external libraries needed (standard library only)

## Automata supported

| Type | Description |
|------|-------------|
| DFA | Deterministic Finite Automaton |
| NFA | Non-deterministic Finite Automaton |
| ε-NFA | NFA with epsilon transitions |
| Complete DFA | DFA with a transition for every (state, symbol) pair |

## Key algorithms

| Operation | Algorithm | Location |
|-----------|-----------|----------|
| Determinization | Subset construction | `operations.py → determinize()` |
| Minimization | Partition refinement (Moore) | `operations.py → minimize()` |
| Completion | Add sink/trap state | `operations.py → complete()` |
| Standardization | New initial state | `operations.py → standardize()` |
| Epsilon-closure | DFS traversal | `operations.py → epsilon_closure()` |
| Complementary | Swap final states | `recognition.py → complementary()` |
