import random

def create_random_lineup(total_ops=6.5, min_ops=0.500, max_ops=1.200):
    """Crée un lineup aléatoire respectant les contraintes OPS"""
    lineup = [min_ops] * 9
    remaining_ops = total_ops - (min_ops * 9)
    
    for _ in range(int(remaining_ops * 1000)):
        pos = random.randint(0, 8)
        if lineup[pos] < max_ops:
            lineup[pos] += 0.001
    
    return [round(ops, 3) for ops in lineup]

def simulate_at_bat(ops):
    """Simule un at-bat basé sur OPS"""
    # Formules plus réalistes basées sur les stats MLB
    
    # Batting Average approximatif (OBP component)
    avg = min(0.340, (ops - 0.300) * 0.4)  # ~0.200-0.340 range
    
    # Walk rate basé sur discipline
    walk_prob = min(0.12, max(0.04, (ops - 0.600) * 0.15))  # 4-12% walks
    
    # Strikeout rate (inversement corrélé à OPS)
    k_rate = max(0.12, min(0.35, 0.45 - (ops - 0.500) * 0.3))  # 12-35% K%
    
    # Probabilités finales
    hit_prob = avg
    out_prob = 1 - hit_prob - walk_prob
    strikeout_prob = out_prob * k_rate
    other_out_prob = out_prob - strikeout_prob
    
    rand = random.random()
    
    if rand < hit_prob:
        # Hit! Déterminer type (single, double, etc.)
        hit_type_rand = random.random()
        if hit_type_rand < 0.7:
            return "single"
        elif hit_type_rand < 0.85:
            return "double"
        elif hit_type_rand < 0.87:
            return "triple"
        else:
            return "homerun"
    elif rand < hit_prob + walk_prob:
        return "walk"
    elif rand < hit_prob + walk_prob + strikeout_prob:
        return "strike_out"
    else:
        # Autres outs (ground/fly)
        out_type_rand = random.random()
        if out_type_rand < 0.65:
            return "ground_out"
        else:
            return "fly_out"

# Test de distribution avec 100 at-bats
results = {}
for _ in range(100):
    result = simulate_at_bat(0.800)
    results[result] = results.get(result, 0) + 1

for outcome, count in results.items():
    print(f"{outcome}: {count}%")


class BaseState:
    def __init__(self):
        self.bases = [False, False, False]  # 1st, 2nd, 3rd base
        self.outs = 0
    
    def advance_runners(self, result):
        """Avance les coureurs selon le résultat"""
        runs = 0
        
        if result == "single":
            # 3rd base toujours score
            if self.bases[2]:  # Runner on 3rd
                runs += 1
                self.bases[2] = False
            
            # 2nd base -> peut scorer (75% chance)
            if self.bases[1]:
                if random.random() < 0.75:
                    runs += 1
                    self.bases[2] = False
                else:
                    self.bases[2] = True  # Va à 3rd
                self.bases[1] = False
            else:
                self.bases[2] = self.bases[1]  # Si personne sur 2nd
            
            self.bases[1] = self.bases[0]  # 1st -> 2nd
            self.bases[0] = True  # Batter to 1st
            
        elif result == "double":
            # 3rd et 2nd scorent toujours
            if self.bases[2]:
                runs += 1
                self.bases[2] = False
            if self.bases[1]:
                runs += 1
                self.bases[1] = False
            
            # 1st base -> peut scorer sur double (50% chance)
            if self.bases[0]:
                if random.random() < 0.50:
                    runs += 1
                    self.bases[2] = False
                else:
                    self.bases[2] = True  # Va à 3rd
                self.bases[0] = False
            
            self.bases[1] = True  # Batter to 2nd
            
        elif result == "triple":
            # Tous les coureurs scorent, batter -> 3rd
            runs += sum(self.bases)
            self.bases = [False, False, True]
            
        elif result == "homerun":
            # Tout le monde score
            runs += sum(self.bases) + 1  # +1 pour le frappeur
            self.bases = [False, False, False]
            
        elif result == "walk":
            # Force advance si bases pleines
            if all(self.bases):
                runs += 1
            elif self.bases[0]:  # Runner on 1st
                if self.bases[1]:  # Runner on 2nd aussi
                    if self.bases[2]:  # Bases loaded -> run scores
                        runs += 1
                    else:
                        self.bases[2] = True
                else:
                    self.bases[1] = True
            self.bases[0] = True
            
        elif result in ["ground_out", "fly_out", "strike_out"]:
            self.outs += 1
            
            # Avancement selon type d'out
            if result == "fly_out" and self.outs < 3:  # Sacrifice fly possible
                if self.bases[2]:  # Runner on 3rd
                    runs += 1
                    self.bases[2] = False
                # Runner sur 2nd peut avancer à 3rd (50% chance)
                elif self.bases[1]:
                    if random.random() < 0.50:
                        self.bases[2] = True
                        self.bases[1] = False
                        
            elif result == "ground_out" and self.outs < 3:  # Possible advancement
                # Runner sur 3rd peut scorer (25% chance)
                if self.bases[2]:
                    if random.random() < 0.25:
                        runs += 1
                        self.bases[2] = False
                # Runner sur 2nd peut avancer à 3rd (30% chance)  
                elif self.bases[1]:
                    if random.random() < 0.30:
                        self.bases[2] = True
                        self.bases[1] = False
        
        else:
            print(f"    ERROR: Unhandled result '{result}'")
            
        return runs
    
    def is_inning_over(self):
        return self.outs >= 3

def simulate_inning(lineup_ops, debug=False):
    """Simule une manche complète"""
    state = BaseState()
    runs = 0
    batter_index = 0
    max_batters = 20  # Sécurité contre boucles infinies
    
    if debug:
        print(f"\n--- DÉBUT MANCHE ---")
    
    while not state.is_inning_over() and batter_index < max_batters:
        ops = lineup_ops[batter_index % 9]
        result = simulate_at_bat(ops)
        
        if debug:
            print(f"At-bat {batter_index + 1}: OPS {ops:.3f} -> '{result}' (outs avant: {state.outs})")
        
        runs_this_ab = state.advance_runners(result)
        runs += runs_this_ab
        
        if debug:
            print(f"  Résultat: Bases {state.bases}, Outs: {state.outs}, Runs: +{runs_this_ab} (total: {runs})")
        
        batter_index += 1
        
        if batter_index >= max_batters:
            if debug:
                print(f"WARNING: Manche arrêtée à {max_batters} frappeurs!")
            break
    
    if debug:
        print(f"--- FIN MANCHE: {runs} runs, {state.outs} outs ---")
    
    return runs

def simulate_game(lineup_ops):
    """Simule un match complet (9 manches)"""
    total_runs = 0
    for inning in range(9):
        runs = simulate_inning(lineup_ops)
        total_runs += runs
    return total_runs

def simulate_multiple_games(lineup_ops, num_games=1000):
    """Simule plusieurs matchs et retourne la moyenne"""
    total_runs = 0
    for _ in range(num_games):
        total_runs += simulate_game(lineup_ops)
    return total_runs


# === Test des autres fonctions ===
lineup1 = [0.700, 0.750, 0.800, 0.850, 0.800, 0.750, 0.700, 0.650, 0.600]
lineup2 = [0.900, 0.850, 0.950, 1.000, 0.950, 0.850, 0.800, 0.750, 0.700]
lineup3 = [0.600, 0.650, 0.700, 0.750, 0.700, 0.650, 0.600, 0.550, 0.500]

print("\n=== Test simulate_inning (avec debug) ===")
print(f"Lineup moyen: {simulate_inning(lineup1, debug=True)} runs")

print("\n=== Test simulate_game ===")
print(f"Lineup moyen: {simulate_game(lineup1)} runs")
print(f"Lineup fort: {simulate_game(lineup2)} runs")
print(f"Lineup faible: {simulate_game(lineup3)} runs")

print("\n=== Test simulate_multiple_games (50 matchs) ===")
print(f"Lineup moyen: {simulate_multiple_games(lineup1, 10000):.2f}")
print(f"Lineup fort: {simulate_multiple_games(lineup2, 10000):.2f}")
print(f"Lineup faible: {simulate_multiple_games(lineup3, 10000):.2f}")
