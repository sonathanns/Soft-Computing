from flask import Flask, render_template, request
import random
import os
import pandas as pd

app = Flask(__name__)

@app.route('/')
def tugas1():
    return render_template('tugas1.html')

@app.route('/tugas2')
def tugas2():
    return render_template('tugas2.html')

@app.route('/tugas3', methods=['GET', 'POST'])
def tugas3():
    result = None
    if request.method == 'POST':
        # Ambil input pengguna
        pop_size = int(request.form['pop_size'])
        generations = int(request.form['generations'])
        crossover_rate = float(request.form['crossover_rate'])
        mutation_rate = float(request.form['mutation_rate'])
        
        # Jalankan algoritma genetika
        result = run_genetic_algorithm(pop_size, generations, crossover_rate, mutation_rate)
    return render_template('tugas3.html', result=result)

def run_genetic_algorithm(pop_size, generations, crossover_rate, mutation_rate, elitism=True):
    items = {
        'A': {'weight': 7, 'value': 5},
        'B': {'weight': 2, 'value': 4},
        'C': {'weight': 1, 'value': 7},
        'D': {'weight': 9, 'value': 2}
    }
    capacity = 15
    item_list = list(items.keys())
    n_items = len(item_list)
    random.seed(42)

    def decode(chromosome):
        total_weight, total_value, chosen_items = 0, 0, []
        for gene, name in zip(chromosome, item_list):
            if gene == 1:
                total_weight += items[name]['weight']
                total_value += items[name]['value']
                chosen_items.append(name)
        return chosen_items, total_weight, total_value

    def fitness(chromosome):
        _, total_weight, total_value = decode(chromosome)
        return total_value if total_weight <= capacity else 0

    def roulette_selection(population, fitnesses):
        total_fit = sum(fitnesses)
        if total_fit == 0:
            return random.choice(population)
        pick = random.uniform(0, total_fit)
        current = 0
        for chrom, fit in zip(population, fitnesses):
            current += fit
            if current >= pick:
                return chrom
        return population[-1]

    def crossover(p1, p2):
        point = random.randint(1, len(p1) - 1)
        return (p1[:point] + p2[point:], p2[:point] + p1[point:])

    def mutate(chromosome, mutation_rate=0.1):
        return [1 - g if random.random() < mutation_rate else g for g in chromosome]

    population = [[random.randint(0, 1) for _ in range(n_items)] for _ in range(pop_size)]
    output = ""
    for gen in range(generations):
        fitnesses = [fitness(ch) for ch in population]
        best_index = fitnesses.index(max(fitnesses))
        best_chrom = population[best_index]
        best_items, w, v = decode(best_chrom)
        output += f"<b>Generasi {gen+1}:</b><br>"
        output += f"Terbaik: {best_chrom} | Item: {best_items} | Berat: {w} | Nilai: {v} | Fitness: {fitnesses[best_index]}<br>"
        output += "-"*65 + "<br>"

        new_population = []
        if elitism:
            new_population.append(best_chrom)
        while len(new_population) < pop_size:
            p1 = roulette_selection(population, fitnesses)
            p2 = roulette_selection(population, fitnesses)
            if random.random() < crossover_rate:
                c1, c2 = crossover(p1, p2)
            else:
                c1, c2 = p1[:], p2[:]
            new_population.extend([mutate(c1, mutation_rate), mutate(c2, mutation_rate)])
        population = new_population[:pop_size]

    fitnesses = [fitness(ch) for ch in population]
    best_index = fitnesses.index(max(fitnesses))
    best_chrom = population[best_index]
    best_items, w, v = decode(best_chrom)
    output += "<br><b>=== HASIL AKHIR ===</b><br>"
    output += f"Kromosom terbaik: {best_chrom}<br>"
    output += f"Item terpilih: {best_items}<br>"
    output += f"Total berat: {w} kg<br>"
    output += f"Total nilai: ${v}<br>"
    output += f"Fitness akhir: {fitness(best_chrom)}<br>"
    return output

@app.route("/tugas4", methods=["GET", "POST"])
def tugas4():
    output_text = ""

    if request.method == "POST":
        file = request.files["file"]
        pop = int(request.form["pop"])
        gen = int(request.form["gen"])
        pc = float(request.form["pc"])
        pm = float(request.form["pm"])

        # Simpan file upload
        filepath = "uploads/tsp.xlsx"
        os.makedirs("uploads", exist_ok=True)
        file.save(filepath)

        # Baca excel
        df = pd.read_excel(filepath, index_col=0)
        cities = list(df.index)
        dist_matrix = df.values.astype(float)

        POP_SIZE = pop
        GENERATIONS = gen
        TOURNAMENT_K = 5
        PC = pc
        PM = pm
        ELITE_SIZE = 1

        # --- fungsi bantu ---
        def route_distance(route):
            return sum(dist_matrix[route[i], route[(i+1)%len(route)]] for i in range(len(route)))

        def create_individual(n):
            p = list(range(n))
            random.shuffle(p)
            return p

        def tournament_selection(pop):
            k = random.sample(pop, TOURNAMENT_K)
            return min(k, key=lambda ind: route_distance(ind))

        def ordered_crossover(p1, p2):
            a, b = sorted(random.sample(range(len(p1)), 2))
            child = [-1]*len(p1)
            child[a:b+1] = p1[a:b+1]

            p2_idx = 0
            for i in range(len(p1)):
                if child[i] == -1:
                    while p2[p2_idx] in child:
                        p2_idx += 1
                    child[i] = p2[p2_idx]
            return child

        def swap_mutation(ind):
            a, b = random.sample(range(len(ind)), 2)
            ind[a], ind[b] = ind[b], ind[a]

        # --- GA Loop ---
        pop = [create_individual(len(cities)) for _ in range(POP_SIZE)]
        best = min(pop, key=lambda r: route_distance(r))
        best_dist = route_distance(best)

        output_text += f"Jumlah kota: {len(cities)}\n"
        output_text += "Contoh data jarak:\n" + df.to_string() + "\n\n"

        for g in range(GENERATIONS):
            pop = sorted(pop, key=lambda r: route_distance(r))
            
            if route_distance(pop[0]) < best_dist:
                best = pop[0]
                best_dist = route_distance(best)

            new_pop = pop[:ELITE_SIZE]

            while len(new_pop) < POP_SIZE:
                p1 = tournament_selection(pop)
                p2 = tournament_selection(pop)
                child = ordered_crossover(p1, p2) if random.random() < PC else p1[:]
                if random.random() < PM:
                    swap_mutation(child)
                new_pop.append(child)

            pop = new_pop

            if g % 50 == 0:
                output_text += f"Generasi {g}: Jarak terbaik = {best_dist:.4f}\n"

        best_route = [cities[i] for i in best]
        output_text += "\n=== HASIL AKHIR ===\n"
        output_text += "Rute terbaik: " + " -> ".join(best_route + [best_route[0]]) + "\n"
        output_text += f"Jarak total: {best_dist:.4f}\n"

        return render_template("tugas4.html", output=output_text)

    return render_template("tugas4.html")

if __name__ == '__main__':
    app.run(debug=True)