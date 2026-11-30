
import json
import numpy as np

from geometry_msgs.msg import PoseStamped


class DrawingToPoses:
    def __init__(self, origin, right, up, normal, orientation):
        self.origin = np.asarray(origin, dtype=float)
        self.right = np.asarray(right, dtype=float)
        self.up = np.asarray(up, dtype=float)
        self.normal = np.asarray(normal, dtype=float)
        self.orientation = orientation

        # Check that the board axes form a valid coordinate frame.
        axes = np.column_stack((self.right, self.up, self.normal))

        if not np.allclose(axes.T @ axes, np.eye(3), atol=1e-3):
            raise ValueError("Board axes must be orthonormal")

        if not np.isclose(np.linalg.det(axes), 1.0, atol=1e-3):
            raise ValueError("Board axes must form a right-handed frame")

        q = np.array([
            orientation.x, orientation.y,
            orientation.z, orientation.w
        ])

        if not np.isclose(np.linalg.norm(q), 1.0, atol=1e-3):
            raise ValueError("Orientation must be a unit quaternion")

    def transform_point(self, x, y, z):
        return (
            self.origin
            + x * self.right
            + y * self.up
            + z * self.normal
        )

    def create_pose(self, waypoint):
        x, y, z = self.transform_point(
            waypoint["x"],
            waypoint["y"],
            waypoint["z"]
        )

        pose = PoseStamped()
        pose.header.frame_id = "base_link"

        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.position.z = float(z)

        pose.pose.orientation = self.orientation

        return pose

    def convert_waypoints(self, waypoints):
        result = []

        for waypoint in waypoints:
            result.append({
                "stroke_id": waypoint["stroke_id"],
                "pen_down": waypoint["pen_down"],
                "pose": self.create_pose(waypoint)
            })

        return result


def load_drawing(filename):
    with open(filename) as file:
        return json.load(file)

