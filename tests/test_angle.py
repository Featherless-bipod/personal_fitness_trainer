import unittest
from utils.angle import calculate_angle

class TestAngleCalculation(unittest.TestCase):
    def test_right_angle(self):
        a = [1, 0]
        b = [0, 0]
        c = [0, 1]
        angle = calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 90.0)

    def test_straight_line(self):
        a = [1, 0]
        b = [0, 0]
        c = [-1, 0]
        angle = calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 180.0)

    def test_acute_angle(self):
        a = [1, 0]
        b = [0, 0]
        c = [1, 1]
        angle = calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 45.0)

if __name__ == '__main__':
    unittest.main()
