# =============================================================================
# main.py
# Entry point: the interactive menu that ties everything together.
# =============================================================================
#
# PROGRAM FLOW:
#
#   Outer loop: choose which automaton to study (by number).
#   Inner menu:
#     1. Display the FA
#     2. Analyze (deterministic? complete? standard?)
#     3. Standardize
#     4. Determinize & Complete → produces CDFA
#     5. Minimize CDFA → produces MCDFA
#     6. Recognize words (on CDFA or MCDFA)
#     7. Build complementary automaton (bonus)
#     0. Choose another automaton
#
#   The program enforces the project rules:
#     - You cannot determinize a DFA.
#     - You cannot complete a non-deterministic FA.
#     - You cannot minimize before determinizing.
#     - etc.
#
# =============================================================================

import os
from automaton  import read_automaton, display_automaton
from analysis   import full_analysis, is_deterministic, is_complete, is_standard
from operations import standardize, complete, determinize, minimize, display_composition
from recognition import recognition_loop, complementary, recognize_word


AUTOMATA_FOLDER = "automata"   # folder containing fa01.txt, fa02.txt, ...


# =============================================================================
# HELPER: print a section banner
# =============================================================================

def banner(text):
    print()
    print("=" * 62)
    print(f"  {text}")
    print("=" * 62)


# =============================================================================
# INNER MENU: operations on one automaton
# =============================================================================

def menu_automaton(fa):
    """
    Interactive menu for one loaded automaton.
    Tracks the current state of transformations:
        fa   = original FA (never modified)
        sfa  = standardized FA (or fa if already standard)
        cdfa = complete deterministic FA
        mfa  = minimal FA
    """
    sfa  = None   # standardized
    cdfa = None   # complete deterministic
    mfa  = None   # minimal

    while True:
        print()
        num_str = f"FA #{fa.number:02d}" if fa.number is not None else "FA"
        print(f"  --- {num_str} --- What do you want to do?")
        print("  1. Display the FA")
        print("  2. Analyze (deterministic / complete / standard)")
        print("  3. Standardize")
        print("  4. Determinize and complete → CDFA")
        print("  5. Minimize CDFA → MCDFA")
        print("  6. Word recognition")
        print("  7. [BONUS] Complementary automaton")
        print("  0. Choose another automaton")
        print()

        choice = input("  Your choice: ").strip()

        # ------------------------------------------------------------------
        if choice == '1':
            banner("DISPLAY")
            display_automaton(fa)
            if sfa and sfa is not fa:
                print("  (Standardized version:)")
                display_automaton(sfa, title="Standardized FA")
            if cdfa:
                print("  (Complete Deterministic FA:)")
                display_automaton(cdfa, title="CDFA")
                display_composition(cdfa, "CDFA state composition")
            if mfa:
                print("  (Minimal FA:)")
                display_automaton(mfa, title="Minimal FA")
                display_composition(mfa, "MCDFA state composition")

        # ------------------------------------------------------------------
        elif choice == '2':
            banner("ANALYSIS")
            full_analysis(fa)

        # ------------------------------------------------------------------
        elif choice == '3':
            banner("STANDARDIZATION")
            if is_standard(fa, verbose=False):
                print("  Already standard — nothing to do.")
            else:
                sfa = standardize(fa)
                display_automaton(sfa, title="Standardized FA")

        # ------------------------------------------------------------------
        elif choice == '4':
            banner("DETERMINIZATION & COMPLETION")

            # Use sfa if we have one, otherwise the original fa
            source = sfa if sfa else fa

            det = is_deterministic(source, verbose=False)
            comp = is_complete(source, verbose=False) if det else False

            if det and comp:
                print("  The FA is already a complete DFA — no determinization needed.")
                print("  (Determinizing an already-deterministic FA is an error.)")
                cdfa = source

            elif det and not comp:
                print("  FA is deterministic but not complete → completing only.")
                cdfa = complete(source)
                display_automaton(cdfa, title="CDFA")

            else:
                # NFA → determinize (which also completes)
                cdfa = determinize(source)
                display_automaton(cdfa, title="CDFA")
                display_composition(cdfa, "CDFA state composition")

        # ------------------------------------------------------------------
        elif choice == '5':
            banner("MINIMIZATION")
            if cdfa is None:
                print("  [ERROR] You must build the CDFA first (step 4).")
            else:
                mfa = minimize(cdfa)
                display_automaton(mfa, title="Minimal FA (MCDFA)")
                display_composition(mfa, "MCDFA state composition (groups from CDFA)")

        # ------------------------------------------------------------------
        elif choice == '6':
            banner("WORD RECOGNITION")
            # Use the best available automaton
            if mfa:
                print("  Using: Minimal FA (MCDFA)")
                target = mfa
            elif cdfa:
                print("  Using: Complete DFA (CDFA)")
                target = cdfa
            else:
                # Try using the original FA if it is a complete DFA
                det  = is_deterministic(fa, verbose=False)
                comp = is_complete(fa, verbose=False) if det else False
                if det and comp:
                    print("  Using: original FA (already a complete DFA)")
                    target = fa
                else:
                    print("  [ERROR] Word recognition requires a complete DFA.")
                    print("  Please run step 4 (determinize & complete) first.")
                    continue
            print()
            recognition_loop(target)

        # ------------------------------------------------------------------
        elif choice == '7':
            banner("COMPLEMENTARY AUTOMATON [BONUS]")
            if mfa:
                print("  Building complement of: Minimal FA (MCDFA)")
                source = mfa
            elif cdfa:
                print("  Building complement of: CDFA")
                source = cdfa
            else:
                det  = is_deterministic(fa, verbose=False)
                comp = is_complete(fa, verbose=False) if det else False
                if det and comp:
                    print("  Building complement of: original FA")
                    source = fa
                else:
                    print("  [ERROR] Need a complete DFA. Run step 4 first.")
                    continue

            comp_fa = complementary(source)
            display_automaton(comp_fa, title="Complementary FA")

            print("  Test words on the complementary automaton?")
            test = input("  (y/n): ").strip().lower()
            if test == 'y':
                recognition_loop(comp_fa)

        # ------------------------------------------------------------------
        elif choice == '0':
            break

        else:
            print("  Invalid choice.")


# =============================================================================
# OUTER LOOP: choose which automaton to load
# =============================================================================

def main():
    print()
    print("=" * 62)
    print("   FINITE AUTOMATA PROJECT — EFREI P2 INT 2025/2026")
    print("=" * 62)
    print(f"  Automata folder: '{AUTOMATA_FOLDER}/'")
    print()

    # List available automata files
    if os.path.isdir(AUTOMATA_FOLDER):
        files = sorted(f for f in os.listdir(AUTOMATA_FOLDER) if f.endswith('.txt'))
        if files:
            print("  Available automata:", ", ".join(f.replace('.txt','') for f in files))
        else:
            print("  (No .txt files found in the automata folder yet.)")
    else:
        print(f"  (Folder '{AUTOMATA_FOLDER}' not found — create it and add .txt files.)")
    print()

    while True:
        print("Which FA do you want to study?")
        print("(enter a number, e.g. 6 for FA #06 | 'q' to quit)")
        choice = input(">>> ").strip()

        if choice.lower() == 'q':
            print("\nGoodbye!\n")
            break

        try:
            number = int(choice)
        except ValueError:
            print("  Please enter a valid number.\n")
            continue

        filename = os.path.join(AUTOMATA_FOLDER, f"fa{number:02d}.txt")
        print(f"\n  Loading '{filename}'...")

        fa = read_automaton(filename, number=number)
        if fa is None:
            print("  Could not load automaton. Check the file exists and is well-formed.\n")
            continue

        print("  Loaded successfully.\n")
        display_automaton(fa)

        menu_automaton(fa)


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main()
