# rigid_noise_filter.py
from opensimplex import OpenSimplex
from noise_filter_base import INoiseFilter

class RigidNoiseFilter(INoiseFilter):
    def __init__(self, settings):
        self.settings = settings
        self.noise = OpenSimplex(seed=settings.seed)

    def evaluate(self, point):
        noise_value = 0
        frequency = self.settings.base_roughness
        amplitude = 1
        weight = 1

        for _ in range(self.settings.num_layers):
            v = self.noise.noise3(
                point.x * frequency + self.settings.center.x,
                point.y * frequency + self.settings.center.y,
                point.z * frequency + self.settings.center.z
            )

            v = 1 - abs(v)
            v *= v
            v *= weight

            weight = max(0, min(1, v * self.settings.weight_multiplier))

            noise_value += v * amplitude
            frequency *= self.settings.roughness
            amplitude *= self.settings.persistence

        noise_value = max(0, noise_value - self.settings.min_value)
        return noise_value * self.settings.strength
