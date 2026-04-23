#!/usr/bin/env python3

# type: ignore
# (OpenCV does not have type information)

# annotate.py - Video frame class annotation tool.
# Author: Bernhard Vorhofer

import sys
import cv2
import time
import csv


def printHelp():
    print("annotate.py - Video Frame Annotation Tool")
    print("")
    print("Usage:")
    print("  annotate.py <class-name>... <video-file> <out-file>")
    print("  annotate.py -h | --help")
    print("")
    print("Key Commands:")
    print("  q  quit")
    print("")
    print("  playback control")
    print("  k/space  play/pause")
    print("  +        skip forward one second")
    print("  -        reverse one second")
    print("  j        previous frame")
    print("  l        next frame")
    print("  0        go to beginning")
    print("")
    print("  classification")
    print("  1..9  assign class marker to current frame")
    print("  x     remove class marker from current frame")
    print("  s     save frame labels to CSV file")


def getFrameClass(frameNum):
    while frameNum >= 0:
        classIdx = frameLabels[frameNum]
        if classIdx != 0:
            return classNames[classIdx - 1]

        frameNum = frameNum - 1

    return "None"


def getFrameMarker(frameNum):
    classIdx = frameLabels[frameNum]
    if classIdx == 0:
        return "None"
    else:
        return classNames[classIdx - 1]


def writeLabels():
    with open(outFile, "w", newline="") as csvfile:
        writer = csv.writer(
            csvfile, delimiter=" ", quotechar='"', quoting=csv.QUOTE_MINIMAL
        )

        currentClass = "None"
        for i in range(videoFrameCount):
            classIdx = frameLabels[i]
            if classIdx != 0:
                currentClass = classNames[classIdx - 1]

            writer.writerow([str(i), currentClass])


def drawText(img, str, point, color):
    """Draw string str on image img at given point."""
    return cv2.putText(
        img=img,
        text=str,
        org=(point[0], point[1]),
        fontFace=cv2.FONT_HERSHEY_SIMPLEX,
        fontScale=1.0,
        color=color,
        thickness=2,
    )


def drawTextCentered(img, str, point, color):
    """Draw string str on image img centered on given point (tuple)."""

    textsize = cv2.getTextSize(
        text=str, fontFace=cv2.FONT_HERSHEY_SIMPLEX, fontScale=1, thickness=2
    )[0]

    return drawText(
        img, str, (point[0] - textsize[0] // 2, point[1] - textsize[1] // 2), color
    )


def drawOverlay(img):
    """Draw the playback overlay on the given image and return the new image."""

    global posFrames
    global posSeconds
    global videoFrameCount

    # Display info line
    posFrames = (
        int(cap.get(cv2.CAP_PROP_POS_FRAMES)) - 1
    )  # OpenCV frame count seems to be 1-based
    posSeconds = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
    drawText(
        img,
        f"{videoFile} F{posFrames:5.0f} T{posSeconds:7.2f}s Class: {getFrameClass(posFrames)} Marker: {getFrameMarker(posFrames)}(Q to quit)",
        (15, 50),
        (0, 255, 0),
    )

    # Display classes
    img = drawText(img, classHelpString, (15, 100), (0, 255, 0))

    # Display progress bar
    barHeight = int(0.025 * videoHeight)
    barWidth = int(round(0.9 * videoWidth * posFrames / videoFrameCount))
    barMaxWidth = int(round(0.9 * videoWidth))
    barX = int(0.05 * videoWidth)
    barY = int(0.95 * videoHeight)
    barBorderPx = 2
    barBorderPadding = 2
    img = cv2.rectangle(  # border
        img=img,
        pt1=(
            barX - barBorderPx - barBorderPadding,
            barY - barBorderPx - barBorderPadding,
        ),
        pt2=(
            barX + barMaxWidth + barBorderPx + barBorderPadding,
            barY + barHeight + barBorderPx + barBorderPadding,
        ),
        color=(0, 255, 0),
        thickness=barBorderPx,
    )
    img = cv2.rectangle(  # bar
        img=img,
        pt1=(barX, barY),
        pt2=(barX + barWidth, barY + barHeight),
        color=(0, 255, 0),
        thickness=-1,
    )

    # Display class labels above progress bar
    for i in range(len(frameLabels)):
        label = frameLabels[i]
        if label == 0:
            continue

        relPos = i / videoFrameCount
        x = int(barX + relPos * barMaxWidth)
        y = int(barY - 25)
        img = drawTextCentered(img, str(label), (x, y), (0, 255, 255))
        img = cv2.line(img, (x, barY), (x, barY + barHeight), (0, 255, 255), 2)

    return img


def drawFrame():
    """Draw a single frame."""

    global paused
    global pauseRequested
    global img
    global frame
    global exitRequested

    if not paused:
        ret, frame = cap.read()
        if not ret:
            print(f"cap.read() returned {ret}")
            exitRequested = True
            return

        if pauseRequested:
            paused = True
            pauseRequested = False

    # Make a copy of frame so the raw frame can be re-used (in paused mode)
    img = frame.copy()
    drawOverlay(img)

    cv2.imshow("Annotation Tool", img)


def processInput(timeout_ms):
    """Wait for input for at most timeout_ms and process key."""

    global pauseRequested
    global exitRequested
    global paused
    global frameLabels

    key = cv2.waitKey(timeout_ms) & 0xFF
    if key == ord("q"):
        exitRequested = True
        return
    elif key == ord("0"):
        pauseRequested = paused
        paused = False
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    elif key == ord("k") or key == ord(" "):
        paused = not paused
    elif key == ord("j"):
        paused = False
        pauseRequested = True
        cap.set(cv2.CAP_PROP_POS_FRAMES, posFrames - 2)
    elif key == ord("l"):
        paused = False
        pauseRequested = True
    elif key == ord("-"):
        cap.set(cv2.CAP_PROP_POS_MSEC, (posSeconds - 1) * 1000)
        pauseRequested = paused
        paused = False
    elif key == ord("+"):
        cap.set(cv2.CAP_PROP_POS_MSEC, (posSeconds + 1) * 1000)
        pauseRequested = paused
        paused = False
    elif key >= ord("1") and key <= ord("9"):
        classIdx = key - ord("1") + 1
        frameLabels[posFrames] = classIdx
    elif key == ord("x"):
        frameLabels[posFrames] = 0
    elif key == ord("s"):
        writeLabels()


def main():
    global classNames
    global videoFile
    global videoWidth
    global videoHeight
    global videoFps
    global videoDtSeconds
    global classHelpString
    global cap
    global paused
    global pauseRequested
    global exitRequested
    global frameLabels
    global videoFrameCount
    global outFile

    if len(sys.argv) < 2 or sys.argv[1] == "-h" or sys.argv[1] == "--help":
        printHelp()
        sys.exit(0)

    classNames = []
    videoFile = ""
    outFile = ""

    for arg in sys.argv[1:]:
        if videoFile != "":
            classNames.append(videoFile)

        if outFile != "":
            videoFile = outFile

        outFile = arg

    if len(classNames) == 0:
        print("Error: no classes specified")
        printHelp()
        sys.exit(-1)

    # Open video file
    cap = cv2.VideoCapture(videoFile)

    if not cap.isOpened():
        print("Could not open video file.")
        sys.exit(0)

    # Video properties
    videoWidth = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    videoHeight = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    videoFps = cap.get(cv2.CAP_PROP_FPS)
    videoDtSeconds = 1 / videoFps
    videoFrameCount = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # Print class/video info
    print(f"Classes ({len(classNames)}):")
    for c in classNames:
        print(f"  {c}")
    print("")

    print(f"Video file: {videoFile}")
    print(f"Video dimensions: {videoWidth}x{videoHeight}")
    print(f"Video fps: {videoFps}")

    # String with class numbers for display
    classHelpString = " ".join(
        [f"{i + 1}: {classNames[i]}" for i in range(len(classNames))]
    )

    # Initialize frame labels with zeros
    frameLabels = [0] * videoFrameCount

    paused = False  # video is currently paused
    pauseRequested = False  # video will be paused after next frame
    exitRequested = False  # program exit was requested

    while cap.isOpened() and not exitRequested:
        t_start = time.time()

        drawFrame()

        # Wait for input for (at most) the rest of this frame
        while True:
            dt_seconds = time.time() - t_start
            delay_ms = int(round((videoDtSeconds - dt_seconds) * 1000))

            if delay_ms <= 0:
                break

            processInput(delay_ms)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
