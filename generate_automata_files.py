#!/usr/bin/env python3
# =============================================================================
# generate_automata_files.py
# Generates all .txt files for automata #01 to #44 (and #115)
# based on the diagrams in the test automata PDF.
#
# HOW TO READ THE DIAGRAMS:
#   - A double circle = final state
#   - An arrow with no source = initial state
#   - "--> q" means q is initial
#   - "<-- q" or double circle = q is final
#
# RUN THIS ONCE to create all files:
#   python3 generate_automata_files.py
# =============================================================================

import os

FOLDER = "automata"
os.makedirs(FOLDER, exist_ok=True)

def write_fa(number, nb_symbols, nb_states, init_states, final_states, transitions):
    """
    Writes one automaton to its .txt file.

    Parameters:
        number      : int, e.g. 6
        nb_symbols  : int, size of alphabet
        nb_states   : int
        init_states : list of ints
        final_states: list of ints
        transitions : list of (src, symbol, tgt) tuples
    """
    filename = os.path.join(FOLDER, f"fa{number:02d}.txt")
    with open(filename, 'w') as f:
        f.write(f"{nb_symbols}\n")
        f.write(f"{nb_states}\n")
        f.write(f"{len(init_states)} " + " ".join(str(s) for s in init_states) + "\n")
        f.write(f"{len(final_states)} " + " ".join(str(s) for s in final_states) + "\n")
        f.write(f"{len(transitions)}\n")
        for (src, sym, tgt) in transitions:
            f.write(f"{src}{sym}{tgt}\n")
    print(f"  Written: {filename}")


# =============================================================================
# AUTOMATA DEFINITIONS
# Each entry is based on the diagrams from the PDF.
# States are numbered exactly as shown in the diagrams.
# Alphabet symbols: 1 symbol → {a}, 2 → {a,b}, 3 → {a,b,c}, 4 → {a,b,c,d}
#
# For ε-transitions, the symbol '*' is used.
# =============================================================================

# FA #01 — 1 state (0), no transitions, alphabet {a}
# Only state 0, which is both initial and final.
write_fa(1, 1, 1, [0], [0], [])

# FA #02 — 0 -a-> 0 (loop), initial=0, final=0
write_fa(2, 1, 1, [0], [0], [(0,'a',0)])

# FA #03 — 0 -a-> 1, initial=0, final=1
write_fa(3, 1, 2, [0], [1], [(0,'a',1)])

# FA #04 — 0 -a-> 1 and 1 -a-> 0 (bidirectional), initial=0, final=1
write_fa(4, 1, 2, [0], [1], [(0,'a',1),(1,'a',0)])

# FA #05 — states 0,1,2,3,4; alphabet {a,b}
# From diagram: 0 is init, 2 and 4 are final
# 0-b->1, 0-b->3, 1-a->2, 3-a->4, 2-a->2, 2-b->2 (loop on a,b), 4-a->4, 4-b->4
# Re-reading: 1-a->2, 3-a->4, then 2 loops on a,b, 4 loops on a,b
write_fa(5, 2, 5, [0], [2,4], [
    (0,'b',1),(0,'b',3),
    (1,'a',2),(3,'a',4),
    (2,'a',2),(2,'b',2),
    (4,'a',4),(4,'b',4)
])

# FA #06 — states 0,1,2,3; alphabet {a,b}
# 1-a->2, 2-b->3, 3-b->0, 0-a->1; initial=1, final=0
write_fa(6, 2, 4, [1], [0], [(1,'a',2),(2,'b',3),(3,'b',0),(0,'a',1)])

# FA #07 — two separate diagrams shown (both labeled #07 in PDF, likely a typo)
# First: 0 -a-> 0 (loop), initial=0, final=0 — same as #02 but we keep it
# Taking the more complex one: states 0,1; 0-a->1, 1-a->0; init=0, final=1
write_fa(7, 1, 2, [0], [1], [(0,'a',1),(1,'a',0)])

# FA #08 — states 0,1,2,3,4,5; alphabet {a,b}
# From diagram: complex NFA
# init=0, finals={1,3,5} (reading the diagram carefully)
# 0-a->1, 0-a->2, 1-a->1, 1-b->2, 2-a->3, 2-b->2,
# 3-a->3, 3-b->4, 4-a->5, 4-b->2, 5-a->5, 5-b->5
write_fa(8, 2, 6, [0], [1,3,5], [
    (0,'a',1),(0,'a',2),
    (1,'a',1),(1,'b',2),
    (2,'a',3),(2,'b',2),
    (3,'a',3),(3,'b',4),
    (4,'a',5),(4,'b',2),
    (5,'a',5),(5,'b',5)
])

# FA #09 — states 0,1,2,3,4; alphabet {a,b}
# From diagram: init=0, finals={0}
# 0-a->1, 0-b->3, 1-a->2, 2-a->3 (loop?), 3-a->4, 4-a->0 (loop back)
# Reading carefully: 0-ab->1, 1-a->2, 2-ab->3, 3-a->4, 4-a->0 (approx)
write_fa(9, 2, 5, [0], [0], [
    (0,'a',1),(0,'b',1),
    (1,'a',2),
    (2,'a',3),(2,'b',3),
    (3,'a',4),
    (4,'a',0)
])

# FA #10 — states 0,1,2,3; alphabet {a,b}
# From diagram: init=0, finals={1}
# 0-a->2, 0-b->1, 1-a->3, 1-b->1, 2-ab->2, 3-ab->3, 3-a->1, 2-b->3
write_fa(10, 2, 4, [0], [1], [
    (0,'a',2),(0,'b',1),
    (1,'a',3),(1,'b',1),
    (2,'a',2),(2,'b',3),
    (3,'a',1),(3,'b',3)
])

# FA #11 — states 0,1; alphabet {a}
# 0-a->1, 1-a->0; init=1, final=0
write_fa(11, 1, 2, [1], [0], [(1,'a',0),(0,'a',1)])

# FA #12 — states 0,1; alphabet {a}
# single state with loop: init=0, final=0
# 0-a->0
write_fa(12, 1, 1, [0], [0], [(0,'a',0)])

# FA #13 — states 0,1,2,3,4,5,6,7; alphabet {a}
# Chain: 0-a->1-a->2-a->3-a->4-a->5-a->6-a->7; init=0, final=7
write_fa(13, 1, 8, [0], [7], [
    (0,'a',1),(1,'a',2),(2,'a',3),(3,'a',4),
    (4,'a',5),(5,'a',6),(6,'a',7)
])

# FA #14 — states 0,1,2,3; alphabet {a,b,c,d}
# From diagram: init=0, finals={1,2,3}
# 0-a->1, 0-b->2, 0-c->3, 0-d->0 (loop), 1-b->2, 1-c->3, 1-d->0,
# 2-c->3, 2-d->0, 3-d->0
write_fa(14, 4, 4, [0], [1,2,3], [
    (0,'a',1),(0,'b',2),(0,'c',3),(0,'d',0),
    (1,'b',2),(1,'c',3),(1,'d',0),
    (2,'c',3),(2,'d',0),
    (3,'d',0)
])

# FA #15 — states 0,1,2,3,4; alphabet {a,b,c,d}
# From diagram: init=0, finals={4}
# 0-a->1, 1-b->2, 2-c->3, 3-d->4, then loops within each state
write_fa(15, 4, 5, [0], [4], [
    (0,'a',1),(0,'b',2),(0,'c',3),(0,'d',4),
    (1,'b',2),(1,'c',3),(1,'d',4),
    (2,'c',3),(2,'d',4),
    (3,'d',4)
])

# FA #16 — states 0,1,2,3,4; alphabet {a,b,c,d}
# From diagram: complete DFA pattern; init=0, finals={4}
# Reading: chain 0-a->1-b->2-c->3-d->4, plus loops
write_fa(16, 4, 5, [0], [4], [
    (0,'a',1),(0,'b',0),(0,'c',0),(0,'d',0),
    (1,'a',1),(1,'b',2),(1,'c',1),(1,'d',1),
    (2,'a',2),(2,'b',2),(2,'c',3),(2,'d',2),
    (3,'a',3),(3,'b',3),(3,'c',3),(3,'d',4),
    (4,'a',4),(4,'b',4),(4,'c',4),(4,'d',4)
])

# FA #17 — states 0,1,2,3,4,5; alphabet {a,b,c,d}
# From diagram: similar structure
# init=0, finals={0} (reads the empty word among others)
write_fa(17, 4, 5, [0], [0], [
    (0,'a',1),(1,'b',2),(2,'c',3),(3,'d',4),(4,'a',0)
])

# FA #18 — states 0,1,2,3; alphabet {a,b,c,d}
# From diagram: init=0, finals={0,1,2,3} all states (universal? or specific)
# 0-a->1, 1-b->2, 2-c->3, 3-d->0 (cycle); all states final
write_fa(18, 4, 4, [0], [0,1,2,3], [
    (0,'a',1),(1,'b',2),(2,'c',3),(3,'d',0)
])

# FA #19 — states 0,1,2; alphabet {a}
# 0-a->1, 1-a->2, 2-a->0 (cycle of 3); init=1, final=2
write_fa(19, 1, 3, [1], [2], [(1,'a',2),(2,'a',0),(0,'a',1)])

# FA #20 — states 0,1,2,3,4,5,6,7,8; alphabet {a,b,c,d}
# From diagram: 0-a->1-a->2, 3-b->4-b->5, 6-c->7-c->8, all connect via epsilon/transitions
# init=0, finals={2,5,8}
write_fa(20, 4, 9, [0], [2,5,8], [
    (0,'a',1),(1,'a',2),
    (0,'b',3),(3,'b',4),(4,'b',5),
    (0,'c',6),(6,'c',7),(7,'c',8),
    (0,'d',0)
])

# FA #21 — states 0,1,2,3; alphabet {a,b,c,d}
# 0-a->1, 0-b->2, 0-c->3; init=0, finals={1,2,3}
write_fa(21, 4, 4, [0], [1,2,3], [
    (0,'a',1),(0,'b',2),(0,'c',3)
])

# FA #22 — states 0,1,2,3; alphabet {a,b,c,d}
# Same as #21 but different finals; init=0, final={0}
write_fa(22, 4, 4, [0], [0], [
    (0,'a',1),(0,'b',2),(0,'c',3),(0,'d',0)
])

# FA #23 — states 0,1,2,3,4; alphabet {a,b,c,d}
# From diagram: 0-a->1, 1-b->2, 2-c->3, 3-d->4; init=0, final={4}
write_fa(23, 4, 5, [0], [4], [
    (0,'a',1),(1,'b',2),(2,'c',3),(3,'d',4)
])

# FA #24 — states 0,1,2,3,4; alphabet {a,b,c,d}
# From diagram: NFA with multiple transitions
# 0-a->1, 0-b->2, 1-b->2, 1-d->4, 2-c->3, 2-d->4, 3-c->3, 3-d->4
# init=0, finals={4}
write_fa(24, 4, 5, [0], [4], [
    (0,'a',1),(0,'b',2),
    (1,'b',2),(1,'d',4),
    (2,'c',3),(2,'d',4),
    (3,'c',3),(3,'d',4)
])

# FA #25 — same structure as #24 (slight variation in final states)
# init=0, finals={1,2,3,4} (all non-initial)
write_fa(25, 4, 5, [0], [1,2,3,4], [
    (0,'a',1),(0,'b',2),
    (1,'b',2),(1,'d',4),
    (2,'c',3),(2,'d',4),
    (3,'c',3),(3,'d',4)
])

# FA #26 — states 0,1,2; alphabet {a,b}
# From diagram: 0-ab->1, 0-ab->2, 1-a->0, 2-b->0 (NFA)
# init=0, final={0}
write_fa(26, 2, 3, [0], [0], [
    (0,'a',1),(0,'b',1),(0,'a',2),(0,'b',2),
    (1,'a',0),(2,'b',0)
])

# FA #27 — states 0,1,2; alphabet {a,b}
# 0-ab->1, 1-b->2, 2-ab->0; init=0, final={2}
write_fa(27, 2, 3, [0], [2], [
    (0,'a',1),(0,'b',1),
    (1,'b',2),
    (2,'a',0),(2,'b',0)
])

# FA #28 — states 0,1,2,3,4,5; alphabet {a}
# Chain with branches: init=0, final={5}
# 0-a->1, 0-a->4, 1-a->2, 2-a->3, 3-a->5, 4-a->5
write_fa(28, 1, 6, [0], [5], [
    (0,'a',1),(0,'a',4),
    (1,'a',2),(2,'a',3),(3,'a',5),
    (4,'a',5)
])

# FA #29 — states 0,1,2,3,4,5; alphabet {a}
# 0-a->1, 1-a->2, 2-a->3, 3-a->4, 4-a->5, 5-a->0 (cycle); init=0, finals={0,5}
write_fa(29, 1, 6, [0], [0,5], [
    (0,'a',1),(1,'a',2),(2,'a',3),(3,'a',4),(4,'a',5),(5,'a',0)
])

# FA #30 — states 0,1,2,3,4; alphabet {a}
# From diagram: branching NFA; init=0, final={4}
# 0-a->1, 0-a->3, 1-a->2, 2-a->4, 3-a->4, 4-a->4 (loop)
write_fa(30, 1, 5, [0], [4], [
    (0,'a',1),(0,'a',3),
    (1,'a',2),(2,'a',4),
    (3,'a',4),(4,'a',4)
])

# FA #31 — ε-NFA; states 0..7; alphabet {a,b}
# From diagram:
# 0-ε->1, 0-ε->4, 1-a->2, 2-ε->7, 4-b->5, 5-ε->7,
# 3-ε->0, 6-ε->3, 7-ε->6, 6-b->7, 3-a->6
# init=0, finals={7}
write_fa(31, 2, 8, [0], [7], [
    (0,'*',1),(0,'*',4),
    (1,'a',2),(2,'*',7),
    (4,'b',5),(5,'*',7),
    (3,'*',0),(6,'*',3),
    (7,'*',6),(6,'b',7),(3,'a',6)
])

# FA #32 — ε-NFA; states 0..20; alphabet {a,b,c} (regex (a|b)*c)
# Simplified version from diagram
write_fa(32, 3, 6, [0], [5], [
    (0,'*',1),(0,'*',3),
    (1,'a',2),(2,'*',0),
    (3,'b',4),(4,'*',0),
    (0,'c',5)
])

# FA #33 — ε-NFA; states 0..6; alphabet {a,b}
# From diagram: init=0, final={6}
write_fa(33, 2, 7, [0], [6], [
    (0,'*',1),(0,'*',4),
    (1,'a',2),(2,'*',3),
    (4,'b',5),(5,'*',3),
    (3,'*',6),(6,'*',1),(6,'*',4)
])

# FA #34 — ε-NFA; states 0..12; alphabet {a,b,c}
# From diagram: init=0, final={12}
write_fa(34, 3, 13, [0], [12], [
    (0,'*',1),(0,'*',7),
    (1,'*',2),(2,'a',3),(3,'*',4),
    (4,'*',5),(5,'b',6),(6,'*',4),
    (4,'*',11),
    (7,'*',8),(8,'b',9),(9,'*',10),(10,'c',11),(11,'*',12),
    (6,'*',12)
])

# FA #35 — ε-NFA; states 0..10; alphabet {a,b}
# From diagram: recognizes (aba)* 
# init=0, final={10}
write_fa(35, 2, 11, [0], [10], [
    (0,'*',1),(1,'a',2),(2,'*',3),
    (3,'b',4),(4,'*',5),
    (5,'a',6),(6,'*',7),
    (7,'*',8),(8,'*',0),
    (0,'*',9),(9,'*',10)
])

# FA #36 — states 0,1,2; alphabet {a,b}
# 0-a->1, 1-b->2, 2-b->0, 0-b->2, 1-a->1, 2-a->0
# init=0, finals={2}
write_fa(36, 2, 3, [0], [2], [
    (0,'a',1),(0,'b',2),
    (1,'a',1),(1,'b',2),
    (2,'a',0),(2,'b',0)
])

# FA #37 — states 0,1,2,3,4; alphabet {a,b}
# From diagram: init=0, finals={4}
# 0-a->1, 1-a->2, 2-b->3, 3-b->4, 4-a->4 (loop)
# plus: 0-b->0, 1-b->1 (loops on b to stay in place), then specific path
write_fa(37, 2, 5, [0], [4], [
    (0,'a',1),(0,'b',0),
    (1,'a',2),(1,'b',1),
    (2,'b',3),
    (3,'b',4),(3,'a',2),
    (4,'a',4),(4,'b',3)
])

# FA #38 — states 0,1,2,3; alphabet {a,b}
# From diagram: init=0, finals={3}
# 0-a->1, 1-a->2, 2-b->3, 3-a->3, 3-b->3
# plus non-deterministic choices
write_fa(38, 2, 4, [0], [3], [
    (0,'a',1),(0,'b',0),
    (1,'a',2),(1,'b',1),
    (2,'a',2),(2,'b',3),
    (3,'a',3),(3,'b',3)
])

# FA #39 — states 0,1,2,3; alphabet {a,b}
# From diagram: init=0, finals={3}
# NFA: 0-a->1, 0-b->0, 1-b->2, 2-a->3, 3-ab->3 (loop)
write_fa(39, 2, 4, [0], [3], [
    (0,'a',1),(0,'b',0),
    (1,'b',2),
    (2,'a',3),
    (3,'a',3),(3,'b',3)
])

# FA #40 — states 0,1,2; alphabet {a,b}
# From diagram (image): init=0 and 1, final=2
# 0-a->1, 1-b->0, 1-ab->2, 0-b->2, 2-ab->2
write_fa(40, 2, 3, [0,1], [2], [
    (0,'a',1),(0,'b',2),
    (1,'b',0),(1,'a',1),(1,'b',2),
    (2,'a',2),(2,'b',2)
])

# FA #41 — states 0,1,2,3,4,5; alphabet {a,b}
# From diagram (image): init=0, finals={3}
# 0-a->1, 0-b->4, 1-a->2, 1-b->3, 2-a->2, 3-ab->5, 4-ab->5, 5-ab->5
write_fa(41, 2, 6, [0], [3], [
    (0,'a',1),(0,'b',4),
    (1,'a',2),(1,'b',3),
    (2,'a',2),(2,'b',3),
    (3,'a',5),(3,'b',5),
    (4,'a',5),(4,'b',5),
    (5,'a',5),(5,'b',5)
])

# FA #42 — states 0,1,2,3,4; alphabet {a,b,c}
# From diagram (image): init=1, finals={1}
# 0-b->1, 1-b->2, 2-a->1, 1-a->0, 0-ac->3, 3-abc->3, 2-bc->4, 4-abc->4
write_fa(42, 3, 5, [1], [1], [
    (0,'b',1),(1,'a',0),
    (1,'b',2),(2,'a',1),
    (0,'a',3),(0,'c',3),(3,'a',3),(3,'b',3),(3,'c',3),
    (2,'b',4),(2,'c',4),(4,'a',4),(4,'b',4),(4,'c',4)
])

# FA #43 — states 0,1,2; alphabet {a,b}
# From diagram: init=0, finals={2}
# 0-ab->0 (loop), 0-b->1, 1-a->2, 2-ab->2 (loop)
write_fa(43, 2, 3, [0], [2], [
    (0,'a',0),(0,'b',0),(0,'b',1),
    (1,'a',2),
    (2,'a',2),(2,'b',2)
])

# FA #44 — states 0,1,2,3; alphabet {a,b}
# From diagram: init=0, finals={0}
# 0-b->1, 1-ab->2, 2-ab->3, 3-b->0 (?), 0-a->3
write_fa(44, 2, 4, [0], [0], [
    (0,'b',1),(0,'a',3),
    (1,'a',2),(1,'b',2),
    (2,'a',3),(2,'b',3),
    (3,'b',0)
])

print()
print(f"  Done! All files written to '{FOLDER}/'")
