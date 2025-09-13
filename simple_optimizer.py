# MLB Lineup Optimizer avec Hill Climbing
import matplotlib.pyplot as plt
from simulation import simulate_multiple_games, create_random_lineup

"""
RÉFLEXION SUR L'APPRENTISSAGE:

Pour qu'un modèle "apprenne" vraiment quels frappeurs améliorer, il faut:

1. FEEDBACK POSITIONNEL: Ne pas juste avoir "runs totaux" mais comprendre 
   l'impact de chaque position. Solutions possibles:
   - Calculer la "contribution marginale" de chaque position
   - Simuler avec/sans chaque joueur pour mesurer impact
   - Utiliser des métriques comme WPA (Win Probability Added) par position

2. CONTEXTE SITUATIONNEL: Le modèle devrait apprendre que:
   - Position 1: OBP plus important (créer opportunités)
   - Position 4: RBI situations (coureurs en position de scorer)  
   - Position 8-9: Moins critique, budget OPS peut être réduit

3. MÉTRIQUES D'APPRENTISSAGE:
   - Runs créés par position
   - Situations de scoring par position  
   - Corrélation position-performance dans différents contextes

4. ALGORITHMES PLUS SOPHISTIQUÉS:
   - Gradient descent sur contribution de chaque position
   - Reinforcement learning avec reward par position
   - Analyse de sensibilité position par position

Pour l'instant: Hill climbing simple qui optimise le total runs seulement.
"""

def get_neighbors(lineup, step=0.020):
    """Génère les lineups voisins en transférant de l'OPS entre positions"""
    neighbors = []
    
    for i in range(9):
        for j in range(9):
            if i != j and lineup[i] > 0.520:  # Garde marge pour step
                neighbor = lineup.copy()
                neighbor[i] -= step
                neighbor[j] += step
                neighbor[j] = min(neighbor[j], 1.200)  # Cap maximum
                neighbors.append(neighbor)
    
    return neighbors

def hill_climb_lineup(initial_lineup=None, max_iterations=500, num_games=10000, patience=10, min_improvement=0.04):
    """Hill climbing pour optimiser un lineup avec patience et seuil d'amélioration"""
    if initial_lineup is None:
        current_lineup = create_random_lineup()
    else:
        current_lineup = initial_lineup.copy()
    
    current_score = simulate_multiple_games(current_lineup, num_games)
    history = [current_score]
    no_significant_improvement_count = 0
    print(f"Score initial: {current_score:.2f}")
    
    for iteration in range(max_iterations):
        neighbors = get_neighbors(current_lineup)
        best_neighbor = None
        best_score = current_score
        
        print(f"Itération {iteration + 1}: Testing {len(neighbors)} neighbors...")
        
        for neighbor in neighbors:
            score = simulate_multiple_games(neighbor, num_games)
            if score > best_score:
                best_neighbor = neighbor
                best_score = score
        
        if best_neighbor is not None:
            improvement = best_score - current_score
            
            runs_per_match = improvement / num_games
            
            if runs_per_match >= min_improvement:
                print(f"  ✓ Amélioration significative: {current_score:.2f} → {best_score:.2f} (+{runs_per_match:.3f} runs/match, +{improvement:.0f} runs total)")
                current_lineup = best_neighbor
                current_score = best_score
                history.append(current_score)
                no_significant_improvement_count = 0  # Reset patience
            else:
                no_significant_improvement_count += 1
                print(f"  ~ Amélioration mineure: +{runs_per_match:.4f} runs/match, +{improvement:.0f} runs total < seuil ({no_significant_improvement_count}/{patience})")
        else:
            no_significant_improvement_count += 1
            print(f"  ✗ Pas d'amélioration ({no_significant_improvement_count}/{patience})")
            
        if no_significant_improvement_count >= patience:
            print(f"  🛑 ARRÊT après {patience} itérations sans amélioration significative (>{min_improvement:.2f})")
            break
    
    print(f"Optimisation terminée: {len(history)} améliorations significatives")
    return current_lineup, current_score, history

# Optimisation avec patience
initial_lineup = create_random_lineup()
optimal_lineup, final_score, score_history = hill_climb_lineup(initial_lineup, patience=10, min_improvement=0.08)

print(f"\n=== RÉSULTATS FINAUX ===")
print(f"Lineup initial: {initial_lineup}")
print(f"Lineup optimal: {[round(x, 3) for x in optimal_lineup]}")
print(f"Score final: {final_score:.2f}")
print(f"Améliorations: {len(score_history)} itérations")

# Graphique de l'évolution du score
plt.figure(figsize=(10, 6))
plt.plot(range(len(score_history)), score_history, 'b-o', linewidth=2, markersize=4)
plt.title('Évolution du Score - Hill Climbing Optimization', fontsize=14)
plt.xlabel('Itération')
plt.ylabel('Score (Runs)')
plt.grid(True, alpha=0.3)


