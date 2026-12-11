# simple_noise_filter.py
from opensimplex import OpenSimplex
from noise_filter_base import INoiseFilter

class SimpleNoiseFilter(INoiseFilter):
    def __init__(self, settings):
        self.settings = settings
        self.noise = OpenSimplex(seed=settings.seed)

    def evaluate(self, point):
        value = 0.0
        frequency = self.settings.base_roughness
        amplitude = 1.0

        for _ in range(self.settings.num_layers):
            n = self.noise.noise3(
                point.x * frequency + self.settings.center.x,
                point.y * frequency + self.settings.center.y,
                point.z * frequency + self.settings.center.z,
            )
            value += (n + 1) * 0.5 * amplitude
            frequency *= self.settings.roughness
            amplitude *= self.settings.persistence

        value = max(0.0, value - self.settings.min_value)
        return value * self.settings.strength
