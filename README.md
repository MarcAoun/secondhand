# SecondHand – Handwriting Cloning AI

The goal is an AI that learns one person's handwriting (mine) and can write new sentences in it.

Right now there's only the start of the recorder, the page I'll use to collect my handwriting from a drawing tablet. Open `recorder.html` in a browser and write. Refresh to clear.

I'm moving the recorder to Python. So far `recorder.py` draws and corrects the stretch, but it can't clean up or save yet, so `recorder.html` is still the one to use for that. To try the Python one:

    pip install -r requirements.txt
    python recorder.py

My tablet spreads its small surface over the whole desktop, so everything comes out too wide. To correct for that, click "Measure stretch" and trace around a coin or a cup on the tablet. It should come out as a circle, so however much wider it is than tall is how much to squeeze. Measure again after changing which screens are on.

"Save my strokes" (Chrome or Edge) writes a JSON file with every point the pen went through: x, y and the time in milliseconds. Each line is its own list, so the end of a list is where the pen lifted. The clean up slider only changes how the writing looks on screen. The file always has the original points.
