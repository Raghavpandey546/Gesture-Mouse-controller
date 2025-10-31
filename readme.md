# ✋ AI Hand Gesture Controller (with Swipe Navigation)

This project turns your **hand movements into computer controls** using **OpenCV**, **MediaPipe**, and **PyAutoGUI**.  
You can move your mouse, click, and even **switch between applications** — just with hand gestures captured by your webcam!

---

## 🎯 Features

✅ **Mouse Control**
- Move your mouse by moving your **index finger**  
- Smooth, real-time cursor movement  

✅ **Click Gesture**
- **Pinch** (thumb + index finger close together) to click  

✅ **Swipe Gesture**
- **Open palm + swipe right** → Switch to the next application (`Alt + Tab`)  
- **Open palm + swipe left** → Switch to the previous application (`Alt + Shift + Tab`)  
- Built-in cooldown system to prevent multiple swipes from one gesture  

---

## 🧠 Tech Stack

| Library | Purpose |
|----------|----------|
| **OpenCV** | Video capture and image processing |
| **NumPy** | Mathematical and coordinate calculations |
| **PyAutoGUI** | Mouse and keyboard automation |
| **MediaPipe** (via `GestureRecogniser`) | Real-time hand landmark detection |
| **Math / Time** | Gesture timing, distance, and cooldown logic |

---