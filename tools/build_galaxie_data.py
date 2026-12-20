"""Erzeugt die Daten für Wortgalaxie aus base.pkl (Wortliste, Aliase, Vektoren).

Herkunft der Vektoren: spaCy de_core_news_lg 3.8.0 (Explosion fastText-Vektoren, CC0).
Schritte davor (siehe Chat-Verlauf): Kandidaten nach Häufigkeit filtern, Lemmata
über spacy-lookups-data + spaCy-Lemmatizer, häufigere Form = Grundform.

Ausgabe in galaxie/data/:
  words.txt     ein Grundwort pro Zeile (Index = Zeilennummer)
  aliases.txt   "Form<TAB>Index" für gebeugte Formen
  vec.bin       Vektoren, 6 Bit pro Wert (4 Werte in 3 Bytes), pro Wort 300 Werte
  puzzles.json  {"dims":300,"targets":[...],"days":[[a,b,c],...]}
"""
import pickle, json, random, sys, numpy as np
src, out, targets_txt = sys.argv[1], sys.argv[2], sys.argv[3]
W, P, A, X = pickle.load(open(src, "rb"))
N, D = X.shape
# 6-Bit-Quantisierung je Wort (Skalierung egal, da Kosinus)
s = np.abs(X).max(1, keepdims=True) / 31
Q = np.clip(np.round(X / s), -31, 31).astype(np.int16) + 32          # 1..63
q = Q.reshape(-1, 4).astype(np.uint32)
packed = (q[:, 0] << 18) | (q[:, 1] << 12) | (q[:, 2] << 6) | q[:, 3]
b = np.stack([(packed >> 16) & 255, (packed >> 8) & 255, packed & 255], 1).astype(np.uint8)
open(f"{out}/vec.bin", "wb").write(b.tobytes())
open(f"{out}/words.txt", "w").write("\n".join(W))
open(f"{out}/aliases.txt", "w").write("\n".join(f"{a}\t{i}" for a, i in A.items()))
# Quantisierte Vektoren für Puzzle-Auswahl
Y = (Q - 32).astype(np.float32); Y /= np.linalg.norm(Y, axis=1, keepdims=True)
wi = {w: i for i, w in enumerate(W)}
T = [wi[w] for w in dict.fromkeys(open(targets_txt).read().split()) if w in wi]
rng = random.Random(2026)
days = []
while len(days) < 1500:
    pool = T[:]; rng.shuffle(pool)
    while len(pool) >= 3:
        a = pool.pop()
        pick = [a]
        for c in list(pool):
            if all(float(Y[c] @ Y[p]) < 0.2 for p in pick):
                pick.append(c); pool.remove(c)
                if len(pick) == 3: break
        if len(pick) == 3: days.append(pick)
json.dump({"dims": D, "count": N, "targets": T, "days": days[:1500]}, open(f"{out}/puzzles.json", "w"), separators=(",", ":"))
print("words", N, "aliases", len(A), "targets", len(T), "days", len(days), "vec bytes", b.size)
for d in days[:8]: print([W[i] for i in d])
