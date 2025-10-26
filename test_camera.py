import cv2

print("\nTesting cameras...")
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"✅ Camera {i} works! Frame shape: {frame.shape}")
        else:
            print(f"⚠️  Camera {i} opened but can't read frames")
        cap.release()
    else:
        print(f"❌ Camera {i} not available")