# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a data-driven MLB lineup optimization system that learns optimal player profiles for each batting position to maximize collective contribution (runs, win expectancy, etc.). **This project serves as a learning opportunity to understand optimization bots and machine learning model development.**

The system:
- Uses machine learning to analyze player performance data
- Simulates and tests different lineup combinations without theoretical assumptions
- Runs multiple models in parallel to explore different optimization objectives
- Adapts to new performance data over time

## Architecture

The system is designed around three core components:

1. **Data Pipeline**: Ingests and processes MLB historical data, player statistics, and game situations
2. **Optimization Engine**: Hill climbing algorithm that iteratively improves lineup configurations, with multiple instances running in parallel for different objectives
3. **Simulation Framework**: Tests lineup combinations and validates model predictions against historical outcomes

## Key Objectives

- **Runs Maximization**: Traditional offensive optimization
- **Win Expectancy**: Context-aware optimization based on game situations  
- **Sequence Optimization**: Maximizing effectiveness of batting order sequences
- **Multi-dimensional Analysis**: Exploring different definitions of "ideal batter" per position

## Development Approach

### Learning-First Methodology
- **Start Simple**: Begin with simulated player statistics rather than real data
- **Core Stats**: Use fundamental metrics (OBP, SLG, AVG, K rate, running value) for initial modeling
- **Iterative Development**: Build understanding of optimization techniques before adding complexity
- **Educational Focus**: Each component should teach optimization and ML concepts

### Simulation Strategy
Initial development uses synthetic player profiles based on:
- **On-Base Percentage (OBP)**: Getting on base frequency
- **Slugging Percentage (SLG)**: Power/extra-base hitting ability  
- **Batting Average (AVG)**: Contact hitting consistency
- **Strikeout Rate (K%)**: Contact skills and plate discipline
- **Running Value**: Base-stealing and advancement ability

This approach allows rapid prototyping and experimentation without data acquisition complexity.

### Optimization Algorithm
**Hill Climbing Implementation:**
- Start with random lineup configuration
- Generate neighbor solutions by swapping players between positions
- Evaluate each neighbor using simulation-based fitness function
- Move to best neighbor if it improves the objective
- Repeat until local optimum is reached
- Use multiple restarts to escape local optima and explore different regions

**Improvement Threshold Calibration:**
The algorithm uses a statistically-derived threshold of **~0.08 runs/match** (≈1σ) to distinguish genuine improvements from simulation noise. This threshold was determined through variance analysis:

- Simulated the same lineup 500 times with 500 games each
- Measured natural variance in simulation results (≈0.08 runs/match standard deviation)
- Selected 1 standard deviation (68% confidence) as improvement threshold
- Balances exploration (accepts meaningful improvements) vs exploitation (rejects noise)
- Combined with patience mechanism (10 iterations) to prevent premature convergence

This approach is more principled than arbitrary thresholds and adapts to the inherent randomness of the simulation framework.

## Development Philosophy

- No a priori assumptions about traditional roles (speed in 1st, power in 4th, etc.)
- Models should evolve with new data
- Parallel model exploration to capture different strategic approaches
- Data-driven decision making over conventional baseball wisdom