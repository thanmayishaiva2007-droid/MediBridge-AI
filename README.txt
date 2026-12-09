MEDIBRIDGE AI - QUICK START
===========================

1. Open this folder in VS Code.
2. Open Terminal in the project folder.
3. Create and activate a virtual environment:

   Windows:
   python -m venv venv
   venv\Scripts\activate

   macOS/Linux:
   python3 -m venv venv
   source venv/bin/activate

4. Install packages:
   pip install -r requirements.txt

5. Start the app:
   python app.py

6. Open:
   http://127.0.0.1:5000

The SQLite database is created and seeded automatically on first run.
To reset the demo data, stop the server, delete instance/medibridge.db,
and run python app.py again.

IMPORTANT DATA NOTE:
The challenge's sample inventory quantities are retained:
Medicine X: Facility A 5, B 100, C 20
Medicine Y: Facility A 80, B 10, C 15
Medicine Z: Facility A 20, B 15, C 120

Daily consumption and expiry dates are illustrative assumptions because
they were not included in the supplied challenge example. This is a
decision-support prototype with simulated data, not a live hospital system.
All transfer suggestions require authorized human review.
