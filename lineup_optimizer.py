#!/usr/bin/env python3
"""
MLB Lineup Optimization using Hill Climbing Algorithm

Simple implementation to test architecture:
- 1000 points distributed across 9 batting positions
- Each position gets OPS value based on point allocation
- Hill climbing optimizes point distribution to maximize runs
"""

import random
import numpy as np
from typing import List, Tuple


class LineupOptimizer:
    def __init__(self, total_points: int = 1000):
        self.total_points = total_points
        self.positions = 9
        
    def create_random_lineup(self) -> List[int]:
        """Create random distribution of points across 9 positions"""
        # Ensure each position gets at least 50 points, distribute rest randomly
        min_points = 50
        remaining_points = self.total_points - (min_points * self.positions)
        
        lineup = [min_points] * self.positions
        
        # Randomly distribute remaining points
        for _ in range(remaining_points):
            pos = random.randint(0, self.positions - 1)
            lineup[pos] += 1
            
        return lineup
    
    def points_to_ops(self, points: int) -> float:
        """Convert points to OPS value (simple linear mapping)"""
        # Map 50-200 points to 0.500-1.200 OPS
        min_ops, max_ops = 0.500, 1.200
        min_points, max_points = 50, 200
        
        # Clamp points to valid range
        points = max(min_points, min(points, max_points))
        
        # Linear interpolation
        ops = min_ops + (points - min_points) * (max_ops - min_ops) / (max_points - min_points)
        return round(ops, 3)
    
    def simulate_game(self, lineup: List[int]) -> float:
        """Simple simulation: runs = sum of position_weight * OPS"""
        # Position weights (rough approximation of run contribution by batting order)
        position_weights = [1.1, 0.9, 1.2, 1.3, 1.2, 1.0, 0.9, 0.8, 0.7]
        
        total_runs = 0.0
        for pos, points in enumerate(lineup):
            ops = self.points_to_ops(points)
            contribution = position_weights[pos] * ops
            total_runs += contribution
            
        return round(total_runs, 3)
    
    def get_neighbors(self, lineup: List[int]) -> List[List[int]]:
        """Generate neighbor lineups by moving points between positions"""
        neighbors = []
        
        for i in range(self.positions):
            for j in range(self.positions):
                if i != j and lineup[i] > 50:  # Ensure minimum points remain
                    # Move 5 points from position i to position j
                    neighbor = lineup.copy()
                    neighbor[i] -= 5
                    neighbor[j] += 5
                    neighbors.append(neighbor)
                    
        return neighbors
    
    def hill_climb(self, max_iterations: int = 1000) -> Tuple[List[int], float, List[float]]:
        """Hill climbing optimization"""
        current_lineup = self.create_random_lineup()
        current_score = self.simulate_game(current_lineup)
        
        score_history = [current_score]
        
        for iteration in range(max_iterations):
            neighbors = self.get_neighbors(current_lineup)
            
            if not neighbors:
                break
                
            # Find best neighbor
            best_neighbor = None
            best_score = current_score
            
            for neighbor in neighbors:
                score = self.simulate_game(neighbor)
                if score > best_score:
                    best_neighbor = neighbor
                    best_score = score
            
            # Move to best neighbor if it improves score
            if best_neighbor is not None:
                current_lineup = best_neighbor
                current_score = best_score
                score_history.append(current_score)
            else:
                # No improvement found, reached local optimum
                break
                
        return current_lineup, current_score, score_history
    
    def print_lineup(self, lineup: List[int]):
        """Pretty print lineup with OPS values"""
        print("Position | Points | OPS")
        print("-" * 25)
        for pos, points in enumerate(lineup, 1):
            ops = self.points_to_ops(points)
            print(f"    {pos}    |  {points:3d}   | {ops:.3f}")
        print("-" * 25)
        print(f"Total: {sum(lineup)} points")
        print(f"Simulated runs: {self.simulate_game(lineup):.3f}")


def main():
    """Test the lineup optimizer"""
    optimizer = LineupOptimizer()
    
    print("=== MLB Lineup Optimizer - Hill Climbing Test ===\n")
    
    # Run optimization
    best_lineup, best_score, history = optimizer.hill_climb(max_iterations=500)
    
    print("OPTIMIZATION COMPLETE!\n")
    print(f"Iterations: {len(history)}")
    print(f"Initial score: {history[0]:.3f}")
    print(f"Final score: {best_score:.3f}")
    print(f"Improvement: {best_score - history[0]:.3f}\n")
    
    print("OPTIMAL LINEUP:")
    optimizer.print_lineup(best_lineup)


if __name__ == "__main__":
    main()