from noise_settings import NoiseLayer

class ShapeSettings:
    def __init__(self, radius=1.0):
        self.radius = radius
        self.noise_layers = [
            NoiseLayer(),  # continents
            NoiseLayer(),  # mountains
        ]
