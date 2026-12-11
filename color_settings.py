from ursina import color
# from gradient import Gradient

class ColorSettings:
    def __init__(self, planet_color=color.green):
        self.planet_color = planet_color

# class ColorSettings:
#     def __init__(self):
#         self.gradient = Gradient([
#             (0.0, color.rgb32(20, 40, 120)),   # deep ocean
#             (0.3, color.rgb32(70, 160, 220)),  # shallow ocean
#             (0.35, color.rgb32(240, 220, 130)),# beach
#             (0.5, color.rgb32(50, 160, 80)),   # grass
#             (0.7, color.rgb32(100, 100, 100)), # mountain
#             (1.0, color.white),              # snow
#         ])
