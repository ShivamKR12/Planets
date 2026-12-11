# noise_settings.py
from ursina import Vec3

class SimpleNoiseSettings:
    def __init__(self):
        self.num_layers = 4
        self.strength = 1
        self.base_roughness = 1
        self.roughness = 2
        self.persistence = 0.5
        self.min_value = 0
        self.center = Vec3(0,0,0)
        self.seed = 0

class RigidNoiseSettings(SimpleNoiseSettings):
    def __init__(self):
        super().__init__()
        self.weight_multiplier = 0.8

class NoiseLayer:
    def __init__(self):
        self.enabled = True
        self.use_first_layer_as_mask = False
        self.filter_type = 'simple'
        self.simple = SimpleNoiseSettings()
        self.rigid = RigidNoiseSettings()
