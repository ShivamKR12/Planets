# noise_filter_factory.py
from simple_noise_filter import SimpleNoiseFilter
from rigid_noise_filter import RigidNoiseFilter

class NoiseFilterFactory:
    @staticmethod
    def create(settings):
        if settings.filter_type == 'simple':
            return SimpleNoiseFilter(settings.simple)
        if settings.filter_type == 'rigid':
            return RigidNoiseFilter(settings.rigid)
        return None
