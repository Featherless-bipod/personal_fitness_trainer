import numpy as np

def calculate_angle(a, b, c):
    """
    Calculates the angle at point b formed by points a, b, and c.
    a, b, c are sequences of length 2 (x, y) or 3 (x, y, z).
    Returns the angle in degrees.
    """
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle
