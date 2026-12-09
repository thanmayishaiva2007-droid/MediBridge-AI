from database import get_db, init_db

def seed():
    init_db()
    with get_db() as db:
        if db.execute("SELECT COUNT(*) FROM facilities").fetchone()[0]:
            return
        facilities = [
            ("Facility A", "Bengaluru", 12.9716, 77.5946),
            ("Facility B", "Mysuru", 12.2958, 76.6394),
            ("Facility C", "Mandya", 12.5218, 76.8951),
        ]
        db.executemany("INSERT INTO facilities(name,city,latitude,longitude) VALUES(?,?,?,?)", facilities)
        meds = [("Medicine X","Essential"),("Medicine Y","Antibiotic"),("Medicine Z","Chronic care")]
        db.executemany("INSERT INTO medicines(name,category) VALUES(?,?)", meds)

        # Stock quantities follow the supplied challenge example.
        # Daily consumption and expiry dates are illustrative demo assumptions,
        # because the challenge example does not provide these fields.
        rows = [
            ("Facility A","Medicine X",5,1.25,"2027-05-20","X-A-101"),
            ("Facility B","Medicine X",100,3.0,"2027-01-15","X-B-204"),
            ("Facility C","Medicine X",20,1.0,"2027-03-10","X-C-309"),
            ("Facility A","Medicine Y",80,4.0,"2027-06-15","Y-A-110"),
            ("Facility B","Medicine Y",10,1.0,"2027-04-01","Y-B-215"),
            ("Facility C","Medicine Y",15,2.0,"2027-04-20","Y-C-318"),
            ("Facility A","Medicine Z",20,1.0,"2027-08-01","Z-A-120"),
            ("Facility B","Medicine Z",15,2.0,"2027-07-01","Z-B-225"),
            ("Facility C","Medicine Z",120,3.0,"2027-02-01","Z-C-330"),
        ]
        for facility, med, qty, use, expiry, batch in rows:
            fid = db.execute("SELECT id FROM facilities WHERE name=?", (facility,)).fetchone()[0]
            mid = db.execute("SELECT id FROM medicines WHERE name=?", (med,)).fetchone()[0]
            db.execute("""INSERT INTO inventory(facility_id,medicine_id,quantity,daily_use,expiry_date,batch)
                          VALUES(?,?,?,?,?,?)""", (fid,mid,qty,use,expiry,batch))
