import cv2
import mediapipe as mp

class HandDetector:
    """
    Finds Hands in a video stream. Detects 21 3D-landmarks
    and returns a list of their positions.
    """
    
    def __init__(self, static_mode=False, max_hands=1, model_complexity=1, 
                 min_detection_con=0.5, min_tracking_con=0.5):
        """
        Initializes the HandDetector object.

        Args:
            static_mode: Whether to treat the input images as a batch of static
                         images or a video stream.
            max_hands: Maximum number of hands to detect.
            model_complexity: Complexity of the hand landmark model (0 or 1).
            min_detection_con: Minimum confidence value (0.0 - 1.0) for hand
                               detection to be considered successful.
            min_tracking_con: Minimum confidence value (0.0 - 1.0) for hand
                              landmarks to be tracked successfully.
        """
        self.static_mode = static_mode
        self.max_hands = max_hands
        self.model_complexity = model_complexity
        self.min_detection_con = min_detection_con
        self.min_tracking_con = min_tracking_con

        # --- MediaPipe Hands Solution ---
        # This is the core model
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(self.static_mode, self.max_hands, 
                                         self.model_complexity,
                                         self.min_detection_con, 
                                         self.min_tracking_con)
        
        # --- MediaPipe Drawing Utility ---
        # This will draw the 21 points and connections
        self.mp_drawing = mp.solutions.drawing_utils

        # This will store the landmark list from the find_position method
        self.landmark_list = []

    def find_hands(self, image, draw=True):
        """
        Finds hands in a BGR image, draws landmarks if specified.

        Args:
            image: The BGR image from OpenCV.
            draw: Flag to draw the landmarks on the image.

        Returns:
            The image, with or without landmarks drawn.
        """
        # 1. Convert BGR (OpenCV) to RGB (MediaPipe)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # 2. Process the image with MediaPipe
        # This is the main detection step
        self.results = self.hands.process(image_rgb)

        # 3. Draw landmarks if a hand is found and draw=True
        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                if draw:
                    # This draws the 21 points and their connections
                    self.mp_drawing.draw_landmarks(image, hand_landmarks,
                                                   self.mp_hands.HAND_CONNECTIONS)
        
        return image

    def find_position(self, image, hand_number=0):
        """
        Extracts the 21 landmark positions into a list.

        Args:
            image: The original image (used for getting dimensions).
            hand_number: The index of the hand (0 for the first hand).

        Returns:
            A list of 21 landmarks, each with [id, x, y].
            Returns an empty list if no hand is found.
        """
        self.landmark_list = []
        
        # Check if any hands were detected in the last call to find_hands()
        if self.results.multi_hand_landmarks:
            # Select the specified hand
            if len(self.results.multi_hand_landmarks) > hand_number:
                my_hand = self.results.multi_hand_landmarks[hand_number]
                
                # Get image dimensions to convert normalized (0.0-1.0)
                # coordinates to pixel coordinates
                h, w, c = image.shape

                # 4. Iterate over all 21 landmarks
                for lm_id, landmark in enumerate(my_hand.landmark):
                    # Convert normalized x, y to pixel values
                    pixel_x, pixel_y = int(landmark.x * w), int(landmark.y * h)
                    self.landmark_list.append([lm_id, pixel_x, pixel_y])

        return self.landmark_list
    


# --- This is a test block ---
# It will only run if you execute this file directly
# (e.g., "python GestureRecognizer.py")
if __name__ == "__main__":
    
    # For calculating frames per second (FPS)
    previous_time = 0
    current_time = 0

    # Initialize webcam
    cap = cv2.VideoCapture(0) # 0 is for the default webcam
    
    # Create an instance of our HandDetector
    detector = HandDetector()

    while True:
        # 1. Read a frame from the webcam
        success, image = cap.read()
        if not success:
            break

        # 2. Use our detector to find hands
        image = detector.find_hands(image) # It returns the image with landmarks drawn

        # 3. Get the landmark positions
        lm_list = detector.find_position(image)

        # We can now use this data!
        if len(lm_list) != 0:
            # Get coordinates for the index fingertip (landmark #8)
            index_fingertip = lm_list[8]
            print(index_fingertip) # Will print [8, x, y] to your terminal
            
            # Draw a custom circle on the index fingertip
            cv2.circle(image, (index_fingertip[1], index_fingertip[2]), 15, 
                       (255, 0, 255), cv2.FILLED)

        # 4. Calculate and display FPS
        current_time = cv2.getTickCount()
        fps = cv2.getTickFrequency() / (current_time - previous_time)
        previous_time = current_time
        cv2.putText(image, f'FPS: {int(fps)}', (10, 70), 
                    cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)

        # 5. Show the image in a window
        cv2.imshow("Hand Tracking Test", image)

        # 6. Break the loop if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    cap.release()
    cv2.destroyAllWindows()