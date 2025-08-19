import numpy as np


class Camera:
    def __init__(self, f, width, height, image):
        self.fx = f
        self.fy = f
        self.cx = width / 2
        self.cy = height / 2
        self.width = width
        self.height = height
        self.image = np.zeros((height, width, 1), dtype=np.uint8)

    def project(self, Pc):
        u = self.fx * Pc[0] / Pc[2] + self.cx
        v = self.fy * Pc[1] / Pc[2] + self.cy
        return np.array([u, v])

    def unproject(self, uv, depth):
        Pc = np.array([(uv[0] - self.cx) * depth / self.fx, (uv[1] - self.cy) * depth / self.fy, depth])
        return Pc

