# =============================================================================
# operations.py
# Transformations that BUILD A NEW automaton from an existing one.
# =============================================================================
#
# OPERATIONS COVERED:
#   1. standardize(fa)          -> make the FA standard
#   2. complete(fa)             -> make the DFA complete (add sink state)
#   3. determinize(fa)          -> NFA -> DFA (subset construction)
#   4. epsilon_closure(fa, s)   -> helper for epsilon-NFA determinization
#   5. minimize(fa)             -> DFA -> minimal DFA (partition refinement)
#
# IMPORTANT RULE FROM THE PROJECT:
#   - You can only call complete() on a DFA (not an NFA).
#   - You can only call determinize() on an NFA (not a DFA).
#   - The program must check first and refuse if the rule is violated.
#
# =============================================================================

from automaton import Automaton, display_automaton


# =============================================================================
# 1. STANDARDIZATION
# =============================================================================
#
# ALGORITHM:
#   If the FA is already standard -> do nothing.
#   Otherwise:
#     1. Create a new initial state i* (number = nb_states).
#     2. i* is final if ANY of the old initial states was final.
#     3. For every transition OUT of any old initial state q0:
#            copy it as a transition OUT of i* with the same symbol and target.
#     4. Keep all existing states and transitions unchanged.
#     5. The only initial state is now i*.
#
# WHY THIS WORKS:
#   i* "mimics" all old initial states from step 0.
#   No transition points to i* (we only add outgoing transitions from i*).
#

def standardize(fa):
    """
    Returns a new standard FA equivalent to fa.
    If fa is already standard, returns it unchanged with a message.

    Recall: standard = one initial state, with no incoming transitions.
    """
    from analysis import is_standard

    if is_standard(fa, verbose=False):
        print("  [STANDARDIZE] Already standard — no change.")
        return fa

    print("  [STANDARDIZE] Building standard FA...")

    sfa = Automaton()
    sfa.number      = fa.number
    sfa.nb_symbols  = fa.nb_symbols
    sfa.alphabet    = fa.alphabet[:]
    sfa.nb_states   = fa.nb_states + 1       # one new state added
    sfa.final_states= fa.final_states[:]     # keep old final states

    # New initial state number
    new_init = fa.nb_states
    sfa.init_states = [new_init]

    # If any old initial state was final, new_init is also final
    for q in fa.init_states:
        if q in fa.final_states and new_init not in sfa.final_states:
            sfa.final_states.append(new_init)

    # Copy all existing transitions
    for (src, sym), targets in fa.transitions.items():
        for t in targets:
            sfa.add_transition(src, sym, t)

    # Add transitions from new_init = copy of all transitions from old initial states
    # We must also copy epsilon transitions if they exist!
    symbols = fa.alphabet + (['*'] if '*' in [s for (_, s) in fa.transitions] else [])
    for q0 in fa.init_states:
        for sym in symbols:
            for t in fa.get_targets(q0, sym):
                sfa.add_transition(new_init, sym, t)

    print(f"  New initial state: {new_init} (replaces {fa.init_states})")
    return sfa


# =============================================================================
# 2. COMPLETION
# =============================================================================
#
# ALGORITHM:
#   For every (state, symbol) pair where no transition exists:
#     -> add a transition to a new "sink" state (also called trap/dead state).
#   The sink state loops on itself for every symbol (it's a black hole).
#
# WHY THIS WORKS:
#   A complete DFA always has exactly one transition per (state, symbol).
#   The sink state handles all "dead" inputs — once there, you stay there.
#   The sink state is NOT final, so words reaching it are rejected.
#

def complete(fa):
    """
    Returns a new complete DFA equivalent to fa.
    Assumes fa is already deterministic.
    If fa is already complete, returns it unchanged.
    """
    from analysis import is_complete

    if is_complete(fa, verbose=False):
        print("  [COMPLETE] Already complete — no change.")
        return fa

    print("  [COMPLETE] Adding sink state...")

    cfa = Automaton()
    cfa.number       = fa.number
    cfa.nb_symbols   = fa.nb_symbols
    cfa.alphabet     = fa.alphabet[:]
    cfa.init_states  = fa.init_states[:]
    cfa.final_states = fa.final_states[:]

    sink = fa.nb_states            # sink state number
    cfa.nb_states = fa.nb_states + 1

    # Copy all existing transitions
    for (src, sym), targets in fa.transitions.items():
        for t in targets:
            cfa.add_transition(src, sym, t)

    # Fill missing transitions → sink
    added = 0
    for state in range(fa.nb_states):
        for sym in fa.alphabet:
            if not fa.get_targets(state, sym):
                cfa.add_transition(state, sym, sink)
                added += 1

    # Sink loops on itself for every symbol
    for sym in fa.alphabet:
        cfa.add_transition(sink, sym, sink)

    # Preserve composition metadata if it exists
    if hasattr(fa, '_composition'):
        cfa._composition = fa._composition.copy()
        cfa._composition[sink] = frozenset()
    
    # Preserve/Add state labels if they exist
    if hasattr(fa, 'state_labels'):
        cfa.state_labels = fa.state_labels.copy()
    cfa.state_labels[sink] = "SINK"

    print(f"  Added sink state {sink} with {added} incoming transition(s).")
    return cfa


# =============================================================================
# EPSILON-CLOSURE (helper for determinization of epsilon-NFA)
# =============================================================================
#
# CONCEPT:
#   The epsilon-closure of a set S of states is the set of ALL states
#   reachable from any state in S using ONLY epsilon transitions (zero or more).
#   This is computed by a simple graph traversal (BFS/DFS).
#
# EXAMPLE:
#   States: 0 --eps--> 1 --eps--> 2,  0 --a--> 3
#   epsilon_closure({0}) = {0, 1, 2}
#   (we can reach 1 from 0 via eps, and 2 from 1 via eps)
#

def epsilon_closure(fa, states):
    """
    Returns the epsilon-closure of a set/list of states.
    Uses iterative DFS (stack-based).

    Parameters:
        fa     : the Automaton
        states : an iterable of state numbers

    Returns:
        A frozenset of all states reachable via epsilon from 'states'.
    """
    closure = set(states)
    stack   = list(states)

    while stack:
        s = stack.pop()
        for t in fa.get_targets(s, '*'):
            if t not in closure:
                closure.add(t)
                stack.append(t)

    return frozenset(closure)


# =============================================================================
# 3. DETERMINIZATION (Subset Construction Algorithm)
# =============================================================================
#
# ALGORITHM — "Subset Construction":
#   Each state in the new DFA = a SET of states from the original NFA.
#
#   Step 1: Start state of DFA = epsilon_closure({initial states of NFA}).
#   Step 2: For each unprocessed DFA state S and each symbol a:
#               compute MOVE(S, a) = union of targets of all states in S on 'a'
#               compute T = epsilon_closure(MOVE(S, a))
#               T becomes a new DFA state (if not seen before)
#               add transition: S --a--> T
#   Step 3: A DFA state is final if it contains at least one NFA final state.
#   Step 4: Repeat until no new states are found.
#
# EXAMPLE:
#   NFA states: 0 (init), 1, 2 (final)
#   Transitions: 0-a->{0,1}, 0-b->{0}, 1-b->{2}
#   DFA:
#     {0}    --a--> {0,1}   --b--> {0,2}
#     {0}    --b--> {0}
#     {0,1}  --a--> {0,1}
#     {0,1}  --b--> {0,2}
#     {0,2}  --a--> {0,1}  (2 is final -> {0,2} is final in DFA)
#     {0,2}  --b--> {0}
#

def determinize(fa):
    """
    Converts a non-deterministic FA into an equivalent complete DFA.
    Handles both plain NFA and epsilon-NFA.

    Prints each step of the subset construction for traceability.

    Returns the new complete DFA.
    """
    print("  [DETERMINIZE] Running subset construction...")
    print()

    # ---- Step 1: compute the initial DFA state ----
    if fa.has_epsilon():
        start_set = epsilon_closure(fa, fa.init_states)
    else:
        start_set = frozenset(fa.init_states)

    # Map: frozenset of NFA states → DFA state number
    subset_to_id = {start_set: 0}
    id_to_subset = {0: start_set}
    queue    = [start_set]   # subsets to process
    next_id  = 1

    dfa = Automaton()
    dfa.number      = fa.number
    dfa.nb_symbols  = fa.nb_symbols
    dfa.alphabet    = fa.alphabet[:]
    dfa.init_states = [0]
    dfa.final_states= []
    dfa.transitions = {}

    # Mark start state as final if it contains a final NFA state
    if any(s in fa.final_states for s in start_set):
        dfa.final_states.append(0)

    # ---- Step 2: process each subset ----
    print(f"  {'DFA State':<12} {'Composition':<20}", end="")
    for sym in fa.alphabet:
        print(f"  {'on ' + repr(sym):<12}", end="")
    print()
    print("  " + "-" * (12 + 20 + 14 * fa.nb_symbols))

    while queue:
        current_set = queue.pop(0)
        current_id  = subset_to_id[current_set]

        # Format: show DFA state number and its NFA composition
        composition = "{" + ",".join(str(s) for s in sorted(current_set)) + "}"
        row = f"  {current_id:<12} {composition:<20}"

        for sym in fa.alphabet:
            # MOVE: collect all targets of states in current_set on sym
            move = set()
            for nfa_state in current_set:
                for t in fa.get_targets(nfa_state, sym):
                    move.add(t)

            # Apply epsilon closure to the result
            if fa.has_epsilon():
                target_set = epsilon_closure(fa, move)
            else:
                target_set = frozenset(move)

            if not target_set:
                # Empty set = sink (we still need to go somewhere)
                # We represent the empty set as a special sink later
                row += f"  {'{}':<12}"
                continue

            # Assign a new DFA state number if not seen before
            if target_set not in subset_to_id:
                subset_to_id[target_set] = next_id
                id_to_subset[next_id]    = target_set
                queue.append(target_set)

                # Is this new state final?
                if any(s in fa.final_states for s in target_set):
                    dfa.final_states.append(next_id)

                next_id += 1

            target_id = subset_to_id[target_set]
            dfa.add_transition(current_id, sym, target_id)
            target_comp = "{" + ",".join(str(s) for s in sorted(target_set)) + "}"
            row += f"  {str(target_id) + ' ' + target_comp:<12}"

        print(row)

    print()

    # ---- Step 3: finalize DFA ----
    dfa.nb_states = next_id

    # Assign labels based on composition (Example: {1,2,3} -> "1.2.3")
    for dfa_id, nfa_set in id_to_subset.items():
        if not nfa_set:
            label = "{}"
        else:
            label = ".".join(str(s) for s in sorted(nfa_set))
        dfa.state_labels[dfa_id] = label

    # Print the composition table
    print("  Composition of DFA states:")
    for dfa_id, nfa_set in sorted(id_to_subset.items()):
        nfa_str = "{" + ",".join(str(s) for s in sorted(nfa_set)) + "}"
        final_mark = " [FINAL]" if dfa_id in dfa.final_states else ""
        print(f"    DFA state {dfa.state_labels[dfa_id]} = NFA states {nfa_str}{final_mark}")
    print()

    # ---- Step 4: complete the DFA (add sink for missing transitions) ----
    from analysis import is_complete
    dfa._composition = id_to_subset  # store before completion to ensure it's available
    
    if not is_complete(dfa, verbose=False):
        print("  [DETERMINIZE] Completing the DFA (adding sink state)...")
        # complete() will now preserve dfa._composition and dfa.state_labels
        dfa = complete(dfa)

    return dfa


# =============================================================================
# 4. MINIMIZATION (Partition Refinement / Moore's Algorithm)
# =============================================================================
#
# ALGORITHM:
#   Input: a complete DFA.
#   Goal: merge states that are "equivalent" (indistinguishable).
#
#   Two states p and q are EQUIVALENT if:
#     - They are both final or both non-final, AND
#     - For every symbol a: transition(p, a) and transition(q, a) lead
#       to equivalent states.
#
#   STEPS:
#     1. Initial partition P0 = {F, Q\F}
#        (final states in one group, non-final in another)
#     2. Refine: for each group G in the partition, and each symbol a,
#        split G if two states in G go to DIFFERENT groups on 'a'.
#     3. Repeat until the partition doesn't change.
#     4. Each group becomes one state in the minimal DFA.
#
# EXAMPLE:
#   States: 0,1,2,3   Final: {3}
#   P0 = [{0,1,2}, {3}]
#   After refining on 'a': maybe [{0,2},{1},{3}]
#   ... until stable.
#

def minimize(fa):
    """
    Returns the minimal complete DFA equivalent to fa.
    Assumes fa is a complete DFA.

    Prints each step of the partition refinement.
    """
    print("  [MINIMIZE] Running partition refinement...")
    print()

    states  = list(range(fa.nb_states))
    finals  = set(fa.final_states)
    non_fin = set(states) - finals

    # ---- Step 1: initial partition ----
    # Remove empty groups (e.g., if all states are final)
    partition = []
    if finals:
        partition.append(frozenset(finals))
    if non_fin:
        partition.append(frozenset(non_fin))

    def get_group(state, current_partition):
        """Returns the index of the group containing 'state'."""
        for i, group in enumerate(current_partition):
            if state in group:
                return i
        return -1  # should not happen

    step = 0
    while True:
        step += 1
        # Print current partition
        part_str = " | ".join(
            "{" + ",".join(str(s) for s in sorted(g)) + "}" for g in partition
        )
        print(f"  Step {step}: partition = [{part_str}]")
        
        # Print transitions between groups for this partition
        print(f"    {'Group':<8}", end="")
        for sym in fa.alphabet:
            print(f" | {sym:^10}", end="")
        print("\n    " + "-" * (8 + 13 * len(fa.alphabet)))
        
        for i, group in enumerate(partition):
            rep = list(group)[0]
            row_str = f"    G{i:<6}"
            for sym in fa.alphabet:
                target = fa.get_targets(rep, sym)[0] if fa.get_targets(rep, sym) else -1
                target_group = get_group(target, partition)
                if target_group != -1:
                    row_str += f" | {f'G{target_group}':^10}"
                else:
                    row_str += f" | {'--':^10}"
            print(row_str)
        print()

        # ---- Refine ----
        new_partition = []
        for group in partition:
            # Try to split this group
            # Two states stay together if, for every symbol, they go
            # to the SAME group.
            sub_groups = {}  # signature → list of states

            for state in group:
                # Signature = tuple of group indices for each symbol
                sig = tuple(
                    get_group(fa.get_targets(state, sym)[0]
                               if fa.get_targets(state, sym) else -1,
                               partition)
                    for sym in fa.alphabet
                )
                if sig not in sub_groups:
                    sub_groups[sig] = []
                sub_groups[sig].append(state)

            for sub in sub_groups.values():
                new_partition.append(frozenset(sub))

        # ---- Check if stable ----
        if set(new_partition) == set(partition):
            print(f"  -> Partition is stable after {step} step(s).\n")
            break
        partition = new_partition

    # ---- Build minimal DFA ----
    # Each group in the final partition = one state in the minimal DFA.
    # Assign new state numbers and labels.

    # Find which group each original state belongs to
    state_to_group = {}
    for i, group in enumerate(partition):
        for s in group:
            state_to_group[s] = i

    mfa = Automaton()
    mfa.number      = fa.number
    mfa.nb_symbols  = fa.nb_symbols
    mfa.alphabet    = fa.alphabet[:]
    mfa.nb_states   = len(partition)
    mfa.init_states = [state_to_group[fa.init_states[0]]]
    mfa.final_states= []
    mfa.transitions = {}

    # A group is final if it contains any final state
    for i, group in enumerate(partition):
        if any(s in finals for s in group):
            mfa.final_states.append(i)
        
        # Build label: "G0", "G1", etc. or using representatives
        mfa.state_labels[i] = f"G{i}"

    # Build transitions and print group transition table
    print("  Final Group Transitions:")
    print(f"    {'From':<6}", end="")
    for sym in fa.alphabet:
        print(f" | {sym:^10}", end="")
    print("\n    " + "-" * (6 + 13 * len(fa.alphabet)))

    for i, group in enumerate(partition):
        rep = min(group)  # any member works; use the smallest for consistency
        row_str = f"    G{i:<4}"
        for sym in fa.alphabet:
            targets = fa.get_targets(rep, sym)
            if targets:
                target_group = state_to_group[targets[0]]
                mfa.add_transition(i, sym, target_group)
                row_str += f" | {f'G{target_group}':^10}"
            else:
                row_str += f" | {'--':^10}"
        print(row_str)
    print()

    # Check if already minimal
    if mfa.nb_states == fa.nb_states:
        print("  The automaton was already minimal.\n")
    else:
        print(f"  Reduced from {fa.nb_states} to {mfa.nb_states} state(s).\n")

    # Store composition for display (in terms of FA names)
    mfa._composition = {}
    for i, group in enumerate(partition):
        new_subset = set()
        for s in group:
            # If the source FA already had composition (it was a CDFA), 
            # we should merge those subsets.
            if hasattr(fa, '_composition'):
                new_subset.update(fa._composition[s])
            else:
                new_subset.add(s)
        mfa._composition[i] = frozenset(new_subset)
        
        # Update label based on merged composition
        mfa.state_labels[i] = ".".join(str(s) for s in sorted(new_subset)) if new_subset else "{}"

    return mfa


# =============================================================================
# DISPLAY COMPOSITION TABLE
# =============================================================================

def display_composition(automaton, label="State composition"):
    """
    Displays the state composition table for determinized or minimized automata.
    (i.e., which original states each new state corresponds to.)
    """
    if not hasattr(automaton, '_composition'):
        return

    print(f"  {label}:")
    for new_state, old_states in sorted(automaton._composition.items()):
        old_str = "{" + ", ".join(str(s) for s in sorted(old_states)) + "}"
        print(f"    State {new_state}  <-  {old_str}")
    print()
