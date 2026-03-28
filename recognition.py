# =============================================================================
# recognition.py
# Word recognition and complementary language automaton.
# =============================================================================
#
# KEY CONCEPTS:
#
#   WORD RECOGNITION:
#     Given a word w = a1 a2 ... an and a complete DFA A:
#       Start in the initial state.
#       Read each character one by one, follow transitions.
#       After reading all characters: if in a FINAL state → ACCEPTED.
#       Otherwise → REJECTED.
#
#     The word is read as a whole string first (not letter by letter)
#     as required by the project spec.
#
#   COMPLEMENTARY AUTOMATON:
#     Given a complete DFA A recognizing language L:
#       The complementary automaton recognizes Σ* minus L (all words NOT in L).
#       Construction: simply SWAP final and non-final states.
#       → Final states become non-final.
#       → Non-final states become final.
#     This only works on a COMPLETE DFA (every input must be handled).
#
# =============================================================================

from automaton import Automaton, display_automaton


# =============================================================================
# WORD RECOGNITION
# =============================================================================

def recognize_word(word, automaton):
    """
    Tests whether 'automaton' accepts 'word'.

    The automaton must be a complete DFA (deterministic + complete).
    The function simulates the run of the automaton on the word.

    Parameters:
        word      : a string to test (e.g. "abba")
        automaton : a complete DFA

    Returns:
        True if the word is accepted, False otherwise.

    Prints the step-by-step path through the automaton.

    Example:
        word = "ab", DFA: 0 -a-> 1 -b-> 2 (final)
        Step 0: state 0
        Step 1: read 'a' → state 1
        Step 2: read 'b' → state 2  [FINAL]
        → ACCEPTED
    """
    # ---- Handle empty word ----
    if word == "":
        state = automaton.init_states[0]
        accepted = state in automaton.final_states
        result = "ACCEPTED" if accepted else "REJECTED"
        print(f"  Empty word ε: initial state {state} is"
              f"{'' if accepted else ' NOT'} final → {result}")
        return accepted

    # ---- Check all characters are in the alphabet ----
    for ch in word:
        if ch not in automaton.alphabet:
            print(f"  [ERROR] Character '{ch}' is not in the alphabet "
                  f"{automaton.alphabet}.")
            return False

    # ---- Simulate the run ----
    state = automaton.init_states[0]
    print(f"  Start: state {state}")

    for i, ch in enumerate(word):
        targets = automaton.get_targets(state, ch)

        if not targets:
            # This should not happen in a complete DFA
            print(f"  Step {i+1}: read '{ch}' → NO TRANSITION (incomplete DFA?)")
            print(f"  → REJECTED\n")
            return False

        next_state = targets[0]  # DFA: exactly one target
        final_mark = " [FINAL]" if next_state in automaton.final_states else ""
        print(f"  Step {i+1}: read '{ch}' → state {next_state}{final_mark}")
        state = next_state

    accepted = state in automaton.final_states
    result   = "ACCEPTED (Yes) [OK]" if accepted else "REJECTED (No) [FAILED]"
    print(f"  → {result}\n")
    return accepted


def recognition_loop(automaton):
    """
    Repeatedly asks the user for words to test until they type 'end'.

    The word is read as a complete string before being tested,
    as required by the project specification.
    """
    print("=" * 62)
    print("  WORD RECOGNITION")
    print(f"  Alphabet: {automaton.alphabet}")
    print("  (type 'end' to stop)")
    print("=" * 62)
    print()

    while True:
        word = input("  Enter a word: ").strip()

        if word.lower() == 'end':
            print("  Stopping word recognition.\n")
            break

        print()
        recognize_word(word, automaton)


# =============================================================================
# COMPLEMENTARY AUTOMATON
# =============================================================================

def complementary(automaton):
    """
    Constructs the automaton recognizing the COMPLEMENTARY language.

    Input: a complete DFA (deterministic + complete).
    Output: a new complete DFA where final and non-final states are swapped.

    HOW IT WORKS:
        L(A)  = set of words accepted by A
        L(Ac) = Σ* minus L(A) = all words NOT accepted by A
        Construction: swap final ↔ non-final states.

    WHY COMPLETENESS IS REQUIRED:
        If A is incomplete, some words reach a "dead end" (no transition).
        Those words are implicitly rejected, but they would not be correctly
        accepted by the complement (since the complement of implicit rejection
        is not the same as explicit acceptance).

    Parameters:
        automaton : a complete DFA

    Returns:
        A new Automaton object representing the complementary language.
    """
    all_states = set(range(automaton.nb_states))
    old_finals  = set(automaton.final_states)
    new_finals  = list(all_states - old_finals)

    comp = Automaton()
    comp.number       = automaton.number
    comp.nb_symbols   = automaton.nb_symbols
    comp.alphabet     = automaton.alphabet[:]
    comp.nb_states    = automaton.nb_states
    comp.init_states  = automaton.init_states[:]
    comp.final_states = sorted(new_finals)

    # Transitions are exactly the same — only final states change
    for (src, sym), targets in automaton.transitions.items():
        for t in targets:
            comp.add_transition(src, sym, t)

    print(f"  Old final states : {sorted(old_finals)}")
    print(f"  New final states : {sorted(new_finals)}")
    print()

    return comp
