import os
import subprocess
import sys
historique = []
sauve_out = None
while True:
    if sauve_out is not None:
         sys.stdout.flush()
         os.dup2(sauve_out, 1)
         os.close(sauve_out)
         sauve_out = None
    ligne = input("opsh> ")
    mots = ligne.split()
    if not mots:
       continue
    historique.append(ligne)
    if mots [0] == "quit":
        break
    if ">" in mots or ">>" in mots:
        symbole = ">>" if ">>" in mots else ">"
        i = mots.index(symbole)
        if i == 0 or i + 1 >= len(mots):
            print("syntaxe : commande > fichier")
            continue
        fichier = mots[i + 1]
        mots = mots[:i] + mots[i + 2:]
        mode = os.O_WRONLY | os.O_CREAT
        mode |= os.O_APPEND if symbole == ">>" else os.O_TRUNC
        fd = os.open(fichier, mode, 0o644)
        sauve_out = os.dup(1)
        os.dup2(fd, 1)
        os.close(fd)
    alias = {"list": "ls", "show": "cat",
             "copy": "cp", "move": "mv",
             "del": "rm", "newdir": "mkdir",
             "newfile": "touch"}
    mots[0] = alias.get(mots[0], mots[0])
    if mots[-1] == "&":
        mots = mots[:-1]
        if not mots:
            continue
        try:
            p = subprocess.Popen(mots)
            print("[arrière-plan] pid", p.pid)
        except FileNotFoundError:
             print("commande introuvable")
        continue
    if "->" in mots:
        segments = [[]]
        for m in mots:
            if m == "->":
                segments.append([])
            else:
                segments[-1].append(m)
        if any(len(s) == 0 for s in segments):
            print("syntaxe : commande -> commande")
            continue
        procs = []
        entree = None
        try:
            for idx, s in enumerate(segments):
                s[0] = alias.get(s[0], s[0])
                dernier = idx == len(segments) - 1
                sortie = None if dernier else subprocess.PIPE
                p = subprocess.Popen(s, stdin=entree, stdout=sortie)
                if entree is not None:
                     entree.close()
                entree = p.stdout
                procs.append(p)
            for p in procs:
                p.wait()
        except FileNotFoundError:
            print("commande introuvable")
        continue
    if mots[0] == "go":
        try:
             os.chdir(mots[1])
        except (IndexError, OSError):
            print("dossier introuvable")
        continue
    if mots[0] == "path":
         print(os.getcwd())
         continue
    if mots[0] == "say":
        print(" ".join(mots[1:]))
        continue
    if mots[0] == "osinfo":
        print("Systèmes d'Exploitation -- UIR/ESIN")
        continue
    if mots[0] == "info":
         print("Commandes : go, path, say, list, show, copy, move, del, newdir, newfile, osinfo, quit")
         continue
    if mots[0] == "past":
         for i, c in enumerate(historique, 1):
             print(i, c)
         continue
    try:
        subprocess.run(mots)
    except FileNotFoundError:
         print("commande introuvable")














