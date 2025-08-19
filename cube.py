import numpy as np


class Cube:
    def __init__(self, vertices):
        self.vertices = vertices

    
    def transform_points(self, T):
        points_transformed = []
        for point in self.vertices:
            point_transformed = T @ np.concatenate([point, [1]], axis=0)
            points_transformed.append(point_transformed[:3])
        return np.array(points_transformed)

    def rotate_z_axis(self, angle):
        R = np.array([[np.cos(angle), -np.sin(angle), 0],
                      [np.sin(angle), np.cos(angle), 0],
                      [0, 0, 1]])
        self.vertices = self.vertices @ R

    def rotate_x_axis(self, angle):
        R = np.array([[1, 0, 0],
                      [0, np.cos(angle), -np.sin(angle)],
                      [0, np.sin(angle), np.cos(angle)]])
        self.vertices = self.vertices @ R
        
    def rotate_y_axis(self, angle):
        R = np.array([[np.cos(angle), 0, np.sin(angle)],
                      [0, 1, 0],
                      [-np.sin(angle), 0, np.cos(angle)]])
        self.vertices = self.vertices @ R   




