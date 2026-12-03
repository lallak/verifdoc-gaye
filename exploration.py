'''On teste ici la bibliothèque sortedcontainers (SortedList et SortedDict) pour vérifier qu'elle est bien installée et qu'on sait l'utiliser.'''

from sortedcontainers import SortedList, SortedDict

# Essai 1 : SortedList.add et bisect_left
sl = SortedList([5, 1, 3])
sl.add(2)
print("1.", sl, sl.bisect_left(3))
try:
    sl.append(4)          # surprise : une liste triée refuse qu'on ajoute à la fin car ça casserait l'ordre
except Exception as e:
    print("   append ->", type(e).__name__, e)

# Essai 2 : SortedList.irange (bornes incluses par défaut)
sl2 = SortedList(range(10))
print("2.", list(sl2.irange(2, 5)), list(sl2.irange(2, 5, inclusive=(False, False)))) #exclu les bornes si inclusive=(False, False)

# Essai 3 : SortedDict.peekitem
sd = SortedDict({"b": 2, "a": 1, "c": 3})
print("3.", sd.peekitem(0), sd.peekitem()) #indice 0 donne la plus petite clé, indice -1 (par défaut) donne la plus grande clé

# Vérifier qu'une fonction inventée n'existe pas
print("median existe ?", hasattr(SortedList, "median"))

try:
    SortedList([3, 1, 2], reverse=True)
except TypeError as e:
    print("reverse ->", e)