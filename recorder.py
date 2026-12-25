# Draws a line as I write with the tablet and shows where the pen is.

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QWidget


class Recorder(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SecondHand recorder")
        self.setCursor(Qt.CrossCursor)

        # get told where the pen is even when it's not touching
        self.setMouseTracking(True)
        self.setTabletTracking(True)

        self.strokes = []  # every line, each one a list of points
        self.pen_down = False
        self.pen_x = 0
        self.pen_y = 0

    def pen_touched(self, point):
        self.pen_down = True
        self.strokes.append([])
        self.pen_moved(point)

    def pen_moved(self, point):
        self.pen_x = point.x()
        self.pen_y = point.y()
        if self.pen_down:
            self.strokes[-1].append(point)
        self.update()  # asks Qt to call paintEvent

    def pen_lifted(self):
        self.pen_down = False

    # Qt calls this whenever the window needs drawing
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("white"))

        painter.setPen(QPen(QColor("black"), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        for stroke in self.strokes:
            painter.drawPoint(stroke[0])  # so a quick tap still makes a dot
            painter.drawPolyline(stroke)

        where = f"x {self.pen_x:.0f}  y {self.pen_y:.0f}"
        painter.drawText(self.rect().adjusted(12, 12, -12, -12), Qt.AlignTop | Qt.AlignRight, where)

    # the tablet pen
    def tabletEvent(self, event):
        kind = event.type()
        if kind == event.Type.TabletPress:
            self.pen_touched(event.position())
        elif kind == event.Type.TabletMove:
            self.pen_moved(event.position())
        elif kind == event.Type.TabletRelease:
            self.pen_lifted()
        event.accept()  # otherwise Qt sends the same thing again as a mouse

    # the mouse does the same, and some tablets pretend to be one
    def mousePressEvent(self, event):
        self.pen_touched(event.position())

    def mouseMoveEvent(self, event):
        self.pen_moved(event.position())

    def mouseReleaseEvent(self, event):
        self.pen_lifted()


# give us every point the pen sends, not just the newest one
QApplication.setAttribute(Qt.AA_CompressHighFrequencyEvents, False)
QApplication.setAttribute(Qt.AA_CompressTabletEvents, False)

app = QApplication(sys.argv)
window = Recorder()
window.showMaximized()
sys.exit(app.exec())
