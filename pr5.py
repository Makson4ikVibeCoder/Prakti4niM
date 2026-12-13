# Практична робота 05. Дерева пошуку. Варіант 9
import heapq, hashlib, math
from collections import Counter
 
# ---------- 1. Бінарне дерево пошуку ----------
class Node:
    def __init__(self, key):
        self.key = key
        self.left = self.right = self.p = None
 
class BST:
    def __init__(self, arr=()):
        self.root = None
        for k in arr:
            self.insert(k)
 
    def inorder(self, x, out):                    # Inorder-Tree-Walk
        if x is not None:
            self.inorder(x.left, out)
            out.append(x.key)
            self.inorder(x.right, out)
        return out
 
    def search(self, x, k):                       # Tree-Search (рекурсивний)
        if x is None or k == x.key:
            return x
        return self.search(x.left, k) if k < x.key else self.search(x.right, k)
 
    def iter_search(self, x, k):                  # Iterative-Tree-Search
        while x is not None and k != x.key:
            x = x.left if k < x.key else x.right
        return x
 
    def minimum(self, x):
        while x.left is not None:
            x = x.left
        return x
 
    def maximum(self, x):
        while x.right is not None:
            x = x.right
        return x
 
    def successor(self, x):
        if x.right is not None:
            return self.minimum(x.right)
        y = x.p
        while y is not None and x is y.right:
            x, y = y, y.p
        return y
 
    def predecessor(self, x):
        if x.left is not None:
            return self.maximum(x.left)
        y = x.p
        while y is not None and x is y.left:
            x, y = y, y.p
        return y
 
    def insert(self, k):                          # Tree-Insert
        z = Node(k)
        y, x = None, self.root
        while x is not None:
            y = x
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is None:
            self.root = z
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
 
    def transplant(self, u, v):
        if u.p is None:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        if v is not None:
            v.p = u.p
 
    def delete(self, z):                          # Tree-Delete
        if z.left is None:
            self.transplant(z, z.right)
        elif z.right is None:
            self.transplant(z, z.left)
        else:
            y = self.minimum(z.right)
            if y.p is not z:
                self.transplant(y, y.right)
                y.right = z.right
                y.right.p = y
            self.transplant(z, y)
            y.left = z.left
            y.left.p = y
 
# ---------- 2. Червоно-чорне дерево ----------
RED, BLACK = 0, 1
 
class RBNode:
    def __init__(self, key=None, color=BLACK):
        self.key, self.color = key, color
        self.left = self.right = self.p = None
 
class RBTree:
    def __init__(self):
        self.nil = RBNode()
        self.root = self.nil
 
    def left_rotate(self, x):
        y = x.right
        x.right = y.left
        if y.left is not self.nil:
            y.left.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.left:
            x.p.left = y
        else:
            x.p.right = y
        y.left = x
        x.p = y
 
    def right_rotate(self, x):
        y = x.left
        x.left = y.right
        if y.right is not self.nil:
            y.right.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.right:
            x.p.right = y
        else:
            x.p.left = y
        y.right = x
        x.p = y
 
    def insert(self, key):                        # RB-Insert
        z = RBNode(key, RED)
        y, x = self.nil, self.root
        while x is not self.nil:
            y = x
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is self.nil:
            self.root = z
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
        z.left = z.right = self.nil
        z.color = RED
        self.insert_fixup(z)
 
    def insert_fixup(self, z):
        while z.p.color == RED:
            if z.p is z.p.p.left:
                y = z.p.p.right
                if y.color == RED:                # випадок 1
                    z.p.color = y.color = BLACK
                    z.p.p.color = RED
                    z = z.p.p
                else:
                    if z is z.p.right:            # випадок 2
                        z = z.p
                        self.left_rotate(z)
                    z.p.color = BLACK             # випадок 3
                    z.p.p.color = RED
                    self.right_rotate(z.p.p)
            else:
                y = z.p.p.left
                if y.color == RED:
                    z.p.color = y.color = BLACK
                    z.p.p.color = RED
                    z = z.p.p
                else:
                    if z is z.p.left:
                        z = z.p
                        self.right_rotate(z)
                    z.p.color = BLACK
                    z.p.p.color = RED
                    self.left_rotate(z.p.p)
        self.root.color = BLACK
 
    def transplant(self, u, v):                   # RB-Transplant
        if u.p is self.nil:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        v.p = u.p
 
    def minimum(self, x):
        while x.left is not self.nil:
            x = x.left
        return x
 
    def search(self, k):
        x = self.root
        while x is not self.nil and k != x.key:
            x = x.left if k < x.key else x.right
        return x
 
    def delete(self, z):                          # RB-Delete
        y = z
        y_orig = y.color
        if z.left is self.nil:
            x = z.right
            self.transplant(z, z.right)
        elif z.right is self.nil:
            x = z.left
            self.transplant(z, z.left)
        else:
            y = self.minimum(z.right)
            y_orig = y.color
            x = y.right
            if y.p is z:
                x.p = y
            else:
                self.transplant(y, y.right)
                y.right = z.right
                y.right.p = y
            self.transplant(z, y)
            y.left = z.left
            y.left.p = y
            y.color = z.color
        if y_orig == BLACK:
            self.delete_fixup(x)
 
    def delete_fixup(self, x):                    # RB-Delete-Fixup
        while x is not self.root and x.color == BLACK:
            if x is x.p.left:
                w = x.p.right
                if w.color == RED:
                    w.color = BLACK
                    x.p.color = RED
                    self.left_rotate(x.p)
                    w = x.p.right
                if w.left.color == BLACK and w.right.color == BLACK:
                    w.color = RED
                    x = x.p
                else:
                    if w.right.color == BLACK:
                        w.left.color = BLACK
                        w.color = RED
                        self.right_rotate(w)
                        w = x.p.right
                    w.color = x.p.color
                    x.p.color = BLACK
                    w.right.color = BLACK
                    self.left_rotate(x.p)
                    x = self.root
            else:
                w = x.p.left
                if w.color == RED:
                    w.color = BLACK
                    x.p.color = RED
                    self.right_rotate(x.p)
                    w = x.p.left
                if w.right.color == BLACK and w.left.color == BLACK:
                    w.color = RED
                    x = x.p
                else:
                    if w.left.color == BLACK:
                        w.right.color = BLACK
                        w.color = RED
                        self.left_rotate(w)
                        w = x.p.left
                    w.color = x.p.color
                    x.p.color = BLACK
                    w.left.color = BLACK
                    self.right_rotate(x.p)
                    x = self.root
        x.color = BLACK
 
    def inorder(self, x, out):
        if x is not self.nil:
            self.inorder(x.left, out)
            out.append(f"{x.key}{'R' if x.color == RED else 'B'}")
            self.inorder(x.right, out)
        return out
 
    def black_height(self, x):
        if x is self.nil:
            return 1
        l, r = self.black_height(x.left), self.black_height(x.right)
        assert l == r, "порушено властивість чорної висоти"
        if x.color == RED:
            assert x.left.color == BLACK and x.right.color == BLACK
        return l + (x.color == BLACK)
 
    def height(self, x):
        return 0 if x is self.nil else 1 + max(self.height(x.left), self.height(x.right))
 
# ---------- 3. Стиснення Хаффмана ----------
class HNode:
    def __init__(self, ch, freq, left=None, right=None):
        self.ch, self.freq, self.left, self.right = ch, freq, left, right
    def __lt__(self, o):
        return self.freq < o.freq
 
def huffman(text):
    freq = Counter(text)
    q = [HNode(c, f) for c, f in freq.items()]
    heapq.heapify(q)
    while len(q) > 1:
        a, b = heapq.heappop(q), heapq.heappop(q)
        heapq.heappush(q, HNode(None, a.freq + b.freq, a, b))
    codes = {}
    def walk(n, code):
        if n.ch is not None:
            codes[n.ch] = code or "0"
        else:
            walk(n.left, code + "0")
            walk(n.right, code + "1")
    walk(q[0], "")
    return freq, codes
 
# ---------- 4. Префіксне дерево ----------
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
 
class Trie:
    def __init__(self):
        self.root = TrieNode()
    def insert(self, word):
        n = self.root
        for ch in word:
            n = n.children.setdefault(ch, TrieNode())
        n.is_end = True
    def find(self, prefix):
        n = self.root
        for ch in prefix:
            if ch not in n.children:
                return None
            n = n.children[ch]
        return n
    def contains(self, word):
        n = self.find(word)
        return n is not None and n.is_end
    def collect(self, n, prefix, out):
        if n.is_end:
            out.append(prefix)
        for ch in sorted(n.children):
            self.collect(n.children[ch], prefix + ch, out)
        return out
    def autocomplete(self, prefix):
        n = self.find(prefix)
        return [] if n is None else self.collect(n, prefix, [])
 
# ---------- 5. 2D-дерево ----------
class KDNode:
    def __init__(self, point, name, axis):
        self.point, self.name, self.axis = point, name, axis
        self.left = self.right = None
 
class KDTree:
    def __init__(self, items):
        self.root = self.build(items, 0)
    def build(self, items, depth):
        if not items:
            return None
        axis = depth % 2
        items = sorted(items, key=lambda it: it[1][axis])
        m = len(items) // 2
        n = KDNode(items[m][1], items[m][0], axis)
        n.left = self.build(items[:m], depth + 1)
        n.right = self.build(items[m + 1:], depth + 1)
        return n
    @staticmethod
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    def nearest(self, target):
        best = [None, float("inf")]
        visited = [0]
        def rec(n):
            if n is None:
                return
            visited[0] += 1
            d = self.d2(n.point, target)
            if d < best[1]:
                best[0], best[1] = n, d
            diff = target[n.axis] - n.point[n.axis]
            near, far = (n.left, n.right) if diff < 0 else (n.right, n.left)
            rec(near)
            if diff * diff < best[1]:             # гілку far можливо містить ближчу точку
                rec(far)
        rec(self.root)
        return best[0], math.sqrt(best[1]), visited[0]
 
# ---------- 6. Дерево Меркла ----------
def h(data):
    return hashlib.sha256(data.encode()).hexdigest()
 
def merkle_levels(txs):
    level = [h(t) for t in txs]                   # листки: хеші транзакцій
    levels = [level]
    while len(level) > 1:
        if len(level) % 2:                        # непарна кількість: дублюємо останній
            level = level + [level[-1]]
        level = [h(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels
 
def merkle_proof(txs, idx):
    level = [h(t) for t in txs]
    proof = []
    while len(level) > 1:
        if len(level) % 2:
            level = level + [level[-1]]
        sib = idx ^ 1
        proof.append((level[sib], sib < idx))     # (хеш сусіда, чи сусід зліва)
        level = [h(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        idx //= 2
    return proof
 
def merkle_verify(tx, proof, root):
    cur = h(tx)
    for sib, left in proof:
        cur = h(sib + cur) if left else h(cur + sib)
    return cur == root
 
# ====================== ДЕМОНСТРАЦІЯ ======================
if __name__ == "__main__":
    print("=== 1. Бінарне дерево пошуку ===")
    arr = [15, 6, 18, 3, 7, 17, 20, 2, 4, 13, 9]
    t = BST(arr)
    print("Вхідний масив:", arr)
    print("Центрований обхід:", t.inorder(t.root, []))
    print("Tree-Search(13):", t.search(t.root, 13).key, "| Iterative(13):", t.iter_search(t.root, 13).key)
    print("Tree-Search(99):", t.search(t.root, 99))
    print("Мінімум:", t.minimum(t.root).key, "Максимум:", t.maximum(t.root).key)
    x = t.search(t.root, 13)
    print("Наступний за 13:", t.successor(x).key, "Попередній для 13:", t.predecessor(x).key)
    t.insert(14)
    print("Після вставки 14:", t.inorder(t.root, []))
    for k in (3, 15, 18):
        t.delete(t.search(t.root, k))
        print(f"Після видалення {k}:", t.inorder(t.root, []), "| корінь:", t.root.key)
 
    print("\n=== 2. Червоно-чорне дерево ===")
    rb = RBTree()
    keys = [41, 38, 31, 12, 19, 8, 50, 45, 60, 55, 70, 5, 1]
    for k in keys:
        rb.insert(k)
        rb.black_height(rb.root)
    print("Вставка:", keys)
    print("Обхід (R/B - колір):", rb.inorder(rb.root, []))
    print("Корінь:", rb.root.key, rb.root.color == BLACK and "(чорний)", "| висота:", rb.height(rb.root),
          "| чорна висота:", rb.black_height(rb.root))
    for k in (8, 12, 41, 1):
        rb.delete(rb.search(k))
        rb.black_height(rb.root)
        print(f"Видалено {k}:", rb.inorder(rb.root, []), "| висота:", rb.height(rb.root))
    seq = RBTree()
    for k in range(1, 1025):
        seq.insert(k)
    print("1024 впорядкованих ключі: висота =", seq.height(seq.root), "(оцінка 2*log2(n+1) =", round(2 * math.log2(1025)), ")")
 
    print("\n=== 3. Стиснення Хаффмана ===")
    text = "Нігуренко Максим студент групи 1П23 вивчає структури даних"
    freq, codes = huffman(text)
    for c, code in sorted(codes.items(), key=lambda kv: (len(kv[1]), kv[0])):
        print(f"  '{c}' частота={freq[c]:2d} код={code}")
    bits = "".join(codes[c] for c in text)
    orig = len(text) * 8
    print(f"Початковий розмір: {len(text)}x8 = {orig} біт")
    print(f"Стиснений розмір: {len(bits)} біт")
    print(f"Коефіцієнт стиснення: {len(bits) / orig:.3f}")
    inv = {v: k for k, v in codes.items()}
    dec, cur = [], ""
    for b in bits:
        cur += b
        if cur in inv:
            dec.append(inv[cur]); cur = ""
    print("Декодування співпадає з початковим текстом:", "".join(dec) == text)
 
    print("\n=== 4. Префіксне дерево (автодоповнення) ===")
    words = ["apple", "app", "application", "apply", "apt", "banana", "band", "bandana", "bank", "can",
             "candle", "candy", "cane", "care", "card", "cart", "dog", "dot", "double", "down", "data",
             "database", "datum", "tree", "trie", "trip", "true", "try", "graph", "grape", "grass"]
    tr = Trie()
    for w in words:
        tr.insert(w)
    for pref in ("app", "ban", "ca", "da", "tr", "gra", "xyz"):
        print(f"  '{pref}' ->", tr.autocomplete(pref) or "немає варіантів")
    print("  contains('app') =", tr.contains("app"), "| contains('ap') =", tr.contains("ap"))
 
    print("\n=== 5. 2D-дерево (найближче місто) ===")
    cities = [("Київ", (50.45, 30.52)), ("Харків", (49.99, 36.23)), ("Одеса", (46.48, 30.73)),
              ("Дніпро", (48.46, 35.05)), ("Львів", (49.84, 24.03)), ("Запоріжжя", (47.84, 35.14)),
              ("Вінниця", (49.23, 28.47)), ("Полтава", (49.59, 34.55)), ("Черкаси", (49.44, 32.06)),
              ("Чернігів", (51.49, 31.29)), ("Житомир", (50.25, 28.66)), ("Суми", (50.91, 34.80)),
              ("Миколаїв", (46.97, 32.00)), ("Херсон", (46.64, 32.62)), ("Луцьк", (50.75, 25.33))]
    kd = KDTree(cities)
    for name, pt in (("Кременчук", (49.07, 33.42)), ("Умань", (48.75, 30.22)), ("Ужгород", (48.62, 22.29))):
        n, d, v = kd.nearest(pt)
        print(f"  {name} {pt}: найближче {n.name} {n.point}, відстань {d:.2f} град., відвідано вузлів {v} з {len(cities)}")
    best = min(cities, key=lambda c: KDTree.d2(c[1], (49.07, 33.42)))
    print("  Перевірка повним перебором для Кременчука:", best[0])
 
    print("\n=== 6. Дерево Меркла ===")
    txs = ["Alice->Bob:5", "Bob->Carol:2", "Carol->Dave:1", "Dave->Eve:7", "Eve->Alice:3"]
    lv = merkle_levels(txs)
    for i, l in enumerate(lv):
        print(f"  Рівень {i} ({'листки' if i == 0 else 'корінь' if i == len(lv) - 1 else 'внутрішні'}):",
              [x[:8] for x in l])
    root = lv[-1][0]
    print("  Merkle root:", root)
    pr = merkle_proof(txs, 2)
    print("  Доказ для транзакції 2 містить", len(pr), "хешів (log2 n), перевірка:", merkle_verify(txs[2], pr, root))
    print("  Підроблена транзакція:", merkle_verify("Carol->Dave:100", pr, root))
    txs2 = txs[:]; txs2[3] = "Dave->Eve:8"
    print("  Після зміни однієї транзакції корінь змінився:", merkle_levels(txs2)[-1][0] != root)
