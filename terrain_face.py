from ursina import Vec3, Mesh #, color, clamp


# def biome_color(h):
#     if h < 0.4:   return color.rgb(20, 40, 120)    # deep ocean
#     if h < 0.42:  return color.rgb(70, 160, 220)   # shallow
#     if h < 0.48:  return color.rgb(240, 220, 130)  # beach
#     if h < 0.65:  return color.rgb(50, 160, 80)    # grass
#     if h < 0.8:   return color.rgb(100, 100, 100)  # mountain
#     return color.white


class TerrainFace:
    def __init__(self, resolution:int, local_up:Vec3, shape_generator):
        self.resolution = resolution
        self.local_up = local_up
        self.shape_generator = shape_generator

        # pick a vector that is NOT parallel to local_up
        self.axis_a = Vec3(local_up.y, local_up.z, local_up.x)
        self.axis_b = local_up.cross(self.axis_a)

    def construct_mesh(self) -> Mesh:
        res = self.resolution
        vertices = []
        triangles = []
        # colors = []

        # ---- generate vertices ----
        for y in range(res):
            for x in range(res):
                i = x + y * res
                percent = Vec3(
                    x / (res - 1),
                    y / (res - 1),
                    0
                )

                # point on unit cube face
                point_on_cube = (
                    self.local_up +
                    self.axis_a * ((percent.x - 0.5) * 2) +
                    self.axis_b * ((percent.y - 0.5) * 2)
                )

                # inflate cube → sphere
                point_on_sphere = point_on_cube.normalized()
                final_point = self.shape_generator.calculate_point_on_planet(point_on_sphere)
                vertices.append(final_point)

                # height = final_point.length()
                # min_h = self.shape_generator.elevation_minmax.min
                # max_h = self.shape_generator.elevation_minmax.max
                # if max_h - min_h < 1e-6:
                #     h = 0.0
                # else:
                #     h = (height - min_h) / (max_h - min_h)
                # h = max(0.0, min(1.0, h))
                # colors.append(biome_color(h))

                # ---- triangles ----
                if x != res - 1 and y != res - 1:
                    a = i
                    b = i + res + 1
                    c = i + res
                    d = i + 1

                    # two triangles per quad (clockwise)
                    triangles.extend([
                        a, b, c,
                        a, d, b
                    ])

        mesh = Mesh(
            vertices=vertices,
            triangles=triangles,
            # colors=colors,
            static=True
        )
        mesh.generate_normals(smooth=True)
        return mesh
