from ursina import *
from ursina.shaders.lit_with_shadows_shader import lit_with_shadows_shader
from terrain_face import TerrainFace
from shape_settings import ShapeSettings
from color_settings import ColorSettings
from shape_generator import ShapeGenerator
# from color_generator import ColorGenerator
from min_max import MinMax

# planet_shader = Shader.load(
#     Shader.GLSL,
#     vertex='''
#     #version 330

#     uniform mat4 p3d_ModelViewProjectionMatrix;
#     in vec4 p3d_Vertex;
#     out float v_height;

#     void main() {
#         v_height = length(p3d_Vertex.xyz);
#         gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
#     }
#     ''',
#     fragment='''
#     #version 330

#     uniform sampler2D gradient_tex;
#     uniform vec4 elevation_minmax;

#     in float v_height;
#     out vec4 fragColor;

#     void main() {
#         float t = (v_height - elevation_minmax.x) /
#                 (elevation_minmax.y - elevation_minmax.x);

#         t = clamp(t, 0.0, 1.0);

#         fragColor = texture(gradient_tex, vec2(t, 0.0));
#     }
#     '''
# )

class Planet(Entity):
    FACE_NAMES = ['all', 'up', 'down', 'left', 'right', 'forward', 'back']

    def __init__(self, resolution=20, radius=1, **kwargs):
        super().__init__(**kwargs)

        self.resolution = resolution
        self.radius = radius
        self.faces = []
        self.face_render_mask = 'all'

        self.directions = [
            Vec3.up,
            Vec3.down,
            Vec3.left,
            Vec3.right,
            Vec3.forward,
            Vec3.back,
        ]

        self.shape_settings = ShapeSettings(radius=radius)
        self.color_settings = ColorSettings()

        self.shape_generator = ShapeGenerator(self.shape_settings)

        # self.color_generator = ColorGenerator(self.color_settings)
        # self.color_generator.update_settings()

        self.build_planet()

    def build_planet(self):
        for face in self.faces:
            destroy(face)
        self.faces.clear()
        self.children.clear()

        for i, direction in enumerate(self.directions):
            render = (
                self.face_render_mask == 'all' or
                self.face_render_mask == Planet.FACE_NAMES[i + 1]
            )
            if not render:
                continue
            face = TerrainFace(self.resolution, direction, self.shape_generator)
            mesh = face.construct_mesh()

            ent = Entity(
                parent=self,
                model=mesh,
                scale=self.radius,
                # shader=planet_shader,
                shader=lit_with_shadows_shader,
                double_sided=True
            )

            # ent.color = self.color_settings.planet_color
            # self.color_generator.update_elevation(
            #     ent,
            #     self.shape_generator.elevation_minmax
            # )

            self.faces.append(ent)

    def generate_mesh(self):
        self.shape_generator.elevation_minmax = MinMax()
        self.build_planet()

    # def generate_colors(self):
    #     # self.color_generator.update_settings()
    #     for face in self.faces:
    #         face.color = self.color_settings.planet_color
    #         # self.color_generator.update_elevation(
    #         #     face,
    #         #     self.shape_generator.elevation_minmax
    #         # )

    def generate_planet(self):
        self.generate_mesh()
        # self.generate_colors()

    def rebuild_shape_generator(self):
        self.shape_generator = ShapeGenerator(self.shape_settings)
