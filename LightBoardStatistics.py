from MatrixRing import *

class BoardStatistics:
    def __init__(self,
                 num_rows = None,
                 num_cols = None,
                 board_states = None,
                 board_rule = None,
                 board_sys = None,
                 null_rank = None,
                 rule_rank = None,
                 board_solution = None,
                 copy=False):
        if not copy:
            sysmatrix = Matrix.hjoin(BoardStatistics.ruletomatrix(board_rule), Matrix.matrixtocolvector(board_states))
            self.board_sys = Matrix.RREF(sysmatrix, sysmatrix.cols - 1)
            self.null_rank = Matrix.numzerorows(Matrix.submatrix(self.board_sys, 1, 1, sysmatrix.rows, sysmatrix.cols - 1))
            self.rule_rank = self.board_sys.rows - self.null_rank
            self.board_solution = None
            board_sol= Matrix.solverref(self.board_sys)
            if board_sol is not None:
                board_sol = Matrix.colvectortomatrix(board_sol, num_rows, num_cols)
                self.board_solution = Matrix.scale(board_sol, -1)
        else:
            self.board_sys = board_sys
            self.null_rank = null_rank
            self.rule_rank = rule_rank
            self.board_solution = board_solution

    def copyboardstatistics(self):
        return BoardStatistics(board_sys=self.board_sys.copymatrix(),
                               null_rank=self.null_rank,
                               rule_rank=self.rule_rank,
                               board_solution=self.board_solution,
                               copy=True)

    @staticmethod
    def ruletomatrix(rule):  # Returns the rule as a single matrix
        rulematrix = None
        for c in range(len(rule[0])):
            for r in range(len(rule)):
                if r == 0 and c == 0:  # For the first term, convert the matrix in the upper left
                    # corner of rule to a column vector
                    rulematrix = Matrix.matrixtocolvector(rule[0][0])
                # For the rest of the terms, repeatedly join together entries of rule proceeding
                # down the columns first and then to the right after converting them to column
                # vectors.
                else:
                    rulematrix = Matrix.hjoin(rulematrix, Matrix.matrixtocolvector(rule[r][c]))
        return rulematrix