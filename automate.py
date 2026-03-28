# =============================================================================
# AUTOMATES FINIS - Structure de données et lecture de fichier
# EFREI P2 INT 2025/2026
# =============================================================================

# =============================================================================
# CLASSE AUTOMATE
# =============================================================================

class Automate:
    """
    Représente un automate fini (déterministe ou non, complet ou non).

    Attributs :
        numero      : numéro de l'automate (ex: 6 pour FA #06)
        nb_symboles : taille de l'alphabet (ex: 2 → alphabet = ['a','b'])
        alphabet    : liste des symboles (ex: ['a','b'])
        nb_etats    : nombre d'états (ex: 4 → états 0,1,2,3)
        etats_init  : liste des états initiaux (ex: [0])
        etats_fin   : liste des états finaux (ex: [3, 4])
        transitions : dictionnaire {(état_source, symbole) : [liste d'états cibles]}
                      Pour une ε-transition, le symbole est '*'
    """

    def __init__(self):
        self.numero      = None
        self.nb_symboles = 0
        self.alphabet    = []
        self.nb_etats    = 0
        self.etats_init  = []
        self.etats_fin   = []
        self.transitions = {}  # clé: (état, symbole) → valeur: [état, état, ...]

    # ------------------------------------------------------------------
    # Méthode utilitaire : ajouter une transition
    # ------------------------------------------------------------------
    def ajouter_transition(self, source, symbole, cible):
        """
        Ajoute la transition (source --symbole--> cible) dans le dictionnaire.
        Si la clé existe déjà, on AJOUTE la cible à la liste (non-déterminisme).
        """
        cle = (source, symbole)
        if cle not in self.transitions:
            self.transitions[cle] = []
        if cible not in self.transitions[cle]:   # évite les doublons
            self.transitions[cle].append(cible)

    # ------------------------------------------------------------------
    # Méthode utilitaire : obtenir les cibles d'une transition
    # ------------------------------------------------------------------
    def get_cibles(self, source, symbole):
        """
        Retourne la liste des états accessibles depuis 'source' en lisant 'symbole'.
        Retourne [] si aucune transition n'existe.
        """
        return self.transitions.get((source, symbole), [])


# =============================================================================
# LECTURE D'UN AUTOMATE DEPUIS UN FICHIER .TXT
# =============================================================================

def lire_automate(nom_fichier, numero=None):
    """
    Lit un automate depuis un fichier .txt et retourne un objet Automate.

    Format attendu du fichier :
        Ligne 1 : nombre de symboles dans l'alphabet
        Ligne 2 : nombre d'états
        Ligne 3 : nombre d'états initiaux  suivi de leurs numéros
        Ligne 4 : nombre d'états finaux    suivi de leurs numéros
        Ligne 5 : nombre de transitions
        Lignes suivantes : une transition par ligne, format "0a1" ou "0*1" (epsilon)

    Exemple de fichier :
        2
        5
        1 0
        1 4
        6
        0a0
        0b0
        0a1
        1b2
        2a3
        3a4
    """
    automate = Automate()
    automate.numero = numero

    try:
        with open(nom_fichier, 'r', encoding='utf-8') as f:

            # --- Ligne 1 : nombre de symboles ---
            automate.nb_symboles = int(f.readline().strip())

            # L'alphabet est toujours a, b, c, ... selon le nb de symboles
            # SAUF pour les automates avec ε-transitions : on gère '*' séparément
            automate.alphabet = [chr(ord('a') + i) for i in range(automate.nb_symboles)]

            # --- Ligne 2 : nombre d'états ---
            automate.nb_etats = int(f.readline().strip())

            # --- Ligne 3 : états initiaux ---
            ligne = f.readline().strip().split()
            nb_init = int(ligne[0])
            automate.etats_init = [int(ligne[i+1]) for i in range(nb_init)]

            # --- Ligne 4 : états finaux ---
            ligne = f.readline().strip().split()
            nb_fin = int(ligne[0])
            automate.etats_fin = [int(ligne[i+1]) for i in range(nb_fin)]

            # --- Ligne 5 : nombre de transitions ---
            nb_transitions = int(f.readline().strip())

            # --- Lignes suivantes : transitions ---
            for _ in range(nb_transitions):
                ligne = f.readline().strip()
                if not ligne:
                    continue

                # Format : "0a1" → source=0, symbole='a', cible=1
                # Format : "0*1" → source=0, symbole='*' (epsilon), cible=1
                # Attention : les numéros d'états peuvent avoir plusieurs chiffres
                # ex: "12a3" → source=12, symbole='a', cible=3
                # On cherche le symbole (lettre ou '*') dans la chaîne
                symbole_index = None
                for i, c in enumerate(ligne):
                    if c.isalpha() or c == '*':
                        symbole_index = i
                        break

                if symbole_index is None:
                    print(f"⚠️  Transition illisible : '{ligne}' — ignorée")
                    continue

                source  = int(ligne[:symbole_index])
                symbole = ligne[symbole_index]
                cible   = int(ligne[symbole_index + 1:])

                automate.ajouter_transition(source, symbole, cible)

    except FileNotFoundError:
        print(f"❌ Fichier introuvable : {nom_fichier}")
        return None
    except Exception as e:
        print(f"❌ Erreur lors de la lecture de {nom_fichier} : {e}")
        return None

    return automate


# =============================================================================
# AFFICHAGE D'UN AUTOMATE EN TABLEAU DE TRANSITIONS
# =============================================================================

def afficher_automate(automate):
    """
    Affiche l'automate sous forme de tableau de transitions.

    Exemple de rendu :
        ============================================================
        Automate FA #06  |  Alphabet : {a, b}  |  5 états
        ============================================================
        États initiaux  : 0
        États finaux    : 3, 4
        ------------------------------------------------------------
              |   a       |   b
        ------+-----------+-----------
         --> 0|  0, 1     |  0
             1|  --       |  2
             2|  3        |  --
          <- 3|  3        |  --
          <- 4|  --       |  --
        ------------------------------------------------------------
    """
    if automate is None:
        print("❌ Automate invalide.")
        return

    # --- En-tête ---
    num = f"FA #{automate.numero:02d}" if automate.numero is not None else "FA"
    print("=" * 60)
    print(f"  Automate {num}  |  Alphabet : {{{', '.join(automate.alphabet)}}}  |  {automate.nb_etats} état(s)")
    print("=" * 60)

    # Liste des symboles à afficher (alphabet + epsilon si présent)
    symboles_affichage = list(automate.alphabet)
    # Détecte si des ε-transitions existent
    a_epsilon = any(s == '*' for (_, s) in automate.transitions.keys())
    if a_epsilon:
        symboles_affichage.append('*')

    print(f"  États initiaux  : {', '.join(str(e) for e in automate.etats_init)}")
    print(f"  États finaux    : {', '.join(str(e) for e in automate.etats_fin)}")
    print("-" * 60)

    # --- Calcul de la largeur des colonnes pour l'alignement ---
    LARGEUR_COL = 10  # largeur minimale de chaque colonne

    # En-tête du tableau
    entete_etat = "       "   # espace pour la colonne "état"
    ligne_entete = entete_etat
    for s in symboles_affichage:
        label = f"  {s}  "
        ligne_entete += f"| {label:^{LARGEUR_COL}}"
    print(ligne_entete)

    separateur = "-" * 7
    for _ in symboles_affichage:
        separateur += "+" + "-" * (LARGEUR_COL + 2)
    print(separateur)

    # --- Lignes du tableau (une par état) ---
    for etat in range(automate.nb_etats):
        # Marqueur : "->" pour initial, "<-" pour final, "<=>" pour les deux
        est_init = etat in automate.etats_init
        est_fin  = etat in automate.etats_fin

        if est_init and est_fin:
            marqueur = "<=>"
        elif est_init:
            marqueur = "-->"
        elif est_fin:
            marqueur = "<--"
        else:
            marqueur = "   "

        ligne = f" {marqueur} {etat:<3}"

        for s in symboles_affichage:
            cibles = automate.get_cibles(etat, s)
            if cibles:
                contenu = ", ".join(str(c) for c in sorted(cibles))
            else:
                contenu = "--"
            ligne += f"| {contenu:^{LARGEUR_COL}}"

        print(ligne)

    print("-" * 60)
    print()


# =============================================================================
# PROGRAMME PRINCIPAL - BOUCLE DE SÉLECTION DES AUTOMATES
# =============================================================================

def programme_principal():
    """
    Boucle principale : l'utilisateur choisit un numéro d'automate,
    le programme lit le fichier correspondant et l'affiche.
    """
    print("=" * 60)
    print("   PROGRAMME AUTOMATES FINIS — EFREI P2 INT 2025/2026")
    print("=" * 60)

    while True:
        print("\nQuel automate voulez-vous étudier ?")
        print("(entrez le numéro, ex: 6 pour FA #06 | 'q' pour quitter)")
        choix = input(">>> ").strip()

        if choix.lower() == 'q':
            print("Au revoir !")
            break

        try:
            numero = int(choix)
        except ValueError:
            print("⚠️  Veuillez entrer un numéro valide.")
            continue

        # Le fichier est nommé "fa06.txt", "fa31.txt", etc.
        nom_fichier = f"fa{numero:02d}.txt"
        print(f"\n📂 Lecture du fichier '{nom_fichier}'...")

        automate = lire_automate(nom_fichier, numero=numero)

        if automate:
            afficher_automate(automate)
            # TODO : ici on appellera les autres fonctions (tests, déterminisation, etc.)


# =============================================================================
# POINT D'ENTRÉE
# =============================================================================

if __name__ == "__main__":
    programme_principal()
