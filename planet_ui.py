from ursina import *


# ============================================================
# Planet UI (Top-level panel)
# ============================================================

class PlanetUI(Entity):
    def __init__(self, planet, **kwargs):
        super().__init__(parent=camera.ui, **kwargs)

        self.planet = planet
        self.auto_update = True

        # ---------- Radius ----------
        Text(parent=self, text='Radius :', position=(0.15, 0.465))
        self.radius_slider = Slider(
            parent=self,
            min=0.5,
            max=5,
            step=0.1,
            default=planet.shape_settings.radius,
            position=(0.3, 0.45),
            on_value_changed=self.on_radius_changed
        )

        # ---------- Auto Update ----------
        self.auto_toggle = Button(
            parent=self,
            text='Auto Update: ON',
            scale=(0.25, 0.07),
            position=(0.5, 0.35),
            on_click=self.toggle_auto_update
        )

        # ---------- Generate ----------
        Button(
            parent=self,
            text='Generate Planet',
            scale=(0.25, 0.07),
            position=(0.25, 0.35),
            on_click=self.planet.generate_planet
        )

        # ---------- Noise Layers ----------
        NoiseLayersUI(
            planet=planet,
            auto_update_ref=lambda: self.auto_update
        )

        faces = ['all', 'up', 'down', 'left', 'right', 'forward', 'back']

        for i, face in enumerate(faces):
            Button(
                parent=self,
                text=face.capitalize(),
                scale=(0.1, 0.05),
                position=(0.05 + i * 0.11, 0.25),
                on_click=lambda f=face: self.set_face_mask(f)
            )

    # --------------------------------------------------------
    # Callbacks
    # --------------------------------------------------------

    def on_radius_changed(self):
        self.planet.shape_settings.radius = self.radius_slider.value
        if self.auto_update:
            self.planet.generate_planet()

    def toggle_auto_update(self):
        self.auto_update = not self.auto_update
        self.auto_toggle.text = f'Auto Update: {"ON" if self.auto_update else "OFF"}'

    def set_face_mask(self, face):
        self.planet.face_render_mask = face
        self.planet.generate_planet()

# ============================================================
# Noise Layers Container
# ============================================================

class NoiseLayersUI(Entity):
    def __init__(self, planet, auto_update_ref):
        super().__init__(parent=camera.ui)

        start_y = 0.45
        spacing = 0.5

        for i, layer in enumerate(planet.shape_settings.noise_layers):
            NoiseLayerUI(
                planet=planet,
                layer=layer,
                index=i,
                y_pos=start_y - i * spacing,
                auto_update_ref=auto_update_ref
            )


# ============================================================
# Single Noise Layer Inspector
# ============================================================

class NoiseLayerUI(Entity):
    def __init__(self, planet, layer, index, y_pos, auto_update_ref):
        super().__init__(parent=camera.ui)

        self.planet = planet
        self.layer = layer
        self.auto_update_ref = auto_update_ref
        self.foldout = True

        # ---------- Foldout Header ----------
        self.header = Button(
            text=f'Noise Layer {index}',
            scale=(0.45, 0.05),
            position=(-0.55, y_pos),
            on_click=self.toggle_foldout
        )

        self.content = Entity(parent=self)

        # ---------- Toggles ----------
        Button(
            parent=self.content,
            text='Enabled',
            scale=(0.2, 0.05),
            position=(-0.675, y_pos - 0.06),
            on_click=self.toggle_enabled
        )

        Button(
            parent=self.content,
            text='Use Mask',
            scale=(0.2, 0.05),
            position=(-0.425, y_pos - 0.06),
            on_click=self.toggle_mask
        )

        Button(
            parent=self.content,
            text=f'Filter: {self.layer.filter_type.capitalize()}',
            scale=(0.25, 0.05),
            position=(-0.15, y_pos - 0.06),
            on_click=self.toggle_filter_type
        )

        self.simple_group = Entity(parent=self.content)
        self.rigid_group = Entity(parent=self.content)

        self.rebuild_sliders()
        self.refresh_visibility()

    # --------------------------------------------------------
    # Helpers
    # --------------------------------------------------------

    def make_slider(self, label, settings, attr, y, min_val, max_val, parent):
        Text(parent=parent, text=label, position=(-0.8, y))
        slider = Slider(
            parent=parent,
            min=min_val,
            max=max_val,
            step=0.01,
            default=getattr(settings, attr),
            position=(-0.55, y),
            # on_value_changed=lambda v, a=attr: self.set_value(a, v)
        )
        slider.on_value_changed = lambda v=None, a=attr, s=slider: (
            self.set_value(a, s.value)
        )

    def set_value(self, attr, value):
        setattr(self.current_settings(), attr, value)
        if self.auto_update_ref():
            self.planet.generate_planet()

    def refresh_visibility(self):
        is_simple = self.layer.filter_type == 'simple'
        self.simple_group.enabled = is_simple
        self.rigid_group.enabled = not is_simple

    def current_settings(self):
        return (
            self.layer.simple
            if self.layer.filter_type == 'simple'
            else self.layer.rigid
        )

    def rebuild_sliders(self):
        destroy(self.simple_group)
        destroy(self.rigid_group)

        self.simple_group = Entity(parent=self.content)
        self.rigid_group = Entity(parent=self.content)

        y = self.header.y

        # Simple sliders
        self.make_slider('Strength',       self.layer.simple, 'strength',       y - 0.13, 0,   2, parent=self.simple_group)
        self.make_slider('Base Roughness', self.layer.simple, 'base_roughness', y - 0.20, 0.1, 5, parent=self.simple_group)
        self.make_slider('Roughness',      self.layer.simple, 'roughness',      y - 0.27, 1,   5, parent=self.simple_group)
        self.make_slider('Persistence',    self.layer.simple, 'persistence',    y - 0.34, 0,   1, parent=self.simple_group)
        self.make_slider('Min Value',      self.layer.simple, 'min_value',      y - 0.41, 0,   1, parent=self.simple_group)

        # Rigid-only
        self.make_slider('Weight Multiplier', self.layer.rigid, 'weight_multiplier', y - 0.48, 0, 1, parent=self.rigid_group)

        self.refresh_visibility()

    # --------------------------------------------------------
    # Toggles
    # --------------------------------------------------------

    def toggle_enabled(self):
        self.layer.enabled = not self.layer.enabled
        if self.auto_update_ref():
            self.planet.generate_planet()

    def toggle_mask(self):
        self.layer.use_first_layer_as_mask = not self.layer.use_first_layer_as_mask
        if self.auto_update_ref():
            self.planet.generate_planet()

    def toggle_foldout(self):
        self.foldout = not self.foldout
        self.content.enabled = self.foldout

    def toggle_filter_type(self):
        self.layer.filter_type = (
            'rigid' if self.layer.filter_type == 'simple' else 'simple'
        )
        self.refresh_visibility()
        self.rebuild_sliders()
        self.planet.rebuild_shape_generator()
        if self.auto_update_ref():
            self.planet.generate_planet()
