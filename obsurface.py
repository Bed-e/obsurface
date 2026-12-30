import pygame
import math
import vars




class Movable:
    def __init__(self, position):
        self.position = position

    def move_x(self, mag):
        px, py, pz = self.position
        self.position = (px + mag * vars.MOVE_SPEED, py, pz)

    def move_y(self, mag):
        px, py, pz = self.position
        self.position = (px, py + mag * vars.MOVE_SPEED, pz)

    def move_z(self, mag):
        px, py, pz = self.position
        self.position = (px, py, pz + mag * vars.MOVE_SPEED)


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

    def move_y(self, sign):
        # sign, either 1 or -1
        px, py, pz = self.position
        self.position = (px, py + sign * vars.MOVE_SPEED, pz)

    def move_x(self, sign):
        # sign, either 1 or -1
        px, py, pz = self.position
        self.position = (px + sign * vars.MOVE_SPEED, py, pz)

    def move_z(self, sign):
        # sign, either 1 or -1
        px, py, pz = self.position
        self.position = (px, py, pz + sign * vars.MOVE_SPEED)


class Camera(Movable):
    def __init__(self, width, height, focal_length):
        super().__init__((0, vars.CAMERA_HEIGHT, 0))

        self.width = width
        self.height = height
        self.focal_length = focal_length

        self.yaw = 0
        self.pitch = 0
        self.roll = 0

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
        clipped = self.clip_line(
            self.world_to_camera(start), self.world_to_camera(end)
        )

        if clipped is not None:
            a, b = clipped
            pygame.draw.line(
                screen, color, self.project_point(a), self.project_point(b), 1
            )

    def reset_position(self):
        self.position = (0,vars.CAMERA_HEIGHT,0)

class Floor:
    def __init__(self):
        self.size = vars.FLOOR_SIZE
        self.density = vars.FLOOR_DENSITY

    def render(self, camera, screen):
        color = (100, 100, 100)

        # Lines parallel to the Z axis
        for x in range(-self.size, self.size + 1, self.density):
            camera.draw_line(screen, color, (x, 0, -self.size), (x, 0, self.size))

        # Lines parallel to the X axis
        for z in range(-self.size, self.size + 1, self.density):
            camera.draw_line(screen, color, (-self.size, 0, z), (self.size, 0, z))


def main():
    pygame.init()
    FONT = pygame.font.Font(None, 36)

    screen = pygame.display.set_mode((vars.WIDTH,vars.HEIGHT))
    pygame.display.set_caption("obsurface")

    # Create cube geometry
    cube_vertices = [
        (-1, -1, -1),
        (1, -1, -1),
        (1, 1, -1),
        (-1, 1, -1),
        (-1, -1, 1),
        (1, -1, 1),
        (1, 1, 1),
        (-1, 1, 1),
    ]
    cube_faces = [
        [0, 1, 2, 3],
        [4, 5, 6, 7],
        [0, 1, 5, 4],
        [2, 3, 7, 6],
        [0, 3, 7, 4],
        [1, 2, 6, 5],
    ]

    # Create tetrahedron geometry
    tet_vertices = [(1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1)]
    tet_faces = [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]

    # Create our objects

    floor = Floor()

    cube = Polyhedron(cube_vertices, cube_faces, (0, 0, 10))

    tet_x, tet_y, tet_z = 3, -1, 30
    tetra = Polyhedron(tet_vertices, tet_faces, (tet_x, tet_y, tet_z))

    focal_length = 1000  # this won't be constant
    camera = Camera(vars.WIDTH,vars.HEIGHT, focal_length)

    # make a list of all shapes to render all in list
    shapes = [cube, tetra]

    # Main game loop
    running = True
    while running:
        # define the text being displayed
        text_surface = FONT.render(
            f"{1}camera: ({round(camera.position[0])},{round(camera.position[1])},{round(camera.position[2])}) prw: {round(camera.pitch)},{round(camera.roll)},{round(camera.yaw)}",
            True,
            (255, 255, 255),
        )

        keyinput = pygame.key.get_pressed()
        if keyinput is not None:
            if keyinput[pygame.K_ESCAPE]:
                break

            # Camera rotation
            if keyinput[pygame.K_RIGHT]:
                camera.yaw -= vars.ROTATION_SPEED

            if keyinput[pygame.K_LEFT]:
                camera.yaw += vars.ROTATION_SPEED

            if keyinput[pygame.K_UP]:
                camera.pitch -= vars.ROTATION_SPEED

            if keyinput[pygame.K_DOWN]:
                camera.pitch += vars.ROTATION_SPEED

            # Camera translation
            if (
                keyinput[pygame.K_w]
                or keyinput[pygame.K_s]
                or keyinput[pygame.K_a]
                or keyinput[pygame.K_d]
            ):
                yaw = math.radians(camera.yaw)
                x_component = 0
                z_component = 0
                # forward is (-sin, cos), right is (cos, sin) in (x, z)
                if keyinput[pygame.K_w]:
                    x_component += -math.sin(yaw)
                    z_component += math.cos(yaw)
                if keyinput[pygame.K_s]:
                    x_component -= -math.sin(yaw)
                    z_component -= math.cos(yaw)
                if keyinput[pygame.K_d]:
                    x_component += math.cos(yaw)
                    z_component += math.sin(yaw)
                if keyinput[pygame.K_a]:
                    x_component -= math.cos(yaw)
                    z_component -= math.sin(yaw)
                camera.move_z(z_component)
                camera.move_x(x_component)

                #debug:
                # print(f"({round(z_component, 2)},{round(x_component, 2)})")

            if keyinput[pygame.K_UP]:
                tetra.rotate_pitch(+vars.ROTATION_SPEED)
            if keyinput[pygame.K_DOWN]:
                tetra.rotate_pitch(-vars.ROTATION_SPEED)
            if keyinput[pygame.K_z]:
                tetra.rotate_roll(vars.ROTATION_SPEED)
            if keyinput[pygame.K_x]:
                tetra.rotate_roll(-vars.ROTATION_SPEED)

            if keyinput[vars.RESET_KEY]:
                camera.reset_position()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # black background
        screen.fill((0, 0, 0))

        floor.render(camera, screen)

        # text in back layer
        screen.blit(text_surface, (20, 20))

        cube.rotate_yaw(-0.05)

        for shape in shapes:
            camera.render(shape, screen)

        # debug every frame
        # print(f"yaw: {camera.yaw}")
        # the betteer way is to modify the text in the text surface
        # debug every frame

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()