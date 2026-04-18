import cv2

def draw_arrow(frame, start, end, label):
    cv2.arrowedLine(frame, start, end, (0, 0, 255), 3, tipLength=0.4)
    cv2.putText(frame, label, (start[0], start[1]-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

def draw_box(frame, box, label, color):
    x,y,w,h = box
    cv2.rectangle(frame, (x,y), (x+w,y+h), color, 2)
    cv2.putText(frame, label, (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

def draw_contour(frame, contour, label):
    cv2.drawContours(frame, [contour], -1, (0,255,255), 2)
    x,y,w,h = cv2.boundingRect(contour)
    cv2.putText(frame, label, (x,y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2)
