# =============================================================================
# analysis.py
# Functions that INSPECT an automaton without modifying it.
# =============================================================================
#
# KEY CONCEPTS:
#
#   DETERMINISTIC:
#     A FA is deterministic (DFA) if:
#       1. It has exactly ONE initial state.
#       2. For every state and every symbol, there is AT MOST one transition.
#     → No ambiguity: the path through the automaton is always unique.
#
#   COMPLETE:
#     A DFA is complete if:
#       For every state and every symbol, there is EXACTLY one transition.
#     → No "dead end": every input is always handled.
#     Note: completeness only makes sense for a DFA (checked after determinism).
#
#   STANDARD:
#     A FA is standard if:
#       1. It has exactly ONE initial state.
#       2. No transition leads INTO the initial state.
#     → The initial state has no incoming edges.
#
# =============================================================================

from automaton import Automaton


# =============================================================================
# IS DETERMINISTIC?
# =============================================================================

def is_deterministic(automaton, verbose=True):
    """
    Checks whether the automaton is deterministic.

    A FA is NOT deterministic if:
        - It has more than one initial state, OR
        - There exists a (state, symbol) pair with more than one target.

    Parameters:
        automaton : the Automaton object to check
        verbose   : if True, print a detailed explanation

    Returns:
        True if deterministic, False otherwise.

    Example (NFA):
        State 0 on 'a' → {0, 1}   ← two targets = NOT deterministic
    """
    reasons = []  # we collect all reasons it is NOT deterministic

    # ---- Check 1: number of initial states ----
    if len(automaton.init_states) > 1:
        reasons.append(
            f"  - Multiple initial states: {automaton.init_states}"
        )

    # ---- Check 2: at most one target per (state, symbol) ----
    for (state, symbol), targets in automaton.transitions.items():
        if symbol == '*':
            # Epsilon transitions immediately make the FA non-deterministic
            reasons.append(
                f"  - Epsilon transition from state {state} (epsilon = non-deterministic)"
            )
        elif len(targets) > 1:
            reasons.append(
                f"  - State {state} on '{symbol}' leads to {targets} (multiple targets)"
            )

    # ---- Result ----
    if verbose:
        if reasons:
            print("  [DETERMINISTIC] NO — reasons:")
            for r in reasons:
                print(r)
        else:
            print("  [DETERMINISTIC] YES")

    return len(reasons) == 0


# =============================================================================
# IS COMPLETE?
# =============================================================================

def is_complete(automaton, verbose=True):
    """
    Checks whether the deterministic automaton is complete.

    A DFA is NOT complete if there exists a state and a symbol
    for which no transition is defined.

    WHY IT MATTERS:
        If we read a word and reach a "missing" transition, the word
        is rejected. A complete DFA always has somewhere to go.
        Missing transitions are made explicit by adding a "sink" (trap) state.

    Parameters:
        automaton : the Automaton object to check (assumed deterministic)
        verbose   : if True, print details

    Returns:
        True if complete, False otherwise.
    """
    missing = []  # list of (state, symbol) pairs with no transition

    for state in range(automaton.nb_states):
        for symbol in automaton.alphabet:
            targets = automaton.get_targets(state, symbol)
            if len(targets) == 0:
                missing.append((state, symbol))

    if verbose:
        if missing:
            print("  [COMPLETE] NO — missing transitions:")
            for (s, sym) in missing:
                print(f"    - State {s} on '{sym}' has no transition")
        else:
            print("  [COMPLETE] YES")

    return len(missing) == 0


# =============================================================================
# IS STANDARD?
# =============================================================================

def is_standard(automaton, verbose=True):
    """
    Checks whether the automaton is standard.

    A FA is NOT standard if:
        - It has more than one initial state, OR
        - Any transition leads INTO the initial state.

    WHY IT MATTERS:
        Standard automata are easier to compose (union, concatenation).
        Standardization adds a new initial state that "replaces" all existing
        initial states without being reachable from anywhere.

    Parameters:
        automaton : the Automaton object to check
        verbose   : if True, print details

    Returns:
        True if standard, False otherwise.
    """
    reasons = []

    # ---- Check 1: exactly one initial state ----
    if len(automaton.init_states) != 1:
        reasons.append(
            f"  - Has {len(automaton.init_states)} initial states "
            f"(must have exactly 1): {automaton.init_states}"
        )

    # ---- Check 2: no transition leads into the initial state ----
    # We go through all transitions and check if any target is an initial state
    if automaton.init_states:
        i0 = automaton.init_states[0]  # the (only) initial state if there is one
        for (src, sym), targets in automaton.transitions.items():
            for t in targets:
                if t in automaton.init_states:
                    reasons.append(
                        f"  - Transition {src} --'{sym}'--> {t} "
                        f"leads into initial state {t}"
                    )

    if verbose:
        if reasons:
            print("  [STANDARD] NO — reasons:")
            for r in reasons:
                print(r)
        else:
            print("  [STANDARD] YES")

    return len(reasons) == 0


# =============================================================================
# FULL ANALYSIS REPORT
# =============================================================================

def full_analysis(automaton):
    """
    Runs all three checks and prints a complete report.
    Returns a dict with the results.
    """
    print("=" * 62)
    print("  ANALYSIS")
    print("=" * 62)

    det = is_deterministic(automaton, verbose=True)
    print()

    # Completeness only makes sense for a DFA
    if det:
        comp = is_complete(automaton, verbose=True)
    else:
        print("  [COMPLETE] N/A — automaton is not deterministic")
        comp = False
    print()

    std = is_standard(automaton, verbose=True)
    print()

    print("-" * 62)
    print(f"  Summary: deterministic={det} | complete={comp} | standard={std}")
    print("-" * 62)
    print()

    return {"deterministic": det, "complete": comp, "standard": std}
