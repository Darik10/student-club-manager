from flask import Flask, request, render_template, redirect, jsonify
from cs50 import SQL


app = Flask(__name__)

db = SQL("sqlite:///students.db")


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/students")
def students_page():
    return render_template("students.html")

@app.route("/clubs")
def clubs_page():
    return render_template("clubs.html")

@app.route("/register")
def register_page():
    return render_template("register.html")


@app.route("/api/memberships")
def memberships():
    rows = db.execute("""
        SELECT s.name AS student, c.club_name AS club
        FROM registered_clubs rc
        JOIN students s ON s.id = rc.student_id
        JOIN clubs c ON c.id = rc.club_id
        ORDER BY c.club_name, s.name
    """)
    return jsonify({"memberships": rows})


@app.route("/api/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        name = request.form.get("name", "").strip()

        age = request.form.get("age")
        
        if not name:
              return jsonify({"success": False,
                                       "message": "Please provide student name"})
        old_name = db.execute("SELECT * FROM students where name = ?", name)
        if old_name and old_name[0]["name"] == name:
            return jsonify({
                            "success": False,
                            "message": "Student already registered!"
                        })

        if name and age:
            db.execute("INSERT INTO students (name, age) VALUES (?,?)", name, int(age))
            return jsonify({"success": True,
                             "message": "Student Added"})
                    

        elif name and not age:
            db.execute("INSERT INTO students (name) VALUES (?)", name)
            return jsonify({"success": True,
                           "message": "Student Added"})
        
                            

    else:
        students = db.execute("SELECT * FROM students")

        return jsonify({
            "students": students
        })



@app.route("/api/clubs", methods=["GET", "POST"])
def add_clubs():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        activity = request.form.get("activity", "").strip()

        if not name:
            return jsonify({
                "success": False,
                "message": "Please provide club name!"
            })




        old_club = db.execute("SELECT * FROM clubs WHERE club_name = ?", name)
        if old_club and old_club[0]["club_name"] == name:
            return jsonify({
                            "success": False,
                            "message": "Club already registered!"
                                    })

        if name and activity:
            db.execute("INSERT INTO clubs (club_name, activity) VALUES (?, ?)", name, activity)

        else:
            db.execute("INSERT INTO clubs (club_name) VALUES (?)", name)

        return jsonify({
            "success": True,
            "message": "Club added"  
        })

    else:
        clubs = db.execute("SELECT * FROM clubs")

        return jsonify(
            {"clubs": clubs}
        )



# register club for students
@app.route("/api/register_clubs", methods=["GET", "POST"])
def register_clubs():
    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        club_id = request.form.get("club_id", "").strip()
        
        if not student_id or not club_id:
            return jsonify({
                "success": False,
                "message": "Pleae select correct student and club"
            })

        old = db.execute("SELECT * FROM registered_clubs WHERE student_id = ? AND club_id = ?", student_id, club_id)

        if old:
            return jsonify({
                            "success": False,
                            "message": "student already registered in the club"
                        }) 

        std_id_check = db.execute("SELECT * FROM students where id = ?", int(student_id))
        club_check = db.execute("SELECT * FROM clubs where id = ?", int(club_id))

        if not std_id_check:
            return jsonify({
                "success": False,
                "message": "Student not found!"
            })

        if not club_check:
                    return jsonify({
                        "success": False,
                        "message": "Club not found!"
                    })
          

        db.execute("INSERT INTO registered_clubs (student_id, club_id) VALUES (?,?)", int(student_id), int(club_id))

        return jsonify({
            "success": True,
             "message": "Clubs registered for the student"
        })

    else:
        clubs = db.execute("SELECT * FROM clubs")
        students = db.execute("SELECT * FROM students")

        return jsonify({
            "students": students,
            "clubs": clubs
        })

    