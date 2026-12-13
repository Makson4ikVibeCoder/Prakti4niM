# Практична робота 07. Найкоротші шляхи з однієї вершини. Варіант 9 (джерело Dunwich)
import heapq
INF = float("inf")
 
# ---------- Спільні процедури ----------
def init_single_source(vertices, s):
    d = {v: INF for v in vertices}
    pi = {v: None for v in vertices}
    d[s] = 0
    return d, pi
 
def relax(u, v, w, d, pi):
    if d[v] > d[u] + w:
        d[v] = d[u] + w
        pi[v] = u
        return True
    return False
 
def build_path(pi, s, v):
    p = []
    while v is not None:
        p.append(v)
        v = pi[v]
    p.reverse()
    return p if p and p[0] == s else None
 
# ---------- 1. Беллман-Форд ----------
def bellman_ford(vertices, edges, s):             # edges: список орієнтованих (u, v, w)
    d, pi = init_single_source(vertices, s)
    for _ in range(len(vertices) - 1):
        for u, v, w in edges:
            relax(u, v, w, d, pi)
    for u, v, w in edges:
        if d[v] > d[u] + w:
            return False, d, pi
    return True, d, pi
 
# ---------- 2. Дейкстра ----------
def dijkstra(adj, s):
    d, pi = init_single_source(adj, s)
    q = [(0, s)]
    done = set()
    while q:
        du, u = heapq.heappop(q)
        if u in done:
            continue
        done.add(u)
        for v, w in adj[u]:
            if relax(u, v, w, d, pi):
                heapq.heappush(q, (d[v], v))      # Decrease-Key через повторне додавання
    return d, pi
 
# ---------- 3. Флойд-Уоршелл ----------
def floyd_warshall(n, edges):
    D = [[INF] * n for _ in range(n)]
    P = [[None] * n for _ in range(n)]
    for i in range(n):
        D[i][i] = 0
    for u, v, w in edges:
        D[u][v] = w
        P[u][v] = u
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
                    P[i][j] = P[k][j]
    neg = any(D[i][i] < 0 for i in range(n))
    return D, P, neg
 
def fw_path(P, i, j):
    if i == j:
        return [i]
    if P[i][j] is None:
        return None
    return fw_path(P, i, P[i][j]) + [j]
 
# ---------- 4. Джонсон ----------
def johnson(n, edges):
    new = n                                       # допоміжна вершина s
    ext = edges + [(new, v, 0) for v in range(n)]
    ok, h, _ = bellman_ford(list(range(n + 1)), ext, new)
    if not ok:
        return None, None, None
    rew = [(u, v, w + h[u] - h[v]) for u, v, w in edges]   # w' = w + h(u) - h(v) >= 0
    adj = {v: [] for v in range(n)}
    for u, v, w in rew:
        adj[u].append((v, w))
    D = [[INF] * n for _ in range(n)]
    for u in range(n):
        du, _ = dijkstra(adj, u)
        for v in range(n):
            if du[v] < INF:
                D[u][v] = du[v] - h[u] + h[v]
    return D, h, rew
 
def show_matrix(D, names=None):
    n = len(D)
    names = names or [str(i) for i in range(n)]
    w = max(6, max(len(x) for x in names) + 1)
    print(" " * w + "".join(f"{x:>{w}}" for x in names))
    for i in range(n):
        print(f"{names[i]:<{w}}" + "".join(f"{('INF' if D[i][j] == INF else D[i][j]):>{w}}" for j in range(n)))
 
if __name__ == "__main__":
    # Граф із малюнка практичної 07 (неорієнтований)
    roads = [("Blaxhall", "Dunwich", 15), ("Dunwich", "Harwich", 53), ("Blaxhall", "Harwich", 40),
             ("Blaxhall", "Feering", 46), ("Harwich", "Tiptree", 31), ("Harwich", "Clacton", 17),
             ("Feering", "Tiptree", 3), ("Feering", "Maldon", 11), ("Tiptree", "Maldon", 8),
             ("Tiptree", "Clacton", 29), ("Maldon", "Clacton", 40)]
    names = sorted({x for a, b, _ in roads for x in (a, b)})
    directed = [(a, b, w) for a, b, w in roads] + [(b, a, w) for a, b, w in roads]
 
    print("=== 1. Алгоритм Беллмана-Форда, джерело Dunwich ===")
    ok, d, pi = bellman_ford(names, directed, "Dunwich")
    print("Від'ємних циклів немає:", ok)
    for v in sorted(names, key=lambda x: d[x]):
        print(f"  {v:<9} відстань {d[v]:>3}  шлях: {' -> '.join(build_path(pi, 'Dunwich', v))}")
    d2 = dijkstra({v: [(b, w) for a, b, w in directed if a == v] for v in names}, "Dunwich")[0]
    print("Збіг із Дейкстрою на цьому графі:", d == d2)
    # демонстрація від'ємного циклу
    bad = [("A", "B", 1), ("B", "C", -3), ("C", "A", 1)]
    print("Тест від'ємного циклу A->B->C->A (сума -1):", "результат", bellman_ford(["A", "B", "C"], bad, "A")[0])
    neg_ok = [("A", "B", 4), ("A", "C", 5), ("C", "B", -3)]
    r = bellman_ford(["A", "B", "C"], neg_ok, "A")
    print("Тест з від'ємним ребром C->B=-3 без циклу:", r[0], r[1])
 
    print("\n=== 2. Алгоритм Дейкстри: 8 обласних центрів України ===")
    ua = [("Львів", "Київ", 540), ("Київ", "Харків", 480), ("Харків", "Донецьк", 320),
          ("Донецьк", "Запоріжжя", 230), ("Запоріжжя", "Дніпро", 80), ("Дніпро", "Миколаїв", 330),
          ("Миколаїв", "Одеса", 130), ("Одеса", "Львів", 790)]
    adj = {}
    for a, b, w in ua:
        adj.setdefault(a, []).append((b, w))
        adj.setdefault(b, []).append((a, w))
    print("Ребра (км, наближено за автошляхами):")
    for a, b, w in ua:
        print(f"  {a} - {b}: {w}")
    print("Ступінь кожної вершини:", {v: len(adj[v]) for v in adj})
    for s, t in (("Львів", "Донецьк"), ("Київ", "Одеса"), ("Харків", "Миколаїв")):
        dd, pp = dijkstra(adj, s)
        print(f"Маршрут {s} -> {t}: {dd[t]} км, шлях: {' -> '.join(build_path(pp, s, t))}")
    dd, pp = dijkstra(adj, "Київ")
    print("Усі відстані від Києва:", {k: dd[k] for k in sorted(dd, key=dd.get)})
 
    print("\n=== 3. Алгоритм Флойда-Уоршелла ===")
    idx = {v: i for i, v in enumerate(names)}
    D, P, neg = floyd_warshall(len(names), [(idx[a], idx[b], w) for a, b, w in directed])
    show_matrix(D, names)
    print("Від'ємні цикли:", neg)
    i, j = idx["Dunwich"], idx["Maldon"]
    print("Шлях Dunwich -> Maldon:", " -> ".join(names[k] for k in fw_path(P, i, j)), "вартість", D[i][j])
    print("Рядок Dunwich збігається з Беллманом-Фордом:", all(D[i][idx[v]] == d[v] for v in names))
    cl = [(0, 1, 3), (0, 2, 8), (0, 4, -4), (1, 3, 1), (1, 4, 7), (2, 1, 4), (3, 0, 2), (3, 2, -5), (4, 3, 6)]
    print("\nОрієнтований граф CLRS (рис. 25.1) з від'ємними ребрами:")
    D2, P2, neg2 = floyd_warshall(5, cl)
    show_matrix(D2)
    print("Від'ємні цикли:", neg2, "| шлях 3 -> 4:", fw_path(P2, 3, 4), "вартість", D2[3][4])
 
    print("\n=== 4. Алгоритм Джонсона (граф CLRS) ===")
    DJ, hh, rew = johnson(5, cl)
    print("Потенціали h(v) з Беллмана-Форда від допоміжної вершини s:", hh)
    print("Перезважені ребра w' = w + h(u) - h(v):", rew)
    print("Усі w' >= 0:", all(w >= 0 for _, _, w in rew))
    show_matrix(DJ)
    print("Збіг із Флойдом-Уоршеллом:", DJ == D2)
    print("Негативний цикл виявляється:", johnson(3, [(0, 1, 1), (1, 2, -3), (2, 0, 1)])[0] is None)
