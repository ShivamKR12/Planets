from ursina import lerp

class Gradient:
    def __init__(self, stops):
        """
        stops: list of (t, color) where t ∈ [0,1]
        """
        self.stops = sorted(stops, key=lambda s: s[0])

    def evaluate(self, t):
        t = max(0.0, min(1.0, t))

        for i in range(len(self.stops) - 1):
            t0, c0 = self.stops[i]
            t1, c1 = self.stops[i + 1]

            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                return lerp(c0, c1, f)

        return self.stops[-1][1]
