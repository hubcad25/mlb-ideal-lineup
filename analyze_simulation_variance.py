# Analyse de la variance des simulations pour déterminer un seuil d'amélioration approprié
import numpy as np
import matplotlib.pyplot as plt
from simulation import simulate_multiple_games, create_random_lineup

def analyze_simulation_variance(lineup, num_games=10000, num_runs=500):
    """
    Analyse la variance des simulations pour un lineup donné
    
    Args:
        lineup: Configuration de lineup à tester
        num_games: Nombre de matchs par simulation
        num_runs: Nombre de fois qu'on répète la simulation
    
    Returns:
        dict avec statistiques de variance
    """
    print(f"Analyzing variance for lineup: {[round(x, 3) for x in lineup]}")
    print(f"Running {num_runs} simulations of {num_games} games each...")
    
    scores = []
    for run in range(num_runs):
        if (run + 1) % 50 == 0:
            print(f"  Progress: {run + 1}/{num_runs} simulations completed")
        
        score = simulate_multiple_games(lineup, num_games)
        scores.append(score)
    
    scores = np.array(scores)
    
    # Calcul des deltas par rapport à la moyenne
    mean_score = np.mean(scores)
    deltas = scores - mean_score
    
    # Statistiques
    stats = {
        'mean': mean_score,
        'std': np.std(scores),
        'min': np.min(scores),
        'max': np.max(scores),
        'range': np.max(scores) - np.min(scores),
        'deltas': deltas,
        'scores': scores
    }
    
    return stats

def analyze_single_lineup(num_games=500, num_runs=500):
    """Analyse la variance pour un seul lineup aléatoire"""
    
    print("=== ANALYSE DE VARIANCE DES SIMULATIONS ===\n")
    
    lineup = create_random_lineup()
    stats = analyze_simulation_variance(lineup, num_games, num_runs)
    
    print(f"Moyenne: {stats['mean']:.2f}")
    print(f"Écart-type: {stats['std']:.3f}")
    print(f"Range: {stats['range']:.2f} (min: {stats['min']:.2f}, max: {stats['max']:.2f})")
    
    # Analyse des deltas (en runs par match)
    deltas = stats['deltas']
    deltas_per_match = deltas / num_games
    global_std = np.std(deltas_per_match)
    
    print(f"\n=== ANALYSE DES DELTAS (runs/match) ===")
    print(f"Écart-type des deltas: {global_std:.4f} runs/match")
    print(f"95% des deltas sont dans [-{1.96*global_std:.4f}, {1.96*global_std:.4f}] runs/match")
    print(f"99% des deltas sont dans [-{2.58*global_std:.4f}, {2.58*global_std:.4f}] runs/match")
    
    # Pourquoi c'est symétrique ? 
    print(f"\n=== POURQUOI SYMÉTRIQUE ? ===")
    print(f"C'est normal ! Les deltas sont par définition centrés sur 0 (écart vs moyenne)")
    print(f"La variance vient du hasard de la simulation, donc distribution normale")
    
    # Recommandations de seuils
    print(f"\n=== RECOMMANDATIONS DE SEUILS ===")
    
    # Seuil simple : 1 écart-type
    threshold_1sigma = global_std
    print(f"Seuil 1σ (68% confiance): {threshold_1sigma:.4f} runs/match")
    
    # Seuil pour être significatif à 95%
    threshold_95 = 1.96 * global_std
    print(f"Seuil 95% confiance: {threshold_95:.4f} runs/match")
    
    # Seuil pour être significatif à 99%
    threshold_99 = 2.58 * global_std
    print(f"Seuil 99% confiance: {threshold_99:.4f} runs/match")
    
    # Seuils pratiques
    practical_thresholds = [0.01, 0.02, 0.05, 0.1]
    print(f"\nComparaison avec seuils pratiques:")
    for threshold in practical_thresholds:
        significance = threshold / global_std
        print(f"  {threshold:.2f} runs/match: {significance:.1f}σ")
    
    return stats, deltas_per_match, global_std

def plot_variance_analysis(lineup_stats, all_deltas, global_std):
    """Crée des graphiques pour visualiser la variance"""
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Distribution des deltas globaux
    ax1.hist(all_deltas, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    ax1.axvline(0, color='red', linestyle='--', label='Moyenne')
    ax1.axvline(1.96*global_std, color='orange', linestyle='--', label='95% confiance')
    ax1.axvline(-1.96*global_std, color='orange', linestyle='--')
    ax1.set_xlabel('Delta vs Moyenne (runs)')
    ax1.set_ylabel('Fréquence')
    ax1.set_title('Distribution des Deltas - Toutes Simulations')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Écarts-types par lineup
    std_values = [stats['std'] for stats in lineup_stats]
    ax2.bar(range(len(std_values)), std_values, color='lightcoral', alpha=0.7)
    ax2.axhline(global_std, color='red', linestyle='--', label=f'Moyenne globale: {global_std:.3f}')
    ax2.set_xlabel('Lineup #')
    ax2.set_ylabel('Écart-type')
    ax2.set_title('Écart-type par Lineup')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. Box plot des scores par lineup
    scores_by_lineup = [stats['scores'] for stats in lineup_stats]
    ax3.boxplot(scores_by_lineup, labels=[f'L{i+1}' for i in range(len(lineup_stats))])
    ax3.set_xlabel('Lineup')
    ax3.set_ylabel('Score (runs)')
    ax3.set_title('Distribution des Scores par Lineup')
    ax3.grid(True, alpha=0.3)
    
    # 4. Seuils recommandés
    thresholds = [0.01, 0.02, 0.05, 0.1]
    significance_levels = [(t * 10000) / global_std for t in thresholds]
    
    colors = ['red' if s < 1.96 else 'orange' if s < 2.58 else 'green' for s in significance_levels]
    bars = ax4.bar([f'{t:.2f}' for t in thresholds], significance_levels, color=colors, alpha=0.7)
    
    ax4.axhline(1.96, color='orange', linestyle='--', label='95% confiance (1.96σ)')
    ax4.axhline(2.58, color='green', linestyle='--', label='99% confiance (2.58σ)')
    ax4.set_xlabel('Seuil (runs/match)')
    ax4.set_ylabel('Niveau de Signification (σ)')
    ax4.set_title('Signification Statistique des Seuils')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    # Annotations
    for bar, sig in zip(bars, significance_levels):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                f'{sig:.1f}σ', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # Analyse principale
    stats, deltas_per_match, global_std = analyze_single_lineup(num_games=500, num_runs=500)
    
    # Graphique en runs par match
    plt.figure(figsize=(10, 6))
    plt.hist(deltas_per_match, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    plt.axvline(0, color='red', linestyle='--', label='Moyenne')
    plt.axvline(1.96*global_std, color='orange', linestyle='--', label='95% confiance')
    plt.axvline(-1.96*global_std, color='orange', linestyle='--')
    plt.xlabel('Delta vs Moyenne (runs/match)')
    plt.ylabel('Fréquence')
    plt.title('Distribution des Deltas - 500 simulations de 500 matchs')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()
