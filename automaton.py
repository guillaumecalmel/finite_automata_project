# =============================================================================
# automaton.py
# Core file: defines the Automaton class, file reading, and display.
# =============================================================================
#
# KEY CONCEPTS:
#   - An automaton is defined by: alphabet, states, initial states,
#     final states, and transitions.
#   - Transitions are stored as a dictionary:
#       key   = (source_state, symbol)
#       value = list of target states
#     This naturally handles both DFA (1 target) and NFA (multiple targets).
#   - Epsilon transitions use the symbol '*'.
#
# FILE FORMAT (.txt):
#   Line 1 : number of symbols in alphabet
#   Line 2 : number of states
#   Line 3 : number of initial states, then their numbers
#   Line 4 : number of final states,   then their numbers
#   Line 5 : number of transitions
#   Next lines: one transition per line, e.g. "0a1" or "2*3" (epsilon)
#
# =============================================================================


class Automaton:
    """
    Represents a finite automaton (FA).
    Can be deterministic or not, complete or not, with or without epsilon.
    """

    def __init__(self):
        self.number      = None   # FA number (e.g. 6 for FA #06)
        self.nb_symbols  = 0      # size of the alphabet
        self.alphabet    = []     # list of symbols, e.g. ['a', 'b']
        self.nb_states   = 0      # number of states
        self.init_states = []     # list of initial state numbers
        self.final_states= []     # list of final (accepting) state numbers
        self.transitions = {}     # {(src, symbol): [list of targets]}
        self.state_labels = {}    # {state_index: label_string}

    # ------------------------------------------------------------------
    # Add a transition to the automaton
    # ------------------------------------------------------------------
    def add_transition(self, source, symbol, target):
        """
        Adds the transition: source --symbol--> target.

        If the key (source, symbol) already exists, the target is
        appended to the list (this is how non-determinism is handled).
        Duplicates are avoided.

        Example:
            add_transition(0, 'a', 1)
            add_transition(0, 'a', 2)   # NFA: two targets for same input
            → transitions[(0,'a')] = [1, 2]
        """
        key = (source, symbol)
        if key not in self.transitions:
            self.transitions[key] = []
        if target not in self.transitions[key]:
            self.transitions[key].append(target)

    # ------------------------------------------------------------------
    # Get the label for a state (id or custom label)
    # ------------------------------------------------------------------
    def get_state_label(self, state):
        """Returns the custom label if it exists, otherwise the state number as a string."""
        return str(self.state_labels.get(state, state))

    # ------------------------------------------------------------------
    # Get the list of reachable states from a given state and symbol
    # ------------------------------------------------------------------
    def get_targets(self, source, symbol):
        """
        Returns the list of states reachable from 'source' reading 'symbol'.
        Returns [] if no transition exists (not an error — just undefined).

        Example:
            get_targets(0, 'a') → [1, 2]   (NFA)
            get_targets(0, 'b') → []        (no transition)
        """
        return self.transitions.get((source, symbol), [])

    # ------------------------------------------------------------------
    # Check if a state is initial / final
    # ------------------------------------------------------------------
    def is_initial(self, state):
        return state in self.init_states

    def is_final(self, state):
        return state in self.final_states

    # ------------------------------------------------------------------
    # Check if epsilon transitions exist
    # ------------------------------------------------------------------
    def has_epsilon(self):
        """Returns True if the automaton has any epsilon ('*') transitions."""
        return any(symbol == '*' for (_, symbol) in self.transitions)


# =============================================================================
# READ AN AUTOMATON FROM A .TXT FILE
# =============================================================================

def read_automaton(filename, number=None):
    """
    Reads an automaton from a .txt file and returns an Automaton object.

    HOW IT WORKS:
        1. Read each line in order (the format is fixed).
        2. Parse each transition string like "0a1":
               - find the letter/symbol inside the string
               - everything before it = source state number
               - the letter itself = symbol
               - everything after it = target state number
        3. Store everything in an Automaton object.

    Returns None if the file is not found or is malformed.
    """
    automaton = Automaton()
    automaton.number = number

    try:
        with open(filename, 'r', encoding='utf-8') as f:

            # ---- Line 1: number of symbols ----
            automaton.nb_symbols = int(f.readline().strip())

            # Build the alphabet: 1 symbol → ['a'], 2 → ['a','b'], etc.
            # Alphabet always starts at 'a' (given in the project spec).
            automaton.alphabet = [chr(ord('a') + i)
                                  for i in range(automaton.nb_symbols)]

            # ---- Line 2: number of states ----
            automaton.nb_states = int(f.readline().strip())

            # ---- Line 3: initial states ----
            parts = f.readline().strip().split()
            nb_init = int(parts[0])
            automaton.init_states = [int(parts[i + 1]) for i in range(nb_init)]

            # ---- Line 4: final states ----
            parts = f.readline().strip().split()
            nb_final = int(parts[0])
            automaton.final_states = [int(parts[i + 1]) for i in range(nb_final)]

            # ---- Line 5: number of transitions ----
            nb_transitions = int(f.readline().strip())

            # ---- Remaining lines: transitions ----
            for _ in range(nb_transitions):
                line = f.readline().strip()
                if not line:
                    continue  # skip blank lines

                # Find the symbol inside the string.
                # It is the first alphabetic character OR the '*' character.
                # Everything before it = source state (could be multi-digit).
                # Everything after it  = target state (could be multi-digit).
                symbol_index = None
                for i, ch in enumerate(line):
                    if ch.isalpha() or ch == '*':
                        symbol_index = i
                        break

                if symbol_index is None:
                    print(f"  [WARNING] Unreadable transition: '{line}' — skipped.")
                    continue

                source = int(line[:symbol_index])
                symbol = line[symbol_index]
                target = int(line[symbol_index + 1:])

                automaton.add_transition(source, symbol, target)

    except FileNotFoundError:
        print(f"  [ERROR] File not found: {filename}")
        return None
    except Exception as e:
        print(f"  [ERROR] Could not read {filename}: {e}")
        return None

    return automaton


# =============================================================================
# DISPLAY AN AUTOMATON AS A TRANSITION TABLE
# =============================================================================

def display_automaton(automaton, title=None):
    """
    Prints the automaton as a formatted transition table.

    Column markers:
        -->   initial state
        <--   final (accepting) state
        <=>   both initial and final

    Missing transitions are shown as '--'.
    """
    if automaton is None:
        print("  [ERROR] Cannot display: automaton is None.")
        return

    # ---- Header ----
    num_str = f"FA #{automaton.number:02d}" if automaton.number is not None else "FA"
    if title:
        num_str = title

    alph_str = "{" + ", ".join(automaton.alphabet) + "}"
    print("=" * 72)
    print(f"  {num_str}  |  Alphabet: {alph_str}  |  {automaton.nb_states} state(s)")
    print("=" * 72)

    init_str  = ", ".join(automaton.get_state_label(s) for s in automaton.init_states)
    final_str = ", ".join(automaton.get_state_label(s) for s in automaton.final_states)
    print(f"  Initial states : {init_str}")
    print(f"  Final states   : {final_str}")
    print("-" * 72)

    # ---- Determine columns to show ----
    # Always show alphabet symbols; add epsilon column if needed.
    columns = list(automaton.alphabet)
    if automaton.has_epsilon():
        columns.append('*')

    # Calculate max widths for alignment
    max_label_len = max(len(automaton.get_state_label(s)) for s in range(automaton.nb_states))
    LABEL_WIDTH = max(5, max_label_len + 1)
    
    # Calculate cell width based on targets
    max_targets_len = 2
    for s in range(automaton.nb_states):
        for sym in columns:
            targets = automaton.get_targets(s, sym)
            if targets:
                t_str = ", ".join(automaton.get_state_label(t) for t in sorted(targets))
                max_targets_len = max(max_targets_len, len(t_str))
    
    CELL_WIDTH = max(10, max_targets_len + 2)

    # ---- Table header row ----
    header = f" {' ' * LABEL_WIDTH}  "
    for sym in columns:
        header += f"| {sym:^{CELL_WIDTH}}"
    print(header)

    separator = "-" * (LABEL_WIDTH + 4) + ("+" + "-" * (CELL_WIDTH + 2)) * len(columns)
    print(separator)

    # ---- One row per state ----
    for state in range(automaton.nb_states):
        is_init  = automaton.is_initial(state)
        is_final = automaton.is_final(state)

        if is_init and is_final:
            marker = "<->"
        elif is_init:
            marker = " ->"
        elif is_final:
            marker = " <-"
        else:
            marker = "   "

        label = automaton.get_state_label(state)
        row = f" {marker} {label:<{LABEL_WIDTH}}"
        for sym in columns:
            targets = automaton.get_targets(state, sym)
            if targets:
                cell = ", ".join(automaton.get_state_label(t) for t in sorted(targets))
            else:
                cell = "--"
            row += f"| {cell:^{CELL_WIDTH}}"
        print(row)

    print("-" * 72)
    print()
