# Draws a line as I write with the tablet and shows where the pen is.
# The tablet makes everything too wide, so it's measured once and corrected.

import math
import sys

from PySide6.QtCore import QPointF, QSettings, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


# how many times a line goes around a point. a full circle is 1
def turns_around(line, middle):
    total = 0
    for a, b in zip(line, line[1:]):
        before = math.atan2(a.y() - middle.y(), a.x() - middle.x())
        after = math.atan2(b.y() - middle.y(), b.x() - middle.x())
        # going past the left side jumps from 180 to -180 degrees
        total += math.remainder(after - before, 2 * math.pi)
    return abs(total) / (2 * math.pi)


class Page(QWidget):
    def __init__(self):
        super().__init__()
        self.setCursor(Qt.BlankCursor)  # we draw our own dot instead

        # get told where the pen is even when it's not touching
        self.setMouseTracking(True)
        self.setTabletTracking(True)

        self.strokes = []  # every line, each one a list of points
        self.pen_down = False
        self.pen = QPointF(0, 0)

        self.where = QLabel()
        self.hint = QLabel()
        self.hint.setStyleSheet("font-size: 24px")
        self.measure = QPushButton()
        self.measure.clicked.connect(self.start_measuring)

        # how many times wider the tablet makes everything. 1 = no stretch
        # use the last measurement. it has to be redone if the screens change
        self.settings = QSettings("SecondHand", "recorder")
        self.stretch = float(self.settings.value("stretch", 0))
        self.measuring = False
        self.showing_result = False
        if self.stretch > 0:
            self.show_stretch()
        else:
            self.start_measuring()

    def show_stretch(self):
        self.measure.setText(f"Stretch {self.stretch:.2f} (measure again)")

    def start_measuring(self):
        self.strokes = []
        self.stretch = 1
        self.measuring = True
        self.showing_result = False
        self.measure.setText("Measure stretch")
        self.hint.setText("First, trace around a coin or a cup without lifting the pen")
        self.update()

    # a traced circle should be as wide as it is tall.
    # if it comes out 3 times wider, the stretch is 3
    def finish_measuring(self):
        circle = self.strokes.pop()
        left = min(p.x() for p in circle)
        right = max(p.x() for p in circle)
        top = min(p.y() for p in circle)
        bottom = max(p.y() for p in circle)
        middle = QPointF((left + right) / 2, (top + bottom) / 2)

        if bottom - top < 80 or turns_around(circle, middle) < 0.9:
            self.hint.setText("That wasn't a full circle. Trace all the way around in one go")
            self.update()
            return

        self.stretch = (right - left) / (bottom - top)
        self.settings.setValue("stretch", self.stretch)
        self.measuring = False
        self.show_stretch()

        # show the circle again without the stretch, to see if it worked
        self.strokes = [[QPointF(p.x() / self.stretch, p.y()) for p in circle]]
        self.showing_result = True
        self.hint.setText("Does this look round? If yes, start writing. If not, measure again")
        self.update()

    def pen_touched(self, point):
        if self.showing_result:
            self.showing_result = False
            self.strokes = []
            self.hint.setText("")
        self.pen_down = True
        self.strokes.append([])
        self.pen_moved(point)

    def pen_moved(self, point):
        self.pen = QPointF(point.x() / self.stretch, point.y())
        self.where.setText(f"x {self.pen.x():.0f}  y {self.pen.y():.0f}")
        if self.pen_down:
            self.strokes[-1].append(self.pen)
        self.update()  # asks Qt to call paintEvent

    def pen_lifted(self):
        if not self.pen_down:
            return
        self.pen_down = False
        if self.measuring:
            self.finish_measuring()

    # Qt calls this whenever the page needs drawing
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("white"))

        painter.setPen(QPen(QColor("black"), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        for stroke in self.strokes:
            painter.drawPoint(stroke[0])  # so a quick tap still makes a dot
            painter.drawPolyline(stroke)

        # the normal cursor is still stretched, so show a dot where the ink goes
        painter.setPen(QPen(QColor("red"), 6, Qt.SolidLine, Qt.RoundCap))
        painter.drawPoint(self.pen)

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
page = Page()

# a bar along the top, and the page fills the rest
bar = QHBoxLayout()
bar.setContentsMargins(12, 8, 12, 8)
bar.setSpacing(16)
bar.addWidget(page.measure)
bar.addWidget(page.hint)
bar.addStretch()
bar.addWidget(page.where)

window = QWidget()
window.setWindowTitle("SecondHand recorder")
layout = QVBoxLayout(window)
layout.setContentsMargins(0, 0, 0, 0)
layout.setSpacing(0)
layout.addLayout(bar)
layout.addWidget(page, 1)

window.resize(1200, 800)
window.showMaximized()
sys.exit(app.exec())
