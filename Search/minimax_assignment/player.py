#!/usr/bin/env python3
import random
import math
import time

from fishing_game_core.game_tree import Node
from fishing_game_core.player_utils import PlayerController
from fishing_game_core.shared import ACTION_TO_STR


class PlayerControllerHuman(PlayerController):
    def player_loop(self):
        """
        Function that generates the loop of the game. In each iteration
        the human plays through the keyboard and send
        this to the game through the sender. Then it receives an
        update of the game through receiver, with this it computes the
        next movement.
        :return:
        """

        while True:
            # send message to game that you are ready
            msg = self.receiver()
            if msg["game_over"]:
                return
            
class SearchTimeout(Exception):
    """raised when time limit exceeded
    """
    pass


class PlayerControllerMinimax(PlayerController):

    def __init__(self):
        super(PlayerControllerMinimax, self).__init__()

    def player_loop(self):
        """
        Main loop for the minimax next move search.
        :return:
        """

        # Generate first message (Do not remove this line!)
        first_msg = self.receiver()

        while True:
            msg = self.receiver()

            # Create the root node of the game tree
            node = Node(message=msg, player=0)

            # Possible next moves: "stay", "left", "right", "up", "down"
            #best_move = self.search_best_next_move(node, 3, time.time(), 10)
            best_move = self.iterative_deepening_search(initial_tree_node=node, depth = 1000)

            # Execute next action
            self.sender({"action": best_move, "search_time": None})

    def iterative_deepening_search(self, initial_tree_node, depth):
        start_time = time.time()
        max_time = self.settings.time_threshold * 0.9
        best_move = "stay"      # backup for bad errors

        for i in range(1, depth):
            if time.time() - start_time >= max_time:
                break
            try:
                current_move = self.search_best_next_move(initial_tree_node, i, start_time, max_time)
                best_move = current_move
            except SearchTimeout:

                #print("except in iterative sending " + str(i))
                break  # return last completed move
        #print(f'best move: {best_move}')
        return best_move

    def search_best_next_move(self, initial_tree_node, depth, start_time, max_time):
        """
        Use minimax with alpha-beta pruning to find best possible next move for player 0 (green boat)
        :param initial_tree_node: Initial game tree node
        :return: either "stay", "left", "right", "up" or "down"
        """

        max_depth = depth
        initial_tree_node.compute_and_get_children()

        best_value = -1000
        best_move = None
        for child in initial_tree_node.children:
            if time.time() - start_time >= max_time:                # extra timeout check
                raise SearchTimeout
            value = self.alphabeta(child, max_depth-1, -float("inf"), float("inf"), start_time, max_time)      # depth-1 gives end point when depth = 0
            if value > best_value:
                best_value = value
                best_move = child.move

        return ACTION_TO_STR[best_move]
    
    def alphabeta(self, node, depth, alpha, beta, start_time, max_time):
        if time.time() - start_time >= max_time:
            raise SearchTimeout
        
        if depth == 0:
            return self.advanced_evaluation(node.state)
        
        children = node.compute_and_get_children()

        if not children:
            return self.advanced_evaluation(node.state)
        player = node.state.player

        if player == 0:
            value = -float("inf")
            for child in children:
                value = max(value, self.alphabeta(child, depth-1, alpha, beta, start_time, max_time))
                alpha = max(alpha, value)
                if beta <= alpha:                       # if min can force value beta which is worse than computed alpha temrinate branch
                    break
            return value
        
        else:
            value = float("inf")
            for child in children:
                value = min(value, self.alphabeta(child, depth-1, alpha, beta, start_time, max_time))
                beta = min(beta, value)
                if beta <= alpha:
                    break
            return value
    

    def advanced_evaluation(self, state):

        score_a, score_b = state.get_player_scores()
        hook_positions = state.get_hook_positions()
        fish_positions = state.get_fish_positions()
        fish_scores = state.get_fish_scores()

        eval_score = score_a - score_b

        for fish_id, fish_pos in fish_positions.items():
            value = fish_scores[fish_id]

            for player_index in [0, 1]:
                hook_pos = hook_positions[player_index]
                distance = abs(hook_pos[0] - fish_pos[0]) + abs(hook_pos[1] - fish_pos[1])
                if distance == 0:
                    contribution = 2*value
                else:
                    contribution = value / distance

                if player_index == 0:
                    eval_score = eval_score + contribution
                else:
                    eval_score = eval_score - contribution


        return eval_score