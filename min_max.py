# min_max.py

class MinMax:
    def __init__(self):
        self.min = float('inf')
        self.max = float('-inf')

    def add(self, v):
        if v < self.min:
            self.min = v
        if v > self.max:
            self.max = v
