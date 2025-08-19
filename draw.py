import cv2
import numpy as np
from cube import Cube
from camera import Camera


class Draw:
    def __init__(self, camera, top_left_px, top_right_px, bottom_right_px, bottom_left_px):
        self.top_left_px = top_left_px
        self.top_right_px = top_right_px
        self.bottom_left_px = bottom_left_px
        self.bottom_right_px = bottom_right_px
        self.camera = camera
    
    def calculate_transformation(self, cam_points, cube_vertices):
        """
        Calculate 4x4 transformation matrix from cube vertices to camera points
        using SVD-based rigid registration (Kabsch algorithm)
        
        Args:
            cam_points: 4x3 matrix - target points in camera coordinates
            cube_vertices: 4x3 matrix - source points (cube vertices)
        
        Returns:
            T: 4x4 transformation matrix [R|t; 0|1]
        """
        
        # 1. Calculate centroids of both point sets
        centroid_cam = np.mean(cam_points, axis=0)
        centroid_cube = np.mean(cube_vertices, axis=0)
        
        # 2. Center the points (subtract centroids)
        cam_centered = cam_points - centroid_cam
        cube_centered = cube_vertices - centroid_cube
        
        # 3. Calculate cross-covariance matrix H
        H = cube_centered.T @ cam_centered  # 3x3 matrix
        
        # 4. Compute SVD of H
        U, S, Vt = np.linalg.svd(H)
        
        # 5. Calculate rotation matrix R
        R = Vt.T @ U.T
        
        # 6. Ensure R is a proper rotation (det(R) = 1, not -1)
        if np.linalg.det(R) < 0:
            # Reflection detected, fix it
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        
        # 7. Calculate translation vector t
        t = centroid_cam - R @ centroid_cube
        
        # 8. Construct 4x4 homogeneous transformation matrix
        T = np.eye(4)
        T[:3, :3] = R  # Rotation part
        T[:3, 3] = t   # Translation part
        
        return T
        

    def render(self):
        # Calculate initial transformation between camera and cube coordinates using 4 points:

        # STEP 1: Get 4 points in camera coordinates
        depth = 5.0  # Ön yüzün derinliği
        pc0 = self.camera.unproject(self.top_left_px, depth)
        pc1 = self.camera.unproject(self.top_right_px, depth)
        pc2 = self.camera.unproject(self.bottom_right_px, depth)
        pc3 = self.camera.unproject(self.bottom_left_px, depth)
        cam_points = [pc0, pc1, pc2, pc3]
        cam_points = np.array(cam_points)

        # STEP 2: Define cube vertices - küp merkezde, kenar uzunluğu 2
        # Vertex sıralaması:
        cube_vertices = np.array([
            # Ön yüz (z=1) - kameraya bakan yüz
            [-1,  1,  1],  # 0: sol üst
            [ 1,  1,  1],  # 1: sağ üst
            [ 1, -1,  1],  # 2: sağ alt
            [-1, -1,  1],  # 3: sol alt
            # Arka yüz (z=-1)
            [-1,  1, -1],  # 4: sol üst
            [ 1,  1, -1],  # 5: sağ üst
            [ 1, -1, -1],  # 6: sağ alt
            [-1, -1, -1],  # 7: sol alt
        ], dtype=np.float32)
        
        cube = Cube(cube_vertices)

        # STEP 3: Calculate transformation matrix using front face vertices
        # Ön yüzün 4 vertexini kullan (indices 0,1,2,3)
        front_face_vertices = cube.vertices[0:4]  # Ön yüz vertexleri
        
        # STEP 4: Calculate transformation matrix
        T = self.calculate_transformation(cam_points, front_face_vertices)
        while True:
            # cube.rotate_y_axis(0.01)
            # cube.rotate_z_axis(-0.01)
            cube.rotate_y_axis(0.033)

            draw_image = self.camera.image.copy()
        
            # STEP 5: Transform all cube vertices to camera coordinates
            cam_points = cube.transform_points(T)
            
            # STEP 6: Project all points to image plane
            projected_points = []
            for i, point in enumerate(cam_points):
                # Z değeri pozitif olmalı (kameranın önünde)
                if point[2] > 0:
                    uv = self.camera.project(point)
                    projected_points.append(uv)
                    # print(f"Vertex {i}: pixel={uv}, depth={point[2]:.2f}")
                else:
                    # print(f"Vertex {i}: Behind camera! z={point[2]:.2f}")
                    projected_points.append(None)
            
            # STEP 7: Draw the cube
            # Draw vertices
            for i, point in enumerate(projected_points):
                if point is not None:
                    color = (255, 255, 255) if i < 4 else (128, 128, 128)  # Ön yüz beyaz, arka yüz gri
                    cv2.circle(draw_image, (int(point[0]), int(point[1])), 5, color, -1)
                    # cv2.putText(draw_image, str(i), (int(point[0]+3), int(point[1]+3)), 
                    #         cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            # Draw edges
            # Ön yüz kenarları
            edges_front = [(0,1), (1,2), (2,3), (3,0)]
            # Arka yüz kenarları
            edges_back = [(4,5), (5,6), (6,7), (7,4)]
            # Bağlantı kenarları
            edges_connect = [(0,4), (1,5), (2,6), (3,7)]
            
            # Çiz kenarları
            for edge in edges_front:
                if projected_points[edge[0]] is not None and projected_points[edge[1]] is not None:
                    pt1 = (int(projected_points[edge[0]][0]), int(projected_points[edge[0]][1]))
                    pt2 = (int(projected_points[edge[1]][0]), int(projected_points[edge[1]][1]))
                    cv2.line(draw_image, pt1, pt2, (255, 255, 255), 2)
            
            for edge in edges_back:
                if projected_points[edge[0]] is not None and projected_points[edge[1]] is not None:
                    pt1 = (int(projected_points[edge[0]][0]), int(projected_points[edge[0]][1]))
                    pt2 = (int(projected_points[edge[1]][0]), int(projected_points[edge[1]][1]))
                    cv2.line(draw_image, pt1, pt2, (255, 255, 255), 2)
            
            for edge in edges_connect:
                if projected_points[edge[0]] is not None and projected_points[edge[1]] is not None:
                    pt1 = (int(projected_points[edge[0]][0]), int(projected_points[edge[0]][1]))
                    pt2 = (int(projected_points[edge[1]][0]), int(projected_points[edge[1]][1]))
                    cv2.line(draw_image, pt1, pt2, (255, 255, 255), 2)

            print("Drawing...")
            cv2.imshow("image", draw_image)
            cv2.waitKey(10)
        cv2.destroyAllWindows()
        exit()