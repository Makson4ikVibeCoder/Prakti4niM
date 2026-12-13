# Практична робота 06. Графи. Мінімальні кістякові дерева. Варіант 9 (граф №3)
import heapq
from collections import deque
 
V = list(range(8))
E = [(0, 1, 5), (0, 6, 11), (1, 2, 7), (1, 7, 6), (1, 6, 3), (1, 5, 5), (2, 3, -8),
     (2, 5, -1), (3, 5, 9), (3, 4, 10), (4, 5, 1), (5, 6, 2), (6, 7, 9)]
n = len(V)
 
def adj_of(edges):
    a = {v: [] for v in V}
    for u, v, w in edges:
        a[u].append((v, w))
        a[v].append((u, w))
    for v in a:
        a[v].sort()
    return a
ADJ = adj_of(E)
 
# ---------- 1. Форми представлення ----------
class LNode:                                      # вузол зв'язного списку
    def __init__(self, v, w):
        self.v, self.w, self.next = v, w, None
 
def show_representations():
    print("1) Перелік множин: V =", set(V))
    print("   E =", {(u, v) for u, v, _ in E})
    print("2) Перелік ребер (u, v, w):", E)
    vec = {v: [x for x, _ in ADJ[v]] for v in V}
    print("3) Вектори суміжності:")
    for v in V:
        print(f"   {v}: {vec[v]}")
    flat, start = [], [0]                         # масив суміжності (CSR): start[v]..start[v+1]
    for v in V:
        flat += vec[v]
        start.append(len(flat))
    print("4) Масиви суміжності: start =", start)
    print("   adj   =", flat)
    print("5) Списки суміжності:")
    for v in V:
        head = None
        for x, w in reversed(ADJ[v]):
            nd = LNode(x, w); nd.next = head; head = nd
        s, p = f"   {v}: ", head
        while p:
            s += f"[{p.v}|w={p.w}] -> "; p = p.next
        print(s + "None")
    print("6) Матриця суміжності (ваги, . - немає ребра):")
    M = [["." for _ in V] for _ in V]
    for u, v, w in E:
        M[u][v] = M[v][u] = w
    print("      " + " ".join(f"{j:>3}" for j in V))
    for i in V:
        print(f"   {i:>2} " + " ".join(f"{str(x):>3}" for x in M[i]))
    print("7) Матриця інцидентності (рядки - вершини, стовпці - ребра):")
    print("      " + " ".join(f"e{j:<2}" for j in range(len(E))))
    for v in V:
        print(f"   {v:>2} " + " ".join(f"{1 if v in (E[j][0], E[j][1]) else 0:>3}" for j in range(len(E))))
 
# ---------- 2. Система неперетинних множин (на деревах) ----------
class DSU:
    def __init__(self):
        self.p, self.rank = {}, {}
    def make_set(self, x):
        self.p[x], self.rank[x] = x, 0
    def find_set(self, x):
        if x != self.p[x]:
            self.p[x] = self.find_set(self.p[x])  # стиснення шляхів
        return self.p[x]
    def link(self, x, y):
        if self.rank[x] > self.rank[y]:
            self.p[y] = x
        else:
            self.p[x] = y
            if self.rank[x] == self.rank[y]:
                self.rank[y] += 1
    def union(self, x, y):
        self.link(self.find_set(x), self.find_set(y))
 
def connected_components(vertices, edges):
    d = DSU()
    for v in vertices:
        d.make_set(v)
    for u, v, *_ in edges:
        if d.find_set(u) != d.find_set(v):
            d.union(u, v)
    comps = {}
    for v in vertices:
        comps.setdefault(d.find_set(v), []).append(v)
    return d, list(comps.values())
 
# ---------- 3. BFS ----------
def bfs(adj, s):
    color = {v: "WHITE" for v in adj}
    d = {v: float("inf") for v in adj}
    pi = {v: None for v in adj}
    color[s], d[s] = "GRAY", 0
    q, order = deque([s]), []
    while q:
        u = q.popleft()
        order.append(u)
        for v, _ in adj[u]:
            if color[v] == "WHITE":
                color[v], d[v], pi[v] = "GRAY", d[u] + 1, u
                q.append(v)
        color[u] = "BLACK"
    return order, d, pi
 
def path(pi, s, v):
    if v == s:
        return [s]
    if pi[v] is None:
        return None
    return path(pi, s, pi[v]) + [v]
 
# ---------- 4. DFS ----------
def dfs(adj):
    color = {v: "WHITE" for v in adj}
    pi = {v: None for v in adj}
    d, f = {}, {}
    t = [0]
    order = []
    def visit(u):
        t[0] += 1
        d[u] = t[0]
        color[u] = "GRAY"
        order.append(u)
        for v, _ in adj[u]:
            if color[v] == "WHITE":
                pi[v] = u
                visit(v)
        color[u] = "BLACK"
        t[0] += 1
        f[u] = t[0]
    for u in adj:
        if color[u] == "WHITE":
            visit(u)
    return order, d, f, pi
 
# ---------- 5. Алгоритм Крускала ----------
def kruskal(vertices, edges):
    A, dsu = [], DSU()
    for v in vertices:
        dsu.make_set(v)
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if dsu.find_set(u) != dsu.find_set(v):
            A.append((u, v, w))
            dsu.union(u, v)
    return A
 
# ---------- 6. Insight: ітеративні обходи ----------
def dfs_true_iterative(adj, s):                   # стек із ітераторами: справжній DFS
    seen, order = {s}, [s]
    stack = [(s, iter(adj[s]))]
    while stack:
        u, it = stack[-1]
        for v, _ in it:
            if v not in seen:
                seen.add(v)
                order.append(v)                   # вершина відвідується при вході
                stack.append((v, iter(adj[v])))
                break
        else:
            stack.pop()
    return order
 
def bfs_with_stack(adj, s):                       # "BFS" із заміною черги на стек (помилкова ідея)
    seen, order, stack = {s}, [], [s]
    while stack:
        u = stack.pop()
        order.append(u)
        for v, _ in adj[u]:
            if v not in seen:
                seen.add(v)                       # позначаємо при додаванні в структуру
                stack.append(v)
    return order
 
def dfs_stack_mark_on_pop(adj, s):                # інший варіант: позначення при вилученні
    seen, order, stack = set(), [], [s]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        order.append(u)
        for v, _ in reversed(adj[u]):             # reversed, щоб порядок збігався з рекурсивним
            if v not in seen:
                stack.append(v)
    return order
 
# ---------- 7. Алгоритм Пріма ----------
def prim(adj, r):
    key = {v: float("inf") for v in adj}
    pi = {v: None for v in adj}
    key[r] = 0
    heap = [(0, r)]
    in_tree, order = set(), []
    while heap:
        k, u = heapq.heappop(heap)
        if u in in_tree:
            continue
        in_tree.add(u)
        order.append((u, pi[u], k))
        for v, w in adj[u]:
            if v not in in_tree and w < key[v]:
                key[v], pi[v] = w, u              # Decrease-Key (ледача реалізація: повторний push)
                heapq.heappush(heap, (w, v))
    return order
 
if __name__ == "__main__":
    print("Граф варіанту 9 (№3): 8 вершин, 13 ребер\n")
    print("=== Завдання 1. Форми представлення графа ===")
    show_representations()
 
    print("\n=== Завдання 2. Системи неперетинних множин ===")
    d, comps = connected_components(V, E)
    print("Зв'язні компоненти графа:", comps)
    print("Same-Component(0, 4):", d.find_set(0) == d.find_set(4))
    E2 = E[:] + [(8, 9, 1), (9, 10, 1)]
    d2, comps2 = connected_components(V + [8, 9, 10], E2)
    print("Граф із додатковою компонентою 8-9-10:", comps2)
    print("Same-Component(0, 9):", d2.find_set(0) == d2.find_set(9), "| Same-Component(8, 10):", d2.find_set(8) == d2.find_set(10))
 
    print("\n=== Завдання 3. Пошук у ширину (BFS), джерело 0 ===")
    order, dist, pi = bfs(ADJ, 0)
    print("Порядок обходу:", order)
    print("Відстані (кількість ребер):", dist)
    for v in (4, 3, 7):
        print(f"Print-Path(0, {v}):", " -> ".join(map(str, path(pi, 0, v))))
    print("Задача комівояжера: BFS знаходить найкоротші шляхи лише за кількістю ребер,")
    print("тому він не розв'язує TSP (потрібен гамільтонів цикл мінімальної ваги, NP-повна задача).")
    best, bp = float("inf"), None
    from itertools import permutations
    W = {}
    for u, v, w in E:
        W[(u, v)] = W[(v, u)] = w
    for perm in permutations(V[1:]):
        cyc = (0,) + perm + (0,)
        if all((cyc[i], cyc[i + 1]) in W for i in range(8)):
            s = sum(W[(cyc[i], cyc[i + 1])] for i in range(8))
            if s < best:
                best, bp = s, cyc
    print("Повний перебір 7! = 5040 перестановок:",
          "гамільтонів цикл мінімальної ваги =" if bp else "гамільтонового циклу в цьому графі немає", (best, bp) if bp else "")
    print("Причина: вершини 0 і 7 мають степінь 2 і суміжні лише з 1 та 6, тому цикл 1-0-6-7-1 замикається передчасно.")
 
    print("\n=== Завдання 4. Пошук углиб (DFS) ===")
    order, td, tf, pi = dfs(ADJ)
    print("Порядок відвідування:", order)
    print("Вершина: час відкриття/закриття")
    for v in V:
        print(f"  {v}: {td[v]}/{tf[v]}")
    print("Дерево DFS (батьки):", pi)
 
    print("\n=== Завдання 5. Алгоритм Крускала ===")
    mst = kruskal(V, E)
    for e in mst:
        print("  ребро", e)
    print("Вага MST:", sum(w for _, _, w in mst), "| ребер:", len(mst))
 
    print("\n=== Завдання 6 (Insight). Ітеративні обходи ===")
    print("Рекурсивний DFS:             ", order)
    print("Ітеративний DFS (ітератори): ", dfs_true_iterative(ADJ, 0))
    print("Стек, позначення при вході:  ", bfs_with_stack(ADJ, 0), "(НЕ є DFS)")
    print("Стек, позначення при виході: ", dfs_stack_mark_on_pop(ADJ, 0))
    print("BFS (черга):                 ", bfs(ADJ, 0)[0])
    rec = order
    print("Збіг ітеративного DFS з рекурсивним:", dfs_true_iterative(ADJ, 0) == rec)
    print("Збіг 'BFS зі стеком' з рекурсивним DFS:", bfs_with_stack(ADJ, 0) == rec)
    print("Збіг варіанта 'позначення при виході' з рекурсивним DFS:", dfs_stack_mark_on_pop(ADJ, 0) == rec)
 
    print("\n=== Завдання 7 (Insight). Алгоритм Пріма, корінь 0 ===")
    pr = prim(ADJ, 0)
    tot = 0
    for u, p, k in pr:
        if p is not None:
            print(f"  ребро ({p}, {u}) вага {k}")
            tot += k
    print("Вага MST (Прім):", tot, "| збігається з Крускалом:", tot == sum(w for _, _, w in mst))
