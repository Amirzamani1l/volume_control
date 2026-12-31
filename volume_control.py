"""Control the Windows master volume with a thumb-index pinch gesture.

Run on Windows with a webcam:

    python volume_control.py

Pinch thumb and index fingertip together to lower the volume, spread
them apart to raise it. Press ``q`` (or Esc) in the preview window to
quit.

The pinch-distance -> volume mapping lives in ``volume_mapping.py`` so it
can be unit-tested without a webcam, OpenCV, MediaPipe or Windows audio.
Heavy/platform imports therefore happen inside :func:`main`, which also
means ``python volume_control.py --help`` works anywhere.
"""

import argparse
import math
import sys
import time

from volume_mapping import (
    MAX_PINCH_PX,
    MIN_PINCH_PX,
    pinch_to_bar_y,
    pinch_to_percent,
    pinch_to_volume_level,
    smooth,
)

CAM_WIDTH, CAM_HEIGHT = 640, 480
# Weight given to each new pinch sample; lower = steadier but laggier.
SMOOTHING_NEW_WEIGHT = 0.35


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Control Windows volume with a thumb-index pinch gesture."
    )
    parser.add_argument("--camera", type=int, default=0,
                        help="webcam index (default: 0)")
    parser.add_argument("--min-distance", type=float, default=MIN_PINCH_PX,
                        help="pinch distance in px mapped to minimum volume "
                             f"(default: {MIN_PINCH_PX:g})")
    parser.add_argument("--max-distance", type=float, default=MAX_PINCH_PX,
                        help="pinch distance in px mapped to maximum volume "
                             f"(default: {MAX_PINCH_PX:g})")
    args = parser.parse_args(argv)
    if args.max_distance <= args.min_distance:
        parser.error("--max-distance must be greater than --min-distance")
    return args


def main(argv=None):
    args = parse_args(argv)

    try:
        import cv2
        import mediapipe as mp
        from comtypes import CLSCTX_ALL
        from ctypes import cast, POINTER
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    except ImportError as exc:
        print(f"Missing dependency ({exc.name}). Install with:\n"
              "    pip install -r requirements.txt\n"
              "Note: pycaw/comtypes only work on Windows.",
              file=sys.stderr)
        return 1

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_HEIGHT)
    if not cap.isOpened():
        print(f"Could not open webcam {args.camera}. Is another app using "
              "it? Try a different --camera index.", file=sys.stderr)
        return 1

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1)
    mp_draw = mp.solutions.drawing_utils

    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    min_vol, max_vol = volume.GetVolumeRange()[:2]

    vol_bar = 400
    vol_per = 0.0
    smoothed_length = None
    prev_time = time.time()

    print("Volume control running. Pinch thumb + index to change volume; "
          "press q to quit.")
    try:
        while True:
            success, img = cap.read()
            if not success or img is None:
                print("Webcam stopped returning frames; exiting.",
                      file=sys.stderr)
                break

            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)

            if results.multi_hand_landmarks:
                hand_lms = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(img, hand_lms,
                                       mp_hands.HAND_CONNECTIONS)
                h, w = img.shape[:2]
                thumb = hand_lms.landmark[4]
                index = hand_lms.landmark[8]
                x1, y1 = int(thumb.x * w), int(thumb.y * h)
                x2, y2 = int(index.x * w), int(index.y * h)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

                length = math.hypot(x2 - x1, y2 - y1)
                smoothed_length = smooth(smoothed_length, length,
                                         SMOOTHING_NEW_WEIGHT)

                vol = pinch_to_volume_level(smoothed_length, min_vol, max_vol,
                                            args.min_distance,
                                            args.max_distance)
                vol_bar = pinch_to_bar_y(smoothed_length,
                                         min_px=args.min_distance,
                                         max_px=args.max_distance)
                vol_per = pinch_to_percent(smoothed_length,
                                           args.min_distance,
                                           args.max_distance)
                volume.SetMasterVolumeLevel(vol, None)

                cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                cv2.circle(img, (x2, y2), 15, (255, 0, 255), cv2.FILLED)
                cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
                midpoint_color = (0, 255, 0) if length < args.min_distance \
                    else (255, 0, 255)
                cv2.circle(img, (cx, cy), 15, midpoint_color, cv2.FILLED)
            else:
                # Forget the smoothed sample so re-entering the frame does
                # not drag the volume from a stale position.
                smoothed_length = None

            cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
            cv2.rectangle(img, (50, int(vol_bar)), (85, 400), (255, 0, 0),
                          cv2.FILLED)
            cv2.putText(img, f"{int(vol_per)} %", (40, 450),
                        cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)

            now = time.time()
            elapsed = now - prev_time
            prev_time = now
            if elapsed > 0:
                cv2.putText(img, f"FPS: {int(1 / elapsed)}", (40, 50),
                            cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)

            cv2.imshow("Volume Control", img)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):  # q or Esc
                break
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
