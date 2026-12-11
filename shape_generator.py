# shape_generator.py
from noise_filter_factory import NoiseFilterFactory
from min_max import MinMax

class ShapeGenerator:
    def __init__(self, settings):
        self.settings = settings
        self.elevation_minmax = MinMax()
        self.noise_filters = [
            NoiseFilterFactory.create(layer)
            for layer in settings.noise_layers
        ]

    def calculate_point_on_planet(self, point):
        elevation = 0

        if self.noise_filters:
            first_layer_value = (
                self.noise_filters[0].evaluate(point)
                if self.settings.noise_layers[0].enabled
                else 0
            )
            elevation += first_layer_value

        for i in range(1, len(self.noise_filters)):
            layer = self.settings.noise_layers[i]
            if not layer.enabled:
                continue

            mask = first_layer_value if layer.use_first_layer_as_mask else 1
            elevation += self.noise_filters[i].evaluate(point) * mask

        self.elevation_minmax.add(elevation)
        return point * self.settings.radius * (1 + elevation)
