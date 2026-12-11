from ursina import *
from ursina import color as ucolor
from ursina.shaders import lit_with_shadows_shader
import math
import random

app = Ursina()

planet_speed_factor = 1.0  # global speed multiplier

# --- Scale references ---
EARTH_RADIUS = 4
EARTH_ORBIT = 100
EARTH_PERIOD = 60  # seconds for 1 orbit

# Planet size ratios vs Earth
SIZE_RATIOS = {
    'Mercury': 0.38,
    'Venus': 0.95,
    'Earth': 1.0,
    'Moon': 0.27,
    'Mars': 0.53,
    'Jupiter': 11.2,
    'Saturn': 9.4,
    'Uranus': 4.0,
    'Neptune': 3.9,
}

# Orbit distances (compressed)
ORBIT_RADII = {
    'Mercury': 0.39 * EARTH_ORBIT,
    'Venus': 0.72 * EARTH_ORBIT,
    'Earth': EARTH_ORBIT,
    'Mars': 1.52 * EARTH_ORBIT,
    'Jupiter': 5.2 * EARTH_ORBIT,
    'Saturn': 9.58 * EARTH_ORBIT,
    'Uranus': 19.2 * EARTH_ORBIT,
    'Neptune': 30.1 * EARTH_ORBIT,
}

# --- Sun ---
sun = Entity(
    model='sphere',
    scale=EARTH_RADIUS * 25,  # huge compared to planets
    color=color.yellow,
    shader=lit_with_shadows_shader,
    emissive=True
)

sun_light = PointLight(
    parent=sun,
    y=0,
    z=0,
    shadows=True,
    color=color.rgb(255, 240, 200)
)
sun_light.intensity = 1.2

# --- Helpers ---
def orbit_position(a, e, angle):
    """Return x,z along an ellipse using first-order Kepler approximation"""
    E = angle + e * math.sin(angle)
    v = 2 * math.atan2(
        math.sqrt(1+e) * math.sin(E/2),
        math.sqrt(1-e) * math.cos(E/2)
    )
    r = a * (1 - e**2) / (1 + e * math.cos(v))
    return r * math.cos(v), r * math.sin(v)

def rotate_y(v, deg):
    rad = math.radians(deg)
    c,s = math.cos(rad), math.sin(rad)
    return Vec3(v.x*c - v.z*s, v.y, v.x*s + v.z*c)

def rotate_x(v, deg):
    rad = math.radians(deg)
    c,s = math.cos(rad), math.sin(rad)
    return Vec3(v.x, v.y*c - v.z*s, v.y*s + v.z*c)

def create_orbit_mesh(a, e, segments=128, color=color.gray):
    vertices=[]
    indices=[]
    for i in range(segments):
        angle = 2*math.pi*i/segments
        x = a*math.cos(angle)
        z = a*math.sqrt(1-e**2)*math.sin(angle)
        vertices.append(Vec3(x,0,z))
        if i>0: indices.append((i-1,i))
    indices.append((segments-1,0))

    mesh_vertices, mesh_colors, mesh_indices = [],[],[]
    for i0,i1 in indices:
        mesh_vertices.extend([vertices[i0],vertices[i1]])
        mesh_colors.extend([color,color])
        mesh_indices.append((2*i0,2*i0+1,2*i1))
    return Entity(model=Mesh(vertices=mesh_vertices, triangles=mesh_indices, mode='line'), color=color, shader=lit_with_shadows_shader)

# --- Planet class ---
class Planet(Entity):
    def __init__(self, name, a, period, size, color=color.white, e=0.02, has_moon=False, **kwargs):
        super().__init__(model='sphere', scale=size, color=color, shader=lit_with_shadows_shader, **kwargs)
        self.name = name
        self.a = a
        self.e = e
        self.i = random.uniform(0,5)       # small inclinations
        self.node = random.uniform(0,360)
        self.peri = random.uniform(0,360)
        self.angle = random.random() * math.tau
        self.speed = 2*math.pi / period
        self.orbit = create_orbit_mesh(a, e)
        self.orbit.rotation = Vec3(self.i, self.node + self.peri, 0)
        self.parent = self.orbit
        self.rotation_speed = random.uniform(5, 20)
        self.label = Text(parent=self, text=name, y=size*1.5, scale=2, billboard=True)
        if has_moon:
            moon_a = size*3
            moon_period = 10
            moon_size = SIZE_RATIOS['Moon']*EARTH_RADIUS
            self.moon = Planet(name=f"{name}'s Moon", a=moon_a, period=moon_period, size=moon_size, color=ucolor.gray)
            self.moon.parent = self

    def update(self):
        self.angle += self.speed * time.dt * planet_speed_factor
        x,z = orbit_position(self.a, self.e, self.angle)
        self.position = Vec3(x,0,z)
        self.rotation_y += self.rotation_speed * time.dt * planet_speed_factor

class FreeFlyCamera(Entity):
    def __init__(self, speed=100, sensitivity=0.2, follow_distance=40, **kwargs):
        super().__init__()
        camera.parent = self
        camera.position = Vec3(0,0,0)
        camera.rotation = Vec3(0,0,0)
        self.speed = speed
        self.sensitivity = sensitivity
        self.follow_distance = follow_distance
        self.target = None
        self.orbit_angle = Vec2(0, 20)
        mouse.locked = True

        for key, value in kwargs.items():
            setattr(self, key, value)

    def update(self):

        # update orbit angles
        self.orbit_angle.x += mouse.velocity[0] * self.sensitivity * 100
        self.orbit_angle.y -= mouse.velocity[1] * self.sensitivity * 100
        self.orbit_angle.y = clamp(self.orbit_angle.y, -85, 85)

        # ---------- FOLLOW MODE ----------
        if self.target:
            rot = Vec3(self.orbit_angle.y, self.orbit_angle.x, 0)
            offset = Vec3(0, 0, -self.follow_distance)

            self.rotation = rot
            self.position = self.target.world_position + self.rotation * offset
            return

        # ---------- FREE FLY MODE ----------
        self.rotation_y += mouse.velocity[0] * self.sensitivity * 100
        self.rotation_x -= mouse.velocity[1] * self.sensitivity * 100
        self.rotation_x = clamp(self.rotation_x, -90, 90)

        direction = Vec3(
            held_keys['d'] - held_keys['a'],
            held_keys['e'] - held_keys['q'],
            held_keys['w'] - held_keys['s']
        )

        speed = self.speed * (3 if held_keys['shift'] else 1)

        self.position += (self.forward * direction.z +
                        self.right * direction.x +
                        self.up * direction.y) * speed * time.dt

    def input(self, key):
        # Unlock mouse with ESC
        if key == 'escape':
            mouse.locked = not mouse.locked
        if key == 'space':
            self.target = None  # exit follow mode

# --- Input ---
def input(key):
    global planet_speed_factor
    if key=='up arrow': planet_speed_factor *= 1.2
    elif key=='down arrow': planet_speed_factor /= 1.2
    elif key=='r': planet_speed_factor=1.0
    print(f"Speed factor: {planet_speed_factor:.2f}")
    # Follow planets
    if key.isdigit():
        i = int(key) - 1
        if 0 <= i < len(planets):
            cam.target = planets[i]

# --- Create full solar system ---
planets = [
    Planet('Mercury', ORBIT_RADII['Mercury'], period=EARTH_PERIOD*(ORBIT_RADII['Mercury']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Mercury']*EARTH_RADIUS, color=color.yellow.tint(0.3)),
    Planet('Venus', ORBIT_RADII['Venus'], period=EARTH_PERIOD*(ORBIT_RADII['Venus']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Venus']*EARTH_RADIUS, color=color.orange),
    Planet('Earth', ORBIT_RADII['Earth'], period=EARTH_PERIOD, size=SIZE_RATIOS['Earth']*EARTH_RADIUS, 
           color=color.azure, has_moon=True),
    Planet('Mars', ORBIT_RADII['Mars'], period=EARTH_PERIOD*(ORBIT_RADII['Mars']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Mars']*EARTH_RADIUS, color=color.red),
    Planet('Jupiter', ORBIT_RADII['Jupiter'], period=EARTH_PERIOD*(ORBIT_RADII['Jupiter']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Jupiter']*EARTH_RADIUS, color=color.orange, has_moon=True),
    Planet('Saturn', ORBIT_RADII['Saturn'], period=EARTH_PERIOD*(ORBIT_RADII['Saturn']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Saturn']*EARTH_RADIUS, color=color.white),
    Planet('Uranus', ORBIT_RADII['Uranus'], period=EARTH_PERIOD*(ORBIT_RADII['Uranus']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Uranus']*EARTH_RADIUS, color=color.cyan),
    Planet('Neptune', ORBIT_RADII['Neptune'], period=EARTH_PERIOD*(ORBIT_RADII['Neptune']/EARTH_ORBIT)**1.5,
           size=SIZE_RATIOS['Neptune']*EARTH_RADIUS, color=color.blue),
]

cam = FreeFlyCamera(speed=150, sensitivity=0.3)

app.run()
