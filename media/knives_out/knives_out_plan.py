"""Edit decisions for build_knives_out.py: takes, wording, layout/gameplay map and headlines. Times are source seconds."""
CLIPS = list(range(1, 17))
TAKE = {15: [1], 16: [1]}          # keep the second take of clips 15 and 16
START = {}
# eyes drop to the stop button as the last word finishes: end right after the word and hold the last good frame
END = {3: 3.333, 5: 4.10, 6: 3.167, 7: 4.767, 9: 2.467, 11: 3.733, 12: 3.133, 13: 6.567, 15: 9.167, 16: 4.567}
FREEZE = {3: 3.267, 7: 4.667, 9: 2.40, 11: 3.667, 12: 3.067, 13: 6.50, 15: 9.10, 16: 4.467}
HOLD_IN = {2: 0.30, 9: 0.267}      # lids still down on the button: show this frame until then
FIX = {}

WORDS = {                          # clip: "word@source_seconds ..." (hand-checked wording)
    1: "Waise@0.43 yahan@0.83 pe@1.07 na,@1.25 hum@1.33 sabhi@1.49 apne@1.73 dimaagh@1.97 mein@2.27 James@2.43 Bond@2.79 hain.@2.99",
    2: "To@0.05 chalein@0.18 phir@0.50 hum@0.66 apni@0.82 un@1.08 skills@1.26 ko@1.58 test@1.70 kar@2.12 lete@2.30 hain.@2.48",
    3: "I@0.04 made@0.24 a@0.36 full@0.56 murder@0.70 mystery@1.04 game@1.38 inspired@1.60 by@2.04 the@2.36 Knives@2.52 Out@2.78 movie.@2.98",
    4: "Aath@3.03 suspects,@3.51 jin@4.05 mein@4.25 se@4.37 ek@4.49 jhoota@4.63 hai.@4.95 Ab@5.29 sawaal@5.41 yeh@5.83 hai@5.93 "
       "ke@6.05 aap@6.17 pakad@6.33 paayenge@6.61 usko?@6.89",
    5: "Sabse@0.05 pehle@0.52 aapko@0.78 aayega@1.06 interrogation@1.32 ka@2.16 invitation,@2.30 jisko@2.88 karna@3.18 hai@3.46 "
       "aapne@3.54 accept.@3.78",
    15: "Aakhir@5.88 mein@6.40 family@6.52 ko@6.94 gather@7.08 karke@7.36 aapne@7.76 name@8.08 karna@8.40 hai@8.60 murderer@8.74 ko.@9.05",
    16: "If@2.50 you@2.64 want@2.82 to@2.98 test@3.16 it@3.32 out,@3.46 the@3.74 link@3.80 is@3.92 in@4.16 the@4.30 bio.@4.42",
    6: "Poori@0.09 estate@0.36 aapne@0.68 ghoomni@0.98 hai,@1.34 jismein@1.48 3@1.84 floors@2.10 aur@2.46 20@2.60 kamre.@2.82",
    7: "Open@0.11 the@0.52 drawers,@0.84 read@1.22 the@1.58 letters@1.70 aur@2.28 aap@2.52 zoom@3.16 in@3.38 aur@3.56 "
       "out@3.76 bhi@4.02 kar@4.34 sakte@4.55 hain.@4.70",
    11: "Family@0.04 member@0.30 se@0.72 baat@0.84 karke@1.16 aapne@1.38 judge@1.62 karni@1.88 hai@2.22 any@2.46 "
        "suspicious@2.66 activity.@3.20",
    8: "Poore@0.15 ghar@0.43 mein@0.61 chhupe@0.73 hain@0.99 clues@1.17 jo@1.47 aapke@1.59 kareeb@1.87 jaane@2.23 se@2.49 "
       "chamakne@2.61 lagenge.@3.07",
    9: "Jo@0.06 darwaze@0.28 band@0.74 hain@1.00 unki@1.12 chaabi@1.34 bhi@1.70 aapne@1.80 dhoondni@2.10 hai.@2.36",
    10: "Aur@0.05 har@0.22 evidence@0.40 ki@0.74 details@0.96 jaayengi@1.28 aapki@1.72 notebook@2.02 mein.@2.36",
    12: "Suspect@0.78 ko@1.26 evidence@1.40 dikha@1.76 ke@2.06 aapne@2.20 jhoot@2.40 bhi@2.68 pakadna@2.80 hai.@3.00",
    13: "Aapke@1.00 paas@1.38 ek@1.62 poora@1.68 board@1.96 bhi@2.20 hai@2.30 jispe@2.44 aap@2.78 clues@2.98 laga@3.30 sakte@3.62 "
        "hain@3.96 aur@4.12 red@4.28 string@4.60 se@4.90 un@5.00 sab@5.14 ko@5.30 aapas@5.40 mein@5.65 tie@5.90 kar@6.10 sakte@6.26 hain.@6.45",
    14: "Jo@0.50 sealed@0.72 will@1.12 hai@1.38 usko@1.66 bhi@1.98 aapne@2.10 go@2.34 through@2.52 karna@2.72 hai.@2.86",
}

PLAN = {                           # clip: [(from, "face") | (from, "split"|"game", gameplay_no, g_from, g_to, crop_y)]
    3: [(None, "split", 1, 3.55, 9.0, 0.43)],                                            # act title, the mansion driveway
    4: [(None, "split", 4, 4.08, 5.38, 0.36), (4.49, "game", 3, 4.85, 6.0, 0.5), (5.29, "face")],  # family tree, interrogation
    5: [(None, "face"), (1.06, "game", 1, 0.0, 3.34, 0.5)],                              # the sealed invitation letter
    6: [(None, "split", 2, 0.0, 3.4, 0.5)],                                              # hall, staircase, landing
    7: [(None, "game", 2, 4.74, 5.2, 0.5), (1.22, "split", 4, 5.35, 6.7, 0.45), (2.28, "game", 2, 5.2, 7.4, 0.5)],
    8: [(None, "face"), (1.47, "game", 2, 3.45, 4.95, 0.5)],                             # corridor, study with the glint
    9: [(None, "split", 2, 7.45, 8.7, 0.80)],                                            # locked storage room
    10: [(None, "game", 3, 0.0, 2.75, 0.5)],                                             # notebook, evidence folder
    11: [(None, "split", 4, 2.35, 3.9, 0.45), (2.46, "split", 4, 0.0, 1.7, 0.45)],         # talk, then watch for suspicious behaviour
    12: [(None, "game", 3, 5.2, 8.4, 0.55)],                                             # show evidence, contradiction
    13: [(None, "face"), (1.62, "game", 5, 1.4, 3.45, 0.5), (4.12, "split", 5, 3.45, 5.0, 0.42), (5.40, "game", 5, 5.0, 6.9, 0.5)],
    14: [(None, "split", 5, 7.15, 9.6, 0.42)],                                            # Harlan's sealed will
    15: [(None, "split", 6, 3.75, 5.05, 0.5), (7.90, "game", 6, 1.25, 2.3, 0.5)],          # drawing room, pick the suspect
    16: [(None, "split", 6, 5.18, 7.45, 0.28)],                                            # case closed
}

HEADS = [                          # (clip, from or None, [(text, colour name)], size)
    (1, None, [("Everyone’s a ", "cream"), ("Bond.", "gold")], 96),
    (2, None, [("Prove ", "cream"), ("It.", "red")], 120),
    (3, None, [("A ", "cream"), ("Knives Out", "gold"), (" Game", "cream")], 92),
    (4, None, [("8 ", "gold"), ("Suspects", "cream")], 104), (4, 4.49, [("One ", "red"), (" Liar", "cream")], 112),
    (4, 5.29, [("Can You ", "cream"), ("Catch", "red"), (" Them?", "cream")], 90),
    (5, None, [("The ", "cream"), ("Invitation", "gold")], 100),
    (6, None, [("3 Floors, ", "cream"), ("20 Rooms", "gold")], 96),
    (7, None, [("Open ", "cream"), ("Every Drawer", "ochre")], 92), (7, 1.22, [("Read ", "cream"), ("the Letters", "sage")], 96),
    (7, 2.28, [("Look ", "cream"), ("Closer", "blue")], 104),
    (8, None, [("Clues ", "sage"), ("that Glow", "cream")], 100),
    (9, None, [("Find the ", "cream"), ("Key", "gold")], 104),
    (10, None, [("Your ", "cream"), ("Notebook", "ochre")], 104),
    (11, None, [("Trust ", "cream"), ("No One", "red")], 108),
    (12, None, [("Catch the ", "cream"), ("Lie", "red")], 108),
    (13, None, [("The ", "cream"), ("Evidence Board", "sage")], 90), (13, 4.12, [("Red ", "red"), ("Strings", "cream")], 108),
    (14, None, [("The ", "cream"), ("Sealed Will", "gold")], 100),
    (15, None, [("Gather ", "cream"), ("the Family", "gold")], 96), (15, 7.90, [("Name the ", "cream"), ("Killer", "red")], 104),
    (16, None, [("Play It: ", "cream"), ("Link in Bio", "gold")], 92),
]
