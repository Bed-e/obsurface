import pygame, math, vars


class Movable:
    def __init__(self, position, affected_by_gravity):
        self.grav_bool = affected_by_gravity
        self.position = position
        self.velocity = (0, 0, 0)

    def update_position(self):
        position = self.position
        new_position = (
            position[0] + self.velocity[0],
            position[1] + self.velocity[1],
            position[2] + self.velocity[2],
        )
        self.position = new_position

    def apply_gravity(self):
        if self.grav_bool:
            velocity = self.velocity
            y_comp = velocity[1] - vars.GRAVITY_ACCEL
            self.velocity = (velocity[0], y_comp, self.velocity[2])


class Polyhedron(Movable):
    def __init__(self, vertices, faces, position):
        super().__init__(position)

        self.vertices = vertices
        self.faces = faces

    def rotate_yaw(self, degrees):
        angle_rad = math.radians(degrees)

        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        rotated_vertices = []

        for x, y, z in self.vertices:
            new_x = x * cos_a - z * sin_a
            new_y = y
            new_z = x * sin_a + z * cos_a

            rotated_vertices.append((new_x, new_y, new_z))

        self.vertices = rotated_vertices

    def rotate_roll(self, degrees):

        angle_rad = math.radians(degrees)

        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        rotated_vertices = []

        for x, y, z in self.vertices:
            new_x = x * cos_a - y * sin_a
            new_y = x * sin_a + y * cos_a
            new_z = z

            rotated_vertices.append((new_x, new_y, new_z))

        self.vertices = rotated_vertices

    def rotate_pitch(self, degrees):
        angle_rad = math.radians(degrees)

        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        rotated_vertices = []

        for x, y, z in self.vertices:
            new_x = x
            new_y = y * cos_a - z * sin_a
            new_z = y * sin_a + z * cos_a
            rotated_vertices.append((new_x, new_y, new_z))

        self.vertices = rotated_vertices


class Camera(Movable):
    def __init__(self, width, height, focal_length):
        super().__init__((0, vars.CAMERA_HEIGHT, 0), True)

        self.width = width
        self.height = height
        self.focal_length = focal_length

        self.yaw = 0
        self.pitch = 0
        self.roll = 0

        self.walking_w = False
        self.walking_s = False
        self.walking_a = False
        self.walking_d = False

        self.gliding = False

    def project_point(self, point):
        # point is in camera space and must already be clipped (z >= NEAR_PLANE)
        x, y, z = point

        screen_x = self.width / 2 + self.focal_length * x / z
        screen_y = self.height / 2 - self.focal_length * y / z

        return (screen_x, screen_y)

    def render(self, polyhedron, screen):

        camera_vertices = []

        for vertex in polyhedron.vertices:
            # Convert local coordinates to world coordinates
            x = vertex[0] + polyhedron.position[0]
            y = vertex[1] + polyhedron.position[1]
            z = vertex[2] + polyhedron.position[2]

            # Convert world coordinates to camera coordinates
            camera_vertices.append(self.world_to_camera((x, y, z)))

        for face in polyhedron.faces:
            # Clip in camera space, then project what survives
            clipped = self.clip_polygon([camera_vertices[i] for i in face])

            if len(clipped) >= 3:
                points = [self.project_point(p) for p in clipped]
                pygame.draw.polygon(screen, (255, 255, 255), points, 1)

    def world_to_camera(self, point):
        # TODO: understand

        x, y, z = point

        # Translate relative to camera
        x -= self.position[0]
        y -= self.position[1]
        z -= self.position[2]

        # Inverse yaw
        angle = math.radians(-self.yaw)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        x, z = (x * cos_a - z * sin_a, x * sin_a + z * cos_a)

        # Inverse pitch
        angle = math.radians(-self.pitch)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        y, z = (y * cos_a - z * sin_a, y * sin_a + z * cos_a)

        # Inverse roll
        angle = math.radians(-self.roll)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        x, y = (x * cos_a - y * sin_a, x * sin_a + y * cos_a)

        return (x, y, z)

    def intersect_near_plane(self, a, b):
        # Point where the segment a-b crosses z = NEAR_PLANE.
        # Only call this when a and b are on opposite sides of the plane.
        t = (vars.NEAR_PLANE - a[2]) / (b[2] - a[2])

        return (
            a[0] + t * (b[0] - a[0]),
            a[1] + t * (b[1] - a[1]),
            vars.NEAR_PLANE,
        )

    def clip_polygon(self, vertices):
        # TODO: understand
        clipped = []

        for i in range(len(vertices)):
            current = vertices[i]
            previous = vertices[i - 1]

            current_inside = current[2] >= vars.NEAR_PLANE
            previous_inside = previous[2] >= vars.NEAR_PLANE

            if current_inside != previous_inside:
                clipped.append(self.intersect_near_plane(previous, current))

            if current_inside:
                clipped.append(current)

        return clipped

    def clip_line(self, start, end):
        # TODO: also understand better
        start_inside = start[2] >= vars.NEAR_PLANE
        end_inside = end[2] >= vars.NEAR_PLANE

        if not start_inside and not end_inside:
            return None

        if not start_inside:
            start = self.intersect_near_plane(start, end)
        elif not end_inside:
            end = self.intersect_near_plane(start, end)

        return start, end

    def draw_line(self, screen, color, start, end):
        # start and end are in world space
        clipped = self.clip_line(self.world_to_camera(start), self.world_to_camera(end))

        if clipped is not None:
            a, b = clipped
            pygame.draw.line(
                screen, color, self.project_point(a), self.project_point(b), 1
            )

    def reset_position(self):
        self.position = (0, vars.CAMERA_HEIGHT, 0)
        self.velocity = (0, 0, 0)
        self.pitch = 0
        self.yaw = 0
        self.roll = 0

    def update_velocity(self):
        # turn yaw to radians to use w trig functions
        yaw = math.radians(self.yaw)

        # normalize keys pressed to <=2 walking directions
        forward = self.walking_w - self.walking_s
        right = self.walking_d - self.walking_a

        # use yaw to determine what forward and right are within the world
        forward_direction = (-math.sin(yaw), math.cos(yaw))
        right_direction = (math.cos(yaw), math.sin(yaw))

        # multiply directions by keys pressed vars to set them to -1 0 or 1
        x_component = forward_direction[0] * forward + right_direction[0] * right
        z_component = forward_direction[1] * forward + right_direction[1] * right

        # get magnitude of vector for normalization
        magnitude = (x_component**2 + z_component**2) ** (1 / 2)
        # normalize vector to prevent speed > 1 i.e. speed > move_speed
        if magnitude > 0:
            x_component /= magnitude
            z_component /= magnitude

        # apply changes to self velocity
        if self.position[1] <= vars.CAMERA_HEIGHT:
            f = vars.GROUND_FRICITON
        elif magnitude > 0:  # airborne and steering
            f = vars.GROUND_FRICITON * vars.AIR_CTRL_RATIO
        else:  # airborne, coasting
            f = vars.AIR_FRICTION

        desired_x_velocity = x_component * vars.MOVE_SPEED
        desired_z_velocity = z_component * vars.MOVE_SPEED
        vx, vy, vz = self.velocity

        self.velocity = (
            vx + (desired_x_velocity - vx) * f,
            vy,
            vz + (desired_z_velocity - vz) * f,
        )

    def look_direction(
        self,
    ):  # TODO: figure out if this can be used to reduce repeated code anywhere else
        yaw = math.radians(self.yaw)
        pitch = math.radians(self.pitch)
        return (
            -math.sin(yaw) * math.cos(pitch),
            -math.sin(pitch),
            math.cos(yaw) * math.cos(pitch),
        )

    def apply_glide(self):

        def magnitude(vector):
            return math.hypot(*vector)

        def dot_product_3d(u, v):
            u_1, u_2, u_3 = u
            v_1, v_2, v_3 = v
            return u_1 * v_1 + u_2 * v_2 + u_3 * v_3

        def scalar_component_of_u_along_v_3d(u, v):
            return dot_product_3d(u, v) / magnitude(v)

        velocity = self.velocity
        # magnitude of velocity
        speed = math.hypot(*velocity)

        # get unit vector of look direction
        lx, ly, lz = self.look_direction()
        look_length = math.hypot(lx, ly, lz)
        look_direction_unit = (lx / look_length, ly / look_length, lz / look_length)

        # split velocity into two parts
        # forward_part = the part of velocity along look
        # to translate to an arbitrary math problem:
        #   find the component of u along v
        #   u -> velocity
        #   v -> look vector
        len_of_vel_on_look = scalar_component_of_u_along_v_3d(
            velocity, look_direction_unit
        )
        ldux, lduy, lduz = look_direction_unit
        forward_component_vel = (
            ldux * len_of_vel_on_look,
            lduy * len_of_vel_on_look,
            lduz * len_of_vel_on_look,
        )
        # side_part = velocity - forward_part
        vx, vy, vz = velocity
        fx, fy, fz = forward_component_vel
        ortho_component_vel = (vx - fx, vy - fy, vz - fz)

        # glider resists sideways/orthogonal motion
        side_resistance_factor = 1 - vars.GLIDER_ORTHO_RESISTANCE
        ocvx, ocvy, ocvz = ortho_component_vel
        ortho_component_vel = (
            ocvx * side_resistance_factor,
            ocvy * side_resistance_factor,
            ocvz * side_resistance_factor,
        )
        # new velocity = forward part + sideways part
        ocvx, ocvy, ocvz = ortho_component_vel
        self.velocity = (ocvx + fx, ocvy + fy, ocvz + fz)

        # turn the lost speed into forward motion
        # lost = speed - length of new velocity
        lost = speed - magnitude(self.velocity)
        # new_velocity = new_velocity + look unit vector * lost
        vx, vy, vz = self.velocity
        self.velocity = (vx + ldux * lost, vy + lduy * lost, vz + lduz * lost)

        # air drag
        drag_coefficient = 1 - vars.GLIDING_DRAG * speed
        vx, vy, vz = self.velocity
        self.velocity = (
            vx * drag_coefficient,
            vy * drag_coefficient,
            vz * drag_coefficient,
        )


class Floor:
    def __init__(self):
        self.size = vars.FLOOR_SIZE
        self.density = vars.FLOOR_DENSITY

    def render(self, camera, screen):
    # Segments parallel to the Z axis
        for x in range(-self.size, self.size + 1, self.density):
            for z in range(-self.size, self.size, self.density):
                end_z = min(z + self.density, self.size)
                self.draw_segment(camera, screen, (x, 0, z), (x, 0, end_z))

        # Segments parallel to the X axis
        for z in range(-self.size, self.size + 1, self.density):
            for x in range(-self.size, self.size, self.density):
                end_x = min(x + self.density, self.size)
                self.draw_segment(camera, screen, (x, 0, z), (end_x, 0, z))

    def draw_segment(self, camera, screen, start, end):
        midpoint = (
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2,
            (start[2] + end[2]) / 2,
        )
        distance = math.dist(camera.position, midpoint)

        # 1 next to the camera, 0 at FADE_DISTANCE or beyond
        brightness = max(0, 1 - distance / vars.FADE_DISTANCE)

        if brightness > 0:
            shade = int(100 * brightness)
            camera.draw_line(screen, (shade, shade, shade), start, end)


def main():
    # pygame needs this to run and access any pygame. vars
    pygame.init()

    FONT = pygame.font.Font(None, 36)

    # define the game window + title
    screen = pygame.display.set_mode((vars.WIDTH, vars.HEIGHT))
    pygame.display.set_caption("obsurface")

    # instatiate floor
    floor = Floor()

    # instatiate camera
    focal_length = 1000  # this won't be constant
    camera = Camera(vars.WIDTH, vars.HEIGHT, focal_length)

    # make a list of all shapes to render
    # shapes = []

    # define game clock/tick
    clock = pygame.time.Clock()
    # the amount of time between physics changes
    fixed_deltatime = vars.FIXED_DT
    # the thing that compiles changes since last physics update?
    accumulator = 0.0

    jump_requested = False
    teleport_requested = False

    # Main game loop
    running = True
    while running:
        keyinput = pygame.key.get_pressed()
        if keyinput is not None:
            if keyinput[pygame.K_ESCAPE]:
                break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # jump for gravity test
                if event.type == pygame.KEYDOWN:
                    # put things that should only happen one time when a key is pressed
                    # i.e. not every tick while key is held e.g. jumping, shooting semi auto
                    if event.key == pygame.K_SPACE:
                        jump_requested = True
                    if event.key == pygame.K_t:
                        teleport_requested = True
                    if (
                        event.key == pygame.K_g
                        and camera.position[1] > vars.CAMERA_HEIGHT
                    ):
                        camera.gliding = not camera.gliding

            # PHYSICS/DELTATIME LOOP
            while accumulator >= fixed_deltatime:
                # Camera rotation
                if keyinput[pygame.K_RIGHT]:
                    camera.yaw -= vars.CAMERA_YAW_SPEED

                if keyinput[pygame.K_LEFT]:
                    camera.yaw += vars.CAMERA_YAW_SPEED

                if keyinput[pygame.K_UP]:
                    camera.pitch -= vars.CAMERA_PITCH_SPEED

                if keyinput[pygame.K_DOWN]:
                    camera.pitch += vars.CAMERA_PITCH_SPEED

                # Camera translation
                # velocity based walking x/z movement logic
                camera.walking_w = keyinput[pygame.K_w]
                camera.walking_s = keyinput[pygame.K_s]
                camera.walking_a = keyinput[pygame.K_a]
                camera.walking_d = keyinput[pygame.K_d]

                if jump_requested:
                    camera.velocity = (camera.velocity[0], 0.2, camera.velocity[2])
                    jump_requested = False

                if teleport_requested:
                    px, _py, pz = camera.position
                    camera.position = (px, 200, pz)
                    camera.velocity = (0, 0, 0)
                    teleport_requested = False

                # update velocity either according to glide rules or non-glide rules
                if camera.position[1] <= vars.CAMERA_HEIGHT:
                    camera.gliding = False
                if camera.gliding:
                    camera.apply_glide()
                else:
                    camera.update_velocity()

                camera.update_position()

                if camera.position[1] > vars.CAMERA_HEIGHT:
                    camera.apply_gravity()
                if camera.position[1] < vars.CAMERA_HEIGHT:
                    camera.velocity = (camera.velocity[0], 0, camera.velocity[2])
                    position = camera.position
                    camera.position = (position[0], vars.CAMERA_HEIGHT, position[2])

                # camera position reset
                if keyinput[vars.RESET_KEY]:
                    camera.reset_position()

                # TODO: understand accumulator better
                accumulator -= fixed_deltatime
            # END OF PHYSICS/DeltaTime LOOP

            # black background
            screen.fill((0, 0, 0))

            floor.render(camera, screen)

            # define the text being displayed
            text_surface = FONT.render(
                f"{1}hello",
                True,
                (255, 255, 255),
            )
            # text in back layer
            screen.blit(text_surface, (20, 20))

            # the block below is used to render polygons defined in main
            # for shape in shapes:
            #     camera.render(shape, screen)

            # draw crosshair:

            cx, cy = vars.WIDTH / 2, vars.HEIGHT / 2
            half = vars.XHAIR_SIZE / 2

            pygame.draw.line(
                screen,
                vars.XHAIR_COLOR,
                (cx - half, cy),
                (cx + half, cy),
                vars.XHAIR_THICKNESS,
            )
            pygame.draw.line(
                screen,
                vars.XHAIR_COLOR,
                (cx, cy - half),
                (cx, cy + half),
                vars.XHAIR_THICKNESS,
            )

        pygame.display.update()
        accumulator += clock.tick(vars.FRAMES_PS)

    pygame.quit()


if __name__ == "__main__":
    main()
