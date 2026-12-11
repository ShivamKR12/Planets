from ursina import Vec4
from panda3d.core import PNMImage, Texture

class ColorGenerator:
    def __init__(self, settings):
        self.settings = settings
        self.texture = None
        self.resolution = 128

    def update_settings(self):
        img = PNMImage(self.resolution, 1)

        for x in range(self.resolution):
            t = x / (self.resolution - 1)
            c = self.settings.gradient.evaluate(t)

            # Panda3D expects floats 0–1
            img.setXel(x, 0, c.r, c.g, c.b)

        if self.texture is None:
            self.texture = Texture()
        self.texture.load(img)

    def update_elevation(self, entity, elevation_minmax):
        entity.set_shader_input(
            'elevation_minmax',
            Vec4(elevation_minmax.min, elevation_minmax.max, 0, 0)
        )
        entity.set_shader_input('gradient_tex', self.texture)
