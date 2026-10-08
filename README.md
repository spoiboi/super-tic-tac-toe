# Super Tic Tac Toe Solver
CSCE 476 Final Project | Applying Adversrial Minimax (with alpha/beta pruning) 
By: Noah Bearden, Owen Addision, Zoe Kerchal

## What is Super Tic Tac Toe?

## Implementation Detail
We create a class called ttt that is a tictactoe game in and of itself, with a state that can be updated over time.
We then build a small minimax evaluator that cna find the bets move of ttt
We then make a super_ttt class that is a super_ttt game, and array of ttt games. 
We then make a big mnimax evaluator that can find the best moves of super_ttt and its smaller games (we will not resuse the small minimax evalutor here)