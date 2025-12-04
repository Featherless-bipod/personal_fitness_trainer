import mediapipe as mp
from utils.angle import calculate_angle

class SquatAnalyzer:
    def __init__(self):
        self.counter = 0
        self.stage = None  # 'up', 'down', 'bottom'
        self.feedback = "Stand in frame"
        self.landmarks = None
        
        # Thresholds
        self.stand_angle_thresh = 160
        self.depth_angle_thresh = 80 # Adjust as needed for "parallel" or deep squat
        
    def update(self, landmarks):
        """
        Updates the analyzer with new landmarks.
        Returns a dictionary of analysis results.
        """
        if not landmarks:
            return {
                "counter": self.counter,
                "stage": self.stage,
                "feedback": "No person detected",
                "angles": {}
            }
            
        self.landmarks = landmarks.landmark
        
        # Get coordinates
        # MediaPipe landmarks: 
        # 11: left_shoulder, 12: right_shoulder
        # 23: left_hip, 24: right_hip
        # 25: left_knee, 26: right_knee
        # 27: left_ankle, 28: right_ankle
        
        # Helper to get [x, y]
        def get_coords(idx):
            return [self.landmarks[idx].x, self.landmarks[idx].y]

        # Left side
        l_shoulder = get_coords(11)
        l_hip = get_coords(23)
        l_knee = get_coords(25)
        l_ankle = get_coords(27)
        
        # Right side
        r_shoulder = get_coords(12)
        r_hip = get_coords(24)
        r_knee = get_coords(26)
        r_ankle = get_coords(28)
        
        # Calculate angles
        angle_l_knee = calculate_angle(l_hip, l_knee, l_ankle)
        angle_r_knee = calculate_angle(r_hip, r_knee, r_ankle)
        
        angle_l_hip = calculate_angle(l_shoulder, l_hip, l_knee)
        angle_r_hip = calculate_angle(r_shoulder, r_hip, r_knee)
        
        # Use average knee angle for depth check
        avg_knee_angle = (angle_l_knee + angle_r_knee) / 2
        
        # State Machine
        if avg_knee_angle > self.stand_angle_thresh:
            self.stage = "up"
            self.feedback = "Ready"
            
        if avg_knee_angle < self.stand_angle_thresh and self.stage == "up":
            self.stage = "down"
            self.feedback = "Descending"
            
        if avg_knee_angle < self.depth_angle_thresh and self.stage == "down":
            self.stage = "bottom"
            self.feedback = "Good Depth!"
            self.counter += 1
            # Prevent double counting by requiring a reset to 'up' or at least 'down' > threshold
            # But simple logic: wait until we go back up to count? 
            # Usually count at the bottom or upon return. 
            # Let's count at bottom for instant gratification, but need to debounce.
            # Actually, standard is to count when returning to standing.
            # Let's adjust:
            # UP -> DOWN -> BOTTOM (flag reached_bottom) -> UP (increment)
            
        # Refined State Machine
        # We need a 'reached_bottom' flag that persists until we stand up
        
        # Re-implementing with a persistent state for the current rep
        
        return {
            "counter": self.counter,
            "stage": self.stage,
            "feedback": self.feedback,
            "angles": {
                "left_knee": angle_l_knee,
                "right_knee": angle_r_knee
            }
        }

class SquatAnalyzerRefined:
    def __init__(self):
        self.counter = 0
        self.stage = "up" # up, down
        self.has_reached_bottom = False
        self.feedback = "Stand in frame"
        
        self.stand_thresh = 160
        self.depth_thresh = 90 # Parallel is roughly 90 or less depending on camera angle
        
    def update(self, landmarks):
        if not landmarks:
            return {
                "counter": self.counter,
                "stage": "No detection",
                "feedback": "No person detected",
                "angles": {}
            }
        
        lm = landmarks.landmark
        
        def get_coords(idx):
            return [lm[idx].x, lm[idx].y]
            
        l_hip = get_coords(23)
        l_knee = get_coords(25)
        l_ankle = get_coords(27)
        
        r_hip = get_coords(24)
        r_knee = get_coords(26)
        r_ankle = get_coords(28)
        
        angle_l = calculate_angle(l_hip, l_knee, l_ankle)
        angle_r = calculate_angle(r_hip, r_knee, r_ankle)
        avg_angle = (angle_l + angle_r) / 2
        
        # Form checks (simple)
        feedback = ""
        
        if avg_angle > self.stand_thresh:
            if self.stage == "down" and self.has_reached_bottom:
                self.counter += 1
                self.has_reached_bottom = False
                feedback = "Rep Complete!"
            self.stage = "up"
        
        elif avg_angle < self.stand_thresh:
            self.stage = "down"
            if avg_angle < self.depth_thresh:
                self.has_reached_bottom = True
                feedback = "Good Depth"
            elif not self.has_reached_bottom:
                feedback = "Go Lower"
            else:
                feedback = "Push Up"
                
        self.feedback = feedback if feedback else self.feedback
        
        return {
            "counter": self.counter,
            "stage": self.stage,
            "feedback": self.feedback,
            "angles": {
                "left_knee": angle_l,
                "right_knee": angle_r,
                "avg_knee": avg_angle
            }
        }
