# import cv2
# import numpy as np
# import pyautogui
# from GestureRecogniser import HandDetector # Import our new class
# import math

# # -----------------
# # GLOBAL VARIABLES
# # -----------------
# WEBCAM_WIDTH, WEBCAM_HEIGHT = 640, 480
# SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
# SMOOTHENING = 7  # How much to smoothen the mouse movement (higher = more smooth)

# # --- NEW VARIABLES ---
# # This creates a 100-pixel padding on the left/right and a 100-pixel padding on the top/bottom
# # (100, 100) is the top-left corner of the active zone
# # (540, 380) is the bottom-right
# FRAME_PADDING_X = 100
# FRAME_PADDING_Y = 100
# # ---------------------

# # Previous and current locations for smoothing
# prev_loc_x, prev_loc_y = 0, 0
# curr_loc_x, curr_loc_y = 0, 0
# # -----------------

# def main():
#     # 1. Initialize Hand Detector and Webcam
#     detector = HandDetector(max_hands=1, min_detection_con=0.7)
#     cap = cv2.VideoCapture(0)
#     cap.set(3, WEBCAM_WIDTH)
#     cap.set(4, WEBCAM_HEIGHT)

#     print(f"Screen size: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
#     print("Starting gesture control. Press 'q' to quit.")

#     while True:
#         # 2. Read a frame from the webcam
#         success, image = cap.read()
#         if not success:
#             break
        
#         image = cv2.flip(image, 1)

#         # 3. Use our HandDetector to find a hand
#         image = detector.find_hands(image)
#         landmark_list = detector.find_position(image)

#         # --- NEW ---
#         # Draw the "active zone" rectangle on the screen for a visual guide
#         cv2.rectangle(image, (FRAME_PADDING_X, FRAME_PADDING_Y), 
#                       (WEBCAM_WIDTH - FRAME_PADDING_X, WEBCAM_HEIGHT - FRAME_PADDING_Y), 
#                       (255, 255, 0), 2) # A light blue rectangle
#         # -----------

#         # 4. Check if a hand was found
#         if len(landmark_list) != 0:
            
#             # --- Get key landmark positions ---
#             index_x, index_y = landmark_list[8][1], landmark_list[8][2] 
#             thumb_x, thumb_y = landmark_list[4][1], landmark_list[4][2] 
            
#             cv2.circle(image, (index_x, index_y), 10, (255, 0, 255), cv2.FILLED)
#             # (No need to draw thumb circle unless we're using it for click)

#             # 5. GESTURE 1: "Moving Mode" (Index finger is up)
#             if landmark_list[8][2] < landmark_list[6][2]: # Tip (8) is above joint (6)
                
#                 # --- NEW: Clip the values ---
#                 # This forces the x, y to stay *inside* our active zone
#                 clipped_x = np.clip(index_x, FRAME_PADDING_X, WEBCAM_WIDTH - FRAME_PADDING_X)
#                 clipped_y = np.clip(index_y, FRAME_PADDING_Y, WEBCAM_HEIGHT - FRAME_PADDING_Y)
#                 # --------------------------

#                 # --- CHANGED: Convert Coordinates ---
#                 # Map from the NEW active zone range, not the full webcam range
#                 screen_x = np.interp(clipped_x, (FRAME_PADDING_X, WEBCAM_WIDTH - FRAME_PADDING_X), (0, SCREEN_WIDTH))
#                 screen_y = np.interp(clipped_y, (FRAME_PADDING_Y, WEBCAM_HEIGHT - FRAME_PADDING_Y), (0, SCREEN_HEIGHT))
#                 # -----------------------------------

#                 # --- Smoothen the Movement ---
#                 global curr_loc_x, curr_loc_y, prev_loc_x, prev_loc_y
#                 curr_loc_x = prev_loc_x + (screen_x - prev_loc_x) / SMOOTHENING
#                 curr_loc_y = prev_loc_y + (screen_y - prev_loc_y) / SMOOTHENING

#                 # --- Move the Mouse ---
#                 pyautogui.moveTo(curr_loc_x, curr_loc_y)
                
#                 prev_loc_x, prev_loc_y = curr_loc_x, curr_loc_y

#             # 6. GESTURE 2: "Clicking Mode" (Index and Thumb tips are close)
#             distance = math.hypot(index_x - thumb_x, index_y - thumb_y)
            
#             if distance < 40:
#                 cv2.circle(image, (index_x, index_y), 15, (0, 255, 0), cv2.FILLED)
#                 pyautogui.click()
#                 print("CLICK!")
#                 cv2.waitKey(200)
        
#         # 7. Display the image
#         cv2.imshow("Gesture Controller", image)

#         # 8. Quit key
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     # 9. Release resources
#     cap.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     main()


import cv2
import numpy as np
import pyautogui
from GestureRecogniser import HandDetector
import math
import time

# -----------------
# GLOBAL VARIABLES
# -----------------
WEBCAM_WIDTH, WEBCAM_HEIGHT = 640, 480
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
SMOOTHENING = 7  
FRAME_PADDING_X = 100
FRAME_PADDING_Y = 100

prev_loc_x, prev_loc_y = 0, 0
curr_loc_x, curr_loc_y = 0, 0

TIP_IDS = [4, 8, 12, 16, 20] # Thumb, Index, Middle, Ring, Pinky

# --- NEW: Swipe Gesture Variables ---
SWIPE_THRESHOLD = 150   # Min pixels your hand must move to trigger a swipe
SWIPE_COOLDOWN = 1.0    # 1 second cooldown after a swipe
swipe_state = "idle"    # Can be "idle", "tracking", or "cooldown"
swipe_start_x = 0
swipe_start_time = 0
# -----------------------------------

def main():
    detector = HandDetector(max_hands=1, min_detection_con=0.7)
    cap = cv2.VideoCapture(0)
    cap.set(3, WEBCAM_WIDTH)
    cap.set(4, WEBCAM_HEIGHT)

    print("Starting gesture control. Press 'q' to quit.")
    print("- Index Finger: Move Mouse")
    print("- Index + Thumb Pinch: Click")
    print("- Open Palm + Swipe Left/Right: Switch Applications")

    while True:
        success, image = cap.read()
        if not success:
            break
        
        image = cv2.flip(image, 1)
        image = detector.find_hands(image)
        landmark_list = detector.find_position(image)

        cv2.rectangle(image, (FRAME_PADDING_X, FRAME_PADDING_Y), 
                      (WEBCAM_WIDTH - FRAME_PADDING_X, WEBCAM_HEIGHT - FRAME_PADDING_Y), 
                      (255, 255, 0), 2) 

        if len(landmark_list) != 0:
            
            # --- Get key landmark positions ---
            # We use the wrist (0) for stable X-tracking
            wrist_x = landmark_list[0][1]
            index_x, index_y = landmark_list[8][1], landmark_list[8][2] 
            thumb_x, thumb_y = landmark_list[4][1], landmark_list[4][2] 

            # --- Finger Counting Logic ---
            fingers_up = []
            # Thumb (Note: this is for a RIGHT hand in a flipped image)
            if landmark_list[TIP_IDS[0]][1] < landmark_list[TIP_IDS[0] - 1][1]:
                fingers_up.append(1)
            else:
                fingers_up.append(0)
            # Other 4 fingers
            for i in range(1, 5):
                if landmark_list[TIP_IDS[i]][2] < landmark_list[TIP_IDS[i] - 2][2]:
                    fingers_up.append(1)
                else:
                    fingers_up.append(0)
            
            # Check for an open palm: [1, 1, 1, 1, 1]
            is_open_palm = (fingers_up == [1, 1, 1, 1, 1])

            # --- NEW: Swipe Gesture State Machine ---
            global swipe_state, swipe_start_x, swipe_start_time
            current_time = time.time()

            # 1. If in COOLDOWN, check if time is up
            if swipe_state == "cooldown":
                if (current_time - swipe_start_time) > SWIPE_COOLDOWN:
                    swipe_state = "idle"
                    print("Swipe state: IDLE")

            # 2. If IDLE, look for a gesture to start tracking
            elif swipe_state == "idle":
                if is_open_palm:
                    swipe_state = "tracking"
                    swipe_start_x = wrist_x
                    print(f"Swipe state: TRACKING (start_x={swipe_start_x})")
            
            # 3. If TRACKING, check for movement
            elif swipe_state == "tracking":
                if is_open_palm:
                    distance_moved = wrist_x - swipe_start_x
                    
                    # --- SWIPE RIGHT (App Switch Forward) ---
                    if distance_moved > SWIPE_THRESHOLD:
                        print("SWIPE RIGHT -> (Alt+Tab)")
                        pyautogui.hotkey('alt', 'tab')
                        swipe_state = "cooldown"
                        swipe_start_time = current_time

                    # --- SWIPE LEFT (App Switch Backward) ---
                    elif distance_moved < -SWIPE_THRESHOLD:
                        print("<- SWIPE LEFT (Alt+Shift+Tab)")
                        pyautogui.hotkey('alt', 'shift', 'tab')
                        swipe_state = "cooldown"
                        swipe_start_time = current_time
                
                # If hand is no longer an open palm, cancel the swipe
                else:
                    swipe_state = "idle"
                    print("Swipe cancelled (gesture changed)")
            
            # --- GESTURES (only run if NOT in the middle of a swipe) ---
            if swipe_state != "tracking":
                # GESTURE: Click (Pinch)
                distance = math.hypot(index_x - thumb_x, index_y - thumb_y)
                if distance < 40:
                    cv2.circle(image, (index_x, index_y), 15, (0, 255, 0), cv2.FILLED)
                    pyautogui.click()
                    print("CLICK!")
                    cv2.waitKey(300) # 0.3 second delay
                
                # GESTURE: Move (Index Finger)
                # Check if *only* the index finger is up
                elif fingers_up == [0, 1, 0, 0, 0]:
                    cv2.circle(image, (index_x, index_y), 10, (255, 0, 255), cv2.FILLED)
                    
                    clipped_x = np.clip(index_x, FRAME_PADDING_X, WEBCAM_WIDTH - FRAME_PADDING_X)
                    clipped_y = np.clip(index_y, FRAME_PADDING_Y, WEBCAM_HEIGHT - FRAME_PADDING_Y)

                    screen_x = np.interp(clipped_x, (FRAME_PADDING_X, WEBCAM_WIDTH - FRAME_PADDING_X), (0, SCREEN_WIDTH))
                    screen_y = np.interp(clipped_y, (FRAME_PADDING_Y, WEBCAM_HEIGHT - FRAME_PADDING_Y), (0, SCREEN_HEIGHT))

                    global curr_loc_x, curr_loc_y, prev_loc_x, prev_loc_y
                    curr_loc_x = prev_loc_x + (screen_x - prev_loc_x) / SMOOTHENING
                    curr_loc_y = prev_loc_y + (screen_y - prev_loc_y) / SMOOTHENING
                    
                    pyautogui.moveTo(curr_loc_x, curr_loc_y)
                    prev_loc_x, prev_loc_y = curr_loc_x, curr_loc_y
        
        # If no hand is detected, reset swipe state
        else:
            if swipe_state == "tracking":
                print("Swipe cancelled (hand lost)")
            swipe_state = "idle"

        # Display the image
        cv2.imshow("Gesture Controller", image)

        # Quit key
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()