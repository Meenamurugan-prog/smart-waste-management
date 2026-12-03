import logging
import os
from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

from database import connect, create_tables

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

app = Flask(__name__)
# In production, set SECRET_KEY as an environment variable (never commit it).
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

# Make sure the tables exist when the server starts (also under gunicorn).
create_tables()


@app.route("/")
def index():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT bin_id, location, fill_level FROM bins ORDER BY bin_id")
    bins = cur.fetchall()
    conn.close()
    return render_template("index.html", bins=bins)


@app.route("/add", methods=["POST"])
def add_bin():
    location = request.form.get("location", "").strip()
    if location == "":
        logging.warning("Add bin rejected: empty location")
        flash("Location cannot be empty", "error")
        return redirect(url_for("index"))
    conn = connect()
    cur = conn.cursor()
    cur.execute("INSERT INTO bins (location) VALUES (?)", (location,))
    conn.commit()
    conn.close()
    logging.info("Bin added: %s", location)
    flash("Bin added successfully", "ok")
    return redirect(url_for("index"))


@app.route("/update", methods=["POST"])
def update_fill_level():
    try:
        bin_id = int(request.form.get("bin_id", ""))
        level = int(request.form.get("level", ""))
    except ValueError:
        logging.warning("Update rejected: non-numeric input")
        flash("Please enter numbers only", "error")
        return redirect(url_for("index"))
    if level < 0 or level > 100:
        logging.warning("Update rejected: level %s out of range", level)
        flash("Fill level must be between 0 and 100", "error")
        return redirect(url_for("index"))
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE bins SET fill_level = ? WHERE bin_id = ?", (level, bin_id))
    found = cur.rowcount > 0
    conn.commit()
    conn.close()
    if found:
        logging.info("Bin %s fill level set to %s", bin_id, level)
        flash("Fill level updated", "ok")
    else:
        logging.warning("Update rejected: bin %s not found", bin_id)
        flash("Bin not found", "error")
    return redirect(url_for("index"))


@app.route("/collect/<int:bin_id>", methods=["POST"])
def collect_bin(bin_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT fill_level FROM bins WHERE bin_id = ?", (bin_id,))
    if cur.fetchone() is None:
        conn.close()
        logging.warning("Collect rejected: bin %s not found", bin_id)
        flash("Bin not found", "error")
        return redirect(url_for("index"))
    cur.execute(
        "INSERT INTO collections (bin_id, collected_on) VALUES (?, ?)",
        (bin_id, str(date.today())),
    )
    cur.execute("UPDATE bins SET fill_level = 0 WHERE bin_id = ?", (bin_id,))
    conn.commit()
    conn.close()
    logging.info("Bin %s collected", bin_id)
    flash("Bin %d collected. Fill level reset to 0%%" % bin_id, "ok")
    return redirect(url_for("index"))


@app.route("/alerts")
def alerts():
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT bin_id, location, fill_level FROM bins WHERE fill_level >= 80"
    )
    bins = cur.fetchall()
    conn.close()
    return render_template("alerts.html", bins=bins)


@app.route("/report")
def report():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bins")
    total_bins = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM collections")
    total_collections = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM bins WHERE fill_level >= 80")
    full_bins = cur.fetchone()[0]
    cur.execute("""
        SELECT bins.location, COUNT(collections.collection_id) AS times
        FROM bins
        LEFT JOIN collections ON bins.bin_id = collections.bin_id
        GROUP BY bins.bin_id
        ORDER BY times DESC
    """)
    per_bin = cur.fetchall()
    conn.close()
    return render_template(
        "report.html",
        total_bins=total_bins,
        total_collections=total_collections,
        full_bins=full_bins,
        per_bin=per_bin,
    )


@app.route("/health")
def health():
    # Used by uptime monitors to check that the app and database respond.
    conn = connect()
    conn.execute("SELECT 1")
    conn.close()
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=False)
