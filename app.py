import csv
import io
import os
from flask import (
    Flask,
    Response,
    abort,
    jsonify,
    render_template,
    request,
    send_from_directory,
)

from face_utils import BASE_DIR, DATA_DIR, is_valid_usn, normalize_usn
from web_service import (
    decode_base64_image,
    detect_largest_face,
    get_dataset_summary,
    parse_uploaded_csv,
    read_attendance_csv,
    recognize_faces_in_frame,
    repo,
    save_face_sample,
    train_lbph_model,
    write_attendance_csv,
)

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload


# ==================== Page Routes ====================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/students")
def students_page():
    return render_template("students.html")


@app.route("/train")
def train_page():
    return render_template("train.html")


@app.route("/recognize")
def recognize_page():
    return render_template("recognize.html")


@app.route("/attendance")
def attendance_page():
    return render_template("attendance.html")


@app.route("/photos")
def photos_page():
    return render_template("photos.html", summary=get_dataset_summary())


@app.route("/developer")
def developer_page():
    return render_template("developer.html")


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.route("/assets/<path:filename>")
def serve_assets(filename):
    return send_from_directory(os.path.join(BASE_DIR, "assets"), filename)


@app.route("/dataset-image/<path:filename>")
def serve_dataset_image(filename):
    safe_name = os.path.basename(filename)
    if safe_name and not os.path.exists(os.path.join(DATA_DIR, safe_name)):
        repo.sync_face_samples_to_disk()
    if not safe_name or not os.path.exists(os.path.join(DATA_DIR, safe_name)):
        abort(404)
    return send_from_directory(DATA_DIR, safe_name)


@app.after_request
def _disable_api_cache(response):
    if request.path.startswith("/api/") or request.path == "/health":
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@app.route("/health")
def health():
    students = repo.list_students()
    return jsonify(
        {"status": "ok", "db_backend": repo.backend, "student_count": len(students)}
    )


# ==================== Student APIs ====================
def _validate_student_payload(data):
    dep = str(data.get("Dep", "")).strip()
    name = str(data.get("Name", "")).strip()
    usn = normalize_usn(data.get("USN", ""))

    if not dep or dep == "Select Department" or not name or not usn:
        return None, "Department, USN, and Student Name are required."
    if not is_valid_usn(usn):
        return None, "USN must follow the format like 4GW25CS097."

    cleaned = dict(data)
    cleaned["USN"] = usn
    cleaned["Name"] = name
    cleaned["Dep"] = dep
    return cleaned, None


@app.route("/api/students", methods=["GET"])
def api_list_students():
    field = request.args.get("by", "")
    term = request.args.get("q", "")
    rows = repo.search_students(field, term)
    return jsonify({"students": rows, "db_backend": repo.backend})


@app.route("/api/students", methods=["POST"])
def api_add_student():
    data = request.get_json(silent=True) or {}
    cleaned, err = _validate_student_payload(data)
    if err:
        return jsonify({"error": err}), 400
    try:
        repo.add_student(cleaned)
        return jsonify({"message": "Student details added successfully.", "usn": cleaned["USN"]})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/students/<usn>", methods=["PUT"])
def api_update_student(usn):
    data = request.get_json(silent=True) or {}
    data["USN"] = usn
    cleaned, err = _validate_student_payload(data)
    if err:
        return jsonify({"error": err}), 400
    try:
        affected = repo.update_student(cleaned)
        if affected == 0:
            return jsonify({"error": f"No student found with USN {cleaned['USN']}."}), 404
        return jsonify({"message": "Student details updated successfully."})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/students/<usn>", methods=["DELETE"])
def api_delete_student(usn):
    usn_norm = normalize_usn(usn)
    if not usn_norm:
        return jsonify({"error": "USN is required."}), 400
    try:
        affected = repo.delete_student(usn_norm)
        if affected == 0:
            return jsonify({"error": f"No student found with USN {usn_norm}."}), 404
        return jsonify({"message": f"Deleted student {usn_norm} and their photo samples."})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/students/preview-face", methods=["POST"])
def api_preview_face():
    data = request.get_json(silent=True) or {}
    img = decode_base64_image(data.get("image", ""))
    if img is None:
        return jsonify({"error": "Invalid image frame."}), 400
    box, _ = detect_largest_face(img)
    return jsonify(
        {
            "frame_width": int(img.shape[1]),
            "frame_height": int(img.shape[0]),
            "box": (
                {"x": box[0], "y": box[1], "w": box[2], "h": box[3]}
                if box is not None
                else None
            ),
        }
    )


@app.route("/api/students/capture", methods=["POST"])
def api_capture_sample():
    data = request.get_json(silent=True) or {}
    student_data = data.get("student") or {}
    cleaned, err = _validate_student_payload(student_data)
    if err:
        return jsonify({"error": err}), 400

    img = decode_base64_image(data.get("image", ""))
    if img is None:
        return jsonify({"error": "Invalid camera image."}), 400

    sample_index = int(data.get("sample_index", 1))
    clear_existing = bool(data.get("clear_existing", sample_index == 1))

    result = save_face_sample(
        cleaned["USN"], img, sample_index, clear_existing=clear_existing
    )
    result["frame_width"] = int(img.shape[1])
    result["frame_height"] = int(img.shape[0])

    if not result.get("saved"):
        return jsonify(result), 200

    if bool(data.get("finalize", False)):
        repo.upsert_photo_sample(cleaned)

    return jsonify(result)


# ==================== Train APIs ====================
@app.route("/api/dataset-summary", methods=["GET"])
def api_dataset_summary():
    summary = get_dataset_summary()
    return jsonify(
        {
            "summary": {usn: len(files) for usn, files in summary.items()},
            "total_images": sum(len(files) for files in summary.values()),
        }
    )


@app.route("/api/train", methods=["POST"])
def api_train():
    try:
        res = train_lbph_model()
        return jsonify({"message": "Training completed!", **res})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== Recognition API ====================
@app.route("/api/recognize", methods=["POST"])
def api_recognize():
    data = request.get_json(silent=True) or {}
    img = decode_base64_image(data.get("image", ""))
    if img is None:
        return jsonify({"error": "Invalid camera frame."}), 400
    try:
        result = recognize_faces_in_frame(img)
        return jsonify(result)
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Recognition error: {exc}"}), 500


# ==================== Attendance APIs ====================
@app.route("/api/attendance", methods=["GET"])
def api_get_attendance():
    return jsonify({"records": read_attendance_csv()})


@app.route("/api/attendance/import", methods=["POST"])
def api_import_attendance():
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify({"error": "No CSV file uploaded."}), 400
    rows = parse_uploaded_csv(uploaded.read())
    write_attendance_csv(rows)
    return jsonify(
        {"message": f"Imported {len(rows)} record(s).", "records": rows}
    )


@app.route("/api/attendance/<int:idx>", methods=["PUT"])
def api_update_attendance(idx):
    data = request.get_json(silent=True) or {}
    rows = read_attendance_csv()
    if idx < 0 or idx >= len(rows):
        return jsonify({"error": "Record not found."}), 404

    usn = normalize_usn(data.get("usn", ""))
    if not usn:
        return jsonify({"error": "USN is required."}), 400

    rows[idx] = [
        usn,
        str(data.get("name", "")).strip(),
        str(data.get("department", "")).strip(),
        str(data.get("time", "")).strip(),
        str(data.get("date", "")).strip(),
        str(data.get("status", "Present")).strip(),
    ]
    write_attendance_csv(rows)
    return jsonify({"message": "Record updated and saved.", "records": rows})


@app.route("/api/attendance", methods=["DELETE"])
def api_delete_attendance():
    data = request.get_json(silent=True) or {}
    indices = data.get("indices", [])
    if not indices:
        return jsonify({"error": "Select at least one record to delete."}), 400

    rows = read_attendance_csv()
    for idx in sorted({int(i) for i in indices}, reverse=True):
        if 0 <= idx < len(rows):
            rows.pop(idx)

    write_attendance_csv(rows)
    return jsonify({"message": "Selected record(s) deleted.", "records": rows})


@app.route("/api/attendance/export", methods=["GET"])
def api_export_attendance():
    rows = read_attendance_csv()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["USN", "Name", "Department", "Time", "Date", "Status"])
    for row in rows:
        writer.writerow(row)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=attendance_report.csv"},
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
