from ursina import *
from ursina.lights import DirectionalLight
from planet import Planet
from planet_ui import PlanetUI

app = Ursina()

planet = Planet(
    resolution=32,
    radius=2,
    position=(0,0,0)
)

PlanetUI(planet)

EditorCamera(z = -50)
sun = DirectionalLight(shadows=True, shadows_resolution=(1024, 1024))
sun.look_at(planet)
Sky()

app.run()
