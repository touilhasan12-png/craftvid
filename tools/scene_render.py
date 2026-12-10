"""Stdlib software cube renderer with hierarchy, perspective, nearest texture and z-buffer."""
import importlib.util
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import texture

W, H = 720, 1280


def load(path):
    spec = importlib.util.spec_from_file_location("scene_render", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def identity():
    return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]


def mul(a, b):
    return [
        sum(a[row * 4 + k] * b[k * 4 + col] for k in range(4))
        for row in range(4)
        for col in range(4)
    ]


def translate(x, y, z):
    matrix = identity()
    matrix[3], matrix[7], matrix[11] = x, y, z
    return matrix


def rotate_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0, 0, 0, 0, 1]


def rotate_y(angle):
    c, s = math.cos(angle), math.sin(angle)
    return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0, 0, 0, 0, 1]


def rotate_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]


def apply(matrix, point, w=1):
    x, y, z = point
    return (
        matrix[0] * x + matrix[1] * y + matrix[2] * z + matrix[3] * w,
        matrix[4] * x + matrix[5] * y + matrix[6] * z + matrix[7] * w,
        matrix[8] * x + matrix[9] * y + matrix[10] * z + matrix[11] * w,
    )


def bone_matrix(origin, rotation, position):
    rx, ry, rz = [math.radians(value) for value in rotation]
    matrix = translate(
        origin[0] + position[0],
        origin[1] + position[1],
        origin[2] + position[2],
    )
    matrix = mul(matrix, rotate_z(rz))
    matrix = mul(matrix, rotate_y(ry))
    matrix = mul(matrix, rotate_x(rx))
    return mul(matrix, translate(-origin[0], -origin[1], -origin[2]))


def smooth(value):
    return value * value * (3 - 2 * value)


def sample(keys, time):
    if not keys:
        return [0, 0, 0]
    if time <= keys[0][0]:
        return list(keys[0][1])
    if time >= keys[-1][0]:
        return list(keys[-1][1])
    for (start, first), (end, second) in zip(keys, keys[1:]):
        if start <= time <= end:
            amount = smooth((time - start) / (end - start))
            return [first[i] + (second[i] - first[i]) * amount for i in range(3)]
    return list(keys[-1][1])


def sample_camera(keys, time):
    if time <= keys[0][0]:
        return keys[0][1:]
    if time >= keys[-1][0]:
        return keys[-1][1:]
    for first, second in zip(keys, keys[1:]):
        if first[0] <= time <= second[0]:
            amount = smooth((time - first[0]) / (second[0] - first[0]))
            eye = [first[1][i] + (second[1][i] - first[1][i]) * amount for i in range(3)]
            target = [first[2][i] + (second[2][i] - first[2][i]) * amount for i in range(3)]
            fov = first[3] + (second[3] - first[3]) * amount
            return eye, target, fov
    return keys[-1][1:]


def camera_basis(eye, target):
    def normalize(vector):
        length = math.sqrt(sum(value * value for value in vector)) or 1.0
        return tuple(value / length for value in vector)

    def subtract(a, b):
        return tuple(a[i] - b[i] for i in range(3))

    def cross(a, b):
        return (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )

    forward = normalize(subtract(target, eye))
    right = normalize(cross(forward, (0, 1, 0)))
    up = cross(right, forward)
    return right, up, forward


def project(point, eye, basis, fov):
    delta = [point[i] - eye[i] for i in range(3)]
    right, up, forward = basis
    x = sum(delta[i] * right[i] for i in range(3))
    y = sum(delta[i] * up[i] for i in range(3))
    z = sum(delta[i] * forward[i] for i in range(3))
    if z <= 1.0:
        return None
    scale = (H / 2) / math.tan(math.radians(fov) / 2)
    return W / 2 + x * scale / z, H / 2 - y * scale / z, z


FACES = [
    ((0, 1, 2, 3), (0, 0, -1), "north"),
    ((4, 7, 6, 5), (0, 0, 1), "south"),
    ((0, 4, 5, 1), (-1, 0, 0), "west"),
    ((3, 2, 6, 7), (1, 0, 0), "east"),
    ((1, 5, 6, 2), (0, 1, 0), "up"),
    ((0, 3, 7, 4), (0, -1, 0), "down"),
]


def triangle(points, uvs, shade, pixels, depth, atlas, atlas_w, atlas_h):
    x0, y0, z0 = points[0]
    x1, y1, z1 = points[1]
    x2, y2, z2 = points[2]
    area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    if abs(area) < 1e-5:
        return
    min_x = max(0, int(min(x0, x1, x2)))
    max_x = min(W - 1, int(max(x0, x1, x2)) + 1)
    min_y = max(0, int(min(y0, y1, y2)))
    max_y = min(H - 1, int(max(y0, y1, y2)) + 1)
    if min_x > max_x or min_y > max_y:
        return
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            a = ((x1 - x) * (y2 - y) - (x2 - x) * (y1 - y)) / area
            b = ((x2 - x) * (y0 - y) - (x0 - x) * (y2 - y)) / area
            c = 1 - a - b
            if a < 0 or b < 0 or c < 0:
                continue
            inverse_z = a / z0 + b / z1 + c / z2
            if inverse_z <= 0:
                continue
            z = 1 / inverse_z
            if z >= depth[y][x]:
                continue
            u = (a * uvs[0][0] / z0 + b * uvs[1][0] / z1 + c * uvs[2][0] / z2) * z
            v = (a * uvs[0][1] / z0 + b * uvs[1][1] / z1 + c * uvs[2][1] / z2) * z
            color = atlas[max(0, min(atlas_h - 1, int(v)))][max(0, min(atlas_w - 1, int(u)))]
            if color[3] < 128:
                continue
            depth[y][x] = z
            pixels[y][x] = tuple(min(255, int(color[i] * shade)) for i in range(3)) + (255,)


def cube_vertices(cube):
    x0, y0, z0 = cube.frm
    x1, y1, z1 = cube.to
    return [
        (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0),
        (x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1),
    ]


def main():
    os.chdir(ROOT)
    module = load(sys.argv[1] if len(sys.argv) > 1 else "scenes/guardian.py")
    model = module.build()
    atlas, atlas_w, atlas_h = texture.read_png_rgba(f"out/{module.NAME}/atlas.png")
    frames_dir = "out/frames"
    shots_dir = "out/shots"
    os.makedirs(frames_dir, exist_ok=True)
    os.makedirs(shots_dir, exist_ok=True)
    for directory in (frames_dir, shots_dir):
        for filename in os.listdir(directory):
            if filename.endswith(".png"):
                os.remove(os.path.join(directory, filename))

    tree = {name: (bone.origin, bone.parent) for name, bone in model.bones.items()}
    shot_frames = {0, module.FRAMES // 4, module.FRAMES // 2, 3 * module.FRAMES // 4, module.FRAMES - 1}

    for frame in range(module.FRAMES):
        time = frame / module.FPS
        pose = {
            name: (
                sample(module.ANIM.get(name, {}).get("rotation", []), time),
                sample(module.ANIM.get(name, {}).get("position", []), time),
            )
            for name in tree
        }
        matrices = {}

        def get_matrix(name):
            if name not in matrices:
                origin, parent = tree[name]
                local = bone_matrix(origin, pose[name][0], pose[name][1])
                matrices[name] = local if parent is None else mul(get_matrix(parent), local)
            return matrices[name]

        eye, target, fov = sample_camera(module.CAMERA, time)
        basis = camera_basis(eye, target)
        pixels = []
        for y in range(H):
            amount = y / (H - 1)
            color = (
                int(28 + (96 - 28) * amount),
                int(34 + (126 - 34) * amount),
                int(58 + (162 - 58) * amount),
                255,
            )
            pixels.append([color] * W)
        depth = [[1e9] * W for _ in range(H)]

        for bone_name, bone in model.bones.items():
            bone_transform = get_matrix(bone_name)
            for cube in bone.cubes:
                cube_transform = bone_transform
                if any(abs(value) > 1e-9 for value in cube.rotation):
                    cube_transform = mul(
                        bone_transform,
                        bone_matrix(cube.origin, cube.rotation, [0, 0, 0]),
                    )
                vertices = cube_vertices(cube)
                for indices, normal, face_name in FACES:
                    projected = [
                        project(apply(cube_transform, vertices[index]), eye, basis, fov)
                        for index in indices
                    ]
                    if any(point is None for point in projected):
                        continue
                    uv = cube.uv.get(face_name, [0, 0, 1, 1])
                    face_uvs = [
                        (uv[0], uv[1]),
                        (uv[0], uv[1] + uv[3]),
                        (uv[0] + uv[2], uv[1] + uv[3]),
                        (uv[0] + uv[2], uv[1]),
                    ]
                    transformed_normal = apply(cube_transform, normal, 0)
                    length = math.sqrt(sum(value * value for value in transformed_normal)) or 1.0
                    light = (-0.4, 0.8, 0.35)
                    brightness = 0.4 + 0.6 * max(
                        0,
                        sum(transformed_normal[i] * light[i] for i in range(3)) / length,
                    )
                    triangle(projected[:3], face_uvs[:3], brightness, pixels, depth, atlas, atlas_w, atlas_h)
                    triangle(
                        [projected[0], projected[2], projected[3]],
                        [face_uvs[0], face_uvs[2], face_uvs[3]],
                        brightness,
                        pixels,
                        depth,
                        atlas,
                        atlas_w,
                        atlas_h,
                    )

        frame_path = f"{frames_dir}/{frame:04d}.png"
        texture.write_png(frame_path, pixels, W, H)
        if frame in shot_frames:
            texture.write_png(f"{shots_dir}/shot_{frame:04d}.png", pixels, W, H)
        if frame % module.FPS == 0 or frame == module.FRAMES - 1:
            print(f"[render] {frame + 1}/{module.FRAMES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
