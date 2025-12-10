from PrimeField import *
from MatrixRing import *
from LightBoardStatistics import *


class LightBoardAttributes:
    def __init__(self, num_rows=10,
                 num_cols=10,
                 num_states=2,
                 board_states=None,
                 board_rule=None,
                 board_statistics=None):

        self.num_rows = num_rows  # Number of rows in a board
        self.num_cols = num_cols  # Number of columns in a board
        self.num_states = num_states  # Number of states of a board
        # States of board modulo num_states as a matrix with dimensions num_rows, num_cols
        if board_states is None:
            self.board_states = Matrix.const(self.num_rows, self.num_cols, PrimeField(self.num_states),
                                             self.num_states - 1)
        else:
            self.board_states = board_states

        if board_rule is None:
            self.board_rule = LightBoardAttributes.defaultrule(self.num_rows, self.num_cols, PrimeField(num_states))
        else:
            self.board_rule = board_rule  # Rule of board modulo num_states

        if board_statistics is not None:
            self.board_statistics = board_statistics.copyboardstatistics()
        else:
            self.board_statistics = BoardStatistics(num_rows=num_rows,
                                                    num_cols=num_cols,
                                                    board_states=self.board_states,
                                                    board_rule=self.board_rule)

    def copylightboardattributes(self):
        copiedrule = []
        for i in range(len(self.board_rule)):
            copiedrule.append([])
            for j in range(len(self.board_rule[0])):
                copiedrule[i].append(self.board_rule[i][j].copymatrix())

        return LightBoardAttributes(self.num_rows,
                                    self.num_cols,
                                    self.num_states,
                                    self.board_states.copymatrix(),
                                    copiedrule,
                                    self.board_statistics.copyboardstatistics())

    def ruletomatrix(self):  # Returns the rule as a single matrix
        rulematrix = []
        for c in range(len(self.board_rule[0])):
            for r in range(len(self.board_rule)):
                if r == 0 and c == 0:  # For the first term, convert the matrix in the upper left
                    # corner of rule to a column vector
                    rulematrix = Matrix.matrixtocolvector(self.board_rule[0][0])
                # For the rest of the terms, repeatedly join together entries of rule proceeding
                # down the columns first and then to the right after converting them to column
                # vectors.
                else:
                    rulematrix = Matrix.hjoin(rulematrix, Matrix.matrixtocolvector(self.board_rule[r][c]))
        return rulematrix

    @staticmethod
    def copyrule(ruletocopy):  # If there are m rows and n columns, ruletocopy is a 2m-1 x 2n-1 matrix of
        # elements of the finite field F_p where p is the number of states. To form the rule R for the lights out
        # board, the i, j entry of R is the submatrix of r ending at (2m-2-i, 2n-2-j) and starting at
        # (m-1-i, n-1-j).
        m = int((len(ruletocopy.entries) + 1) / 2)  # Variable representing the number of rows of the returned rule
        n = int(
            (len(ruletocopy.entries[0]) + 1) / 2)  # Variable representing the number of columns of the returned rule
        rule = []  # Rule we wish to return
        rowrule = []  # A temporary placeholder which collects all matrices in a row of rule
        # Creates the rule
        for r in range(m):
            for c in range(n):
                # Adding rule at light with indices (r,c) to rowrule.
                rowrule.append(Matrix.submatrix(ruletocopy, m - r, n - c, 2 * m - 1 - r, 2 * n - 1 - c))
            rule.append(rowrule)  # Adding rowrule to rule
            rowrule = []
        return rule  # Returns the required rule

    @staticmethod
    def defaultrule(m, n, f):  # Returns the default rule when there are m rows and n columns
        m1 = 2 * m - 1
        n1 = 2 * n - 1
        defruletocopyrow = []  # A row of the rule which will be copied to all lights
        defruletocopyentries = []  # The rule which will be copied to all lights
        for r in range(m1):
            for c in range(n1):
                # These are the locations of the three, four, or five lights whose states will be changed
                if ([r, c] == [m - 2, n - 1] or [r, c] == [m - 1, n - 2] or [r, c] == [m - 1, n - 1]
                        or [r, c] == [m, n - 1] or [r, c] == [m - 1, n]):
                    defruletocopyrow.append(1)
                else:
                    defruletocopyrow.append(0)
            defruletocopyentries.append(defruletocopyrow)
            defruletocopyrow = []
        defruletocopy = Matrix(defruletocopyentries, f)  # Creates matrix which will be
        # copied to create the default rule
        defrule = LightBoardAttributes.copyrule(defruletocopy)  # Creates the default rule to be returned.
        return defrule