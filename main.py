import networkx as nx
import matplotlib.pyplot as plt
from collections import deque

def print_matrix(capacity):
    print("Matrice capacitati / reziduala:")
    for u in capacity:
        print(f"{u:2}: {{" + " | ".join(f"{v:2}:{cap:2}" for v, cap in capacity[u].items()) + " }")
    print()

def print_matrix_colored(capacity, original_edges):
    print("\033[1mMatrice capacitati / reziduala:\033[0m")

    # salvam muchiile originale pentru verificare rapida
    original_set = set((u, v) for u, v, _ in original_edges)

    for u in capacity:
        line = f"\033[34m{u:2}\033[0m: {{ |"  # nod sursa albastru

        parts = []
        for v, cap in capacity[u].items():

            # determinam tipul muchiei
            if (u, v) in original_set:
                # muchie directa
                if cap == 0:
                    color = "\033[31m"  # rosu (saturata)
                else:
                    color = "\033[32m"  # verde (ok)
            else:
                # muchie inversa
                if cap > 0:
                    color = "\033[33m"  # galben
                else:
                    color = "\033[90m"  # gri

            part = f"{color}{v:2}:{cap:2}\033[0m"
            parts.append(part)

        line += " | ".join(parts) + " | }"
        print(line)

    print()

# (Breadth-First Search = parcurgere în lățime) [returnam True/False]
# Exploram vecinii nivel cu novel si gasim cel mai scurt drum
# O sa-l folosim ca sa verificam daca mai exista drum pana la sursa
def bfs(residual_graph, source, sink, parent):
    """
    residual_graph = graful rezidual (capacități rămase)
    source = nodul de start
    sink = nodul final
    parent = graful parintilor nodurilor (o sa-l urmam ca sa resonstituim drumul)
    """
    #initializam valorile
    #nodurile deja vizitate
    visited = set()
    #coada pentru bfs
    queue = deque()

    queue.append(source)
    visited.add(source)
    parent[source] = None

    while queue:
        #luam primul nod din coada
        # de exemuplu nodul 1
        u = queue.popleft()

        #exproram vecinii lui
        # in cazul lui 1 vecinii sunt 2,3,4
        for v in residual_graph[u]:
            #daca nu sunt vizitati si inca mai putem propaga flux pe el
            #ii vizitam si punem in queue(marcam pentru vizitare) deja vecinii lor

            if v not in visited and residual_graph[u][v] > 0:
                queue.append(v)
                visited.add(v)
                # marcam parintele nodurilor
                # in cazul lui 2,3 si 4 va fi 1
                parent[v] = u

                # daca am verificat in cel mai rau caz toate nodurile
                # si in sfarsit am ajuns la destinatie atunci inca mai exista drumuri
                if v == sink:
                    return True
    return False

def ford_fulkerson(edges, source, sink):
    # determinam nodurile
    nodes = set()
    for u, v, _ in edges:
        nodes.add(u)
        nodes.add(v)

    # initializare graf rezidual
    # avem atatea celule goale cate si noduri
    # o sa-l folosim ca array de tipul
    # residual[u][v] = capacitate 
    residual = {node: {} for node in nodes}


    for u, v, cap in edges:
        residual[u][v] = cap
        # verificam daca nodul v exista deja in graf
        # sau daca exista deja muchia (v -> u)
        # de exemuplu in cazuri cand am putea ateam 2->6 si 6->2
        if v not in residual or u not in residual[v]:
            residual[v][u] = 0  # muchie inversa

    print("\033[1;36m=== INITIAL STATE ===\033[0m")
    print_matrix_colored(residual, edges)

    # initializam varibilele
    parent = {}
    max_flow = 0
    iteration = 0

    # cat timp exista drum de augmentare
    while bfs(residual, source, sink, parent):
        iteration += 1
        print(f"\n\033[1;35m--- ITERATIA {iteration} ---\033[0m")

        # determinam fluxul minim pe drum
        # setam lungimea fluxului initial ca infinit si setam sursa la care trebuie sa ajungem
        path_flow = float('inf')
        s = sink

        path = []
        # S - Sursa
        # D - Destinatie
        # array-ul parent(care este un drum oarecare dela S -> D din graf) este deja gasit de bfs si este de forma 
        # {nod: parinte, nod: parinte, ...}
        # de exemplu in cazul drumului 1 -> 2 -> 5 -> 8 -> 10 
        # parent este {2:1, 5:2, 8:5, 10:8}
        # traversam invers array-ul parent de la D pana cand nu ajungem la S
        while s != source:
            # adaugam la inceputum listei nodul s (la inceputul buclei este D)
            # de exemplu:
            #   I itertie path = [10]
            #  II itertie path = [8, 10]
            # ...
            path.insert(0, s)
            # de fiecare daca cand travesrsam o muchie inapoi pe drum salvam minumul actual in path_flow
            path_flow = min(path_flow, residual[parent[s]][s])
            # noul nod analizat este cel precedent, adica parent[s] 
            # in cazul cand s = 10   =>  parent[10] = 8 
            s = parent[s]
        # la sfarsit pentru nu uitam sa adaugam si primul nod
        path.insert(0, source)

        
        path_str = " \033[1;37m→\033[0m ".join(f"\033[34m{n}\033[0m" for n in path)

        print(f"\033[1mDrum gasit:\033[0m {path_str}")
        print(f"\033[1mFlux pe drum:\033[0m \033[33m{path_flow}\033[0m")

        # actualizam graful rezidual
        # iarasi traversam invers array-ul parent
        v = sink
        while v != source:
            u = parent[v]
            # pentru fiecare muhie scadem din fluxul direct si il adaugam la cel invers
            residual[u][v] -= path_flow
            residual[v][u] += path_flow
            v = parent[v]

        # la sfarsti actualizam fluxul maxim
        max_flow += path_flow

        print(f"\033[1mFlux total curent:\033[0m \033[32m{max_flow}\033[0m")

        print("\033[36mGraf rezidual actualizat:\033[0m")
        print_matrix_colored(residual, edges)

    print(f"\n\033[1;32m=== FLUX MAXIM = {max_flow} ===\033[0m")
    return max_flow


def draw_graph_ff(G, pos, residual, path_edges, current_flow, max_flow):
    plt.clf()

    if not plt.fignum_exists(plt.gcf().number):
        print("Fereastra inchisa.")
        return True

    # culoare muchii
    edge_colors = []
    widths = []

    original_set = set((u, v) for u, v, _ in edges)
    for u, v in G.edges():
        if (u, v) in path_edges:
            edge_colors.append("orange")   # drum augmentare
            widths.append(3)
        elif (u, v) in original_set:
            if residual[u][v] == 0:
                edge_colors.append("red")   # saturata
            else:
                edge_colors.append("green") # direct cu capacitate
            widths.append(2)
        else:
            # muchie inversa
            if residual[u][v] > 0:
                edge_colors.append("yellow")
            else:
                edge_colors.append("lightgray")
            widths.append(2)

    node_colors = []
    for n in G.nodes():
        if n == source:
            node_colors.append("lightgreen")   # sursa
        elif n == sink:
            node_colors.append("plum")   # destinatia
        else:
            node_colors.append("lightblue")   # restul nodurilor

    nx.draw_networkx_nodes(G, pos, node_size=800, node_color=node_colors)

    nx.draw_networkx_edges(
        G, pos,
        edge_color=edge_colors,
        width=widths,
        arrows=True,
        arrowstyle='-|>',
        arrowsize=20
    )

    nx.draw_networkx_labels(G, pos, font_weight="bold")

    # etichete = capacitate reziduala
    edge_labels = {}
    for u in residual:
        for v in residual[u]:
            if (u, v) in G.edges():
                edge_labels[(u, v)] = residual[u][v]

    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.title(f"Flux current = {current_flow} | Flux max = {max_flow}")
    plt.axis("off")
    plt.draw()

    try:
        plt.waitforbuttonpress()
    except:
        return True

    return False

def ford_fulkerson_visual(edges, source, sink, seed=90, k=5.5):
    # graf
    G = nx.DiGraph()
    nodes = set()

    for u, v, c in edges:
        G.add_edge(u, v)
        nodes.add(u)
        nodes.add(v)

    pos = nx.spring_layout(G, seed=seed, k=k)

    # graf rezidual
    residual = {n: {} for n in nodes}
    for u, v, c in edges:
        residual[u][v] = c
        if u not in residual[v]:
            residual[v][u] = 0

    print("\033[1;36m=== INITIAL STATE ===\033[0m")
    print_matrix_colored(residual, edges)

    parent = {}
    max_flow = 0
    iteration = 0

    plt.ion()

    draw_graph_ff(G, pos, residual, [], 0, max_flow)

    while bfs(residual, source, sink, parent):
        iteration += 1

        # determinam drum
        path = []
        v = sink
        path_flow = float("inf")

        while v != source:
            u = parent[v]
            path.append((u, v))
            path_flow = min(path_flow, residual[u][v])
            v = u

        path.reverse()

        print(f"\n\033[1;35m--- ITERATIA {iteration} ---\033[0m")
        
        # convertim muchii -> noduri
        node_path = [source]
        for u, v in path:
            node_path.append(v)

        path_str = " \033[1;37m→\033[0m ".join(f"\033[34m{n}\033[0m" for n in node_path)

        print(f"\033[1mDrum gasit:\033[0m {path_str}")
        print(f"\033[1mFlux pe drum:\033[0m \033[33m{path_flow}\033[0m")

        # desenam drumul
        stop = draw_graph_ff(G, pos, residual, path, path_flow, max_flow)
        if stop:
            return

        # update rezidual
        v = sink
        while v != source:
            u = parent[v]
            residual[u][v] -= path_flow
            residual[v][u] += path_flow
            v = u

        max_flow += path_flow
        print(f"\033[1mFlux total curent:\033[0m \033[32m{max_flow}\033[0m")

        # desen dupa update
        stop = draw_graph_ff(G, pos, residual, [], path_flow, max_flow)
        if stop:
            return

    print(f"\n\033[1;32m=== FLUX MAXIM = {max_flow} ===\033[0m")

    plt.ioff()
    plt.show()


if __name__ == "__main__":
    edges = [
        # (1, 2, 15),
        # (1, 3, 10),
        # (1, 4, 12),
        # (2, 5, 8),
        # (2, 6, 6),
        # (3, 6, 7),
        # (4, 7, 9),
        # (5, 8, 5),
        # (6, 8, 6),
        # (7, 9, 11),
        # (8, 10, 12),
        # (9, 10, 13),
        # (6, 7, 4)

        (1, 2, 11),
        (1, 3, 5),
        (2, 3, 15),
        (2, 4, 8),
        (3, 5, 6),
        (4, 6, 2),
        (5, 4, 5),
        (5, 6, 10)
    ]

    source = 1
    sink = 6
    # sink = 10

    # ford_fulkerson(edges, source, sink)  
    ford_fulkerson_visual(edges, source, sink)