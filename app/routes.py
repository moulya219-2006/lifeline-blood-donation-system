from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from sqlalchemy import func, or_
from app import db
from app.models import Donor, BloodRequest, Donation, BLOOD_GROUPS

main = Blueprint("main", __name__)

def clean(value):
    return (value or "").strip()

def parse_date(value):
    return date.fromisoformat(value)

@main.app_context_processor
def globals_for_templates():
    return {"blood_groups": BLOOD_GROUPS, "today": date.today().isoformat()}

@main.route("/")
def dashboard():
    donor_count = Donor.query.count()
    available_count = Donor.query.filter_by(available=True).count()
    pending_count = BloodRequest.query.filter_by(status="Pending").count()
    donation_count = Donation.query.count()
    recent_requests = BloodRequest.query.order_by(BloodRequest.created_at.desc()).limit(6).all()
    recent_donations = Donation.query.order_by(Donation.donation_date.desc()).limit(5).all()
    group_rows = db.session.query(Donor.blood_group, func.count(Donor.id)).group_by(Donor.blood_group).all()
    chart_labels = [r[0] for r in group_rows]
    chart_values = [r[1] for r in group_rows]
    # Aggregate in Python so the same code works with SQLite and MySQL.
    month_counts = {}
    for entry in Donation.query.order_by(Donation.donation_date).all():
        key = entry.donation_date.strftime("%Y-%m")
        month_counts[key] = month_counts.get(key, 0) + 1
    month_labels = list(month_counts.keys())
    month_values = list(month_counts.values())
    return render_template("dashboard.html", donor_count=donor_count,
        available_count=available_count, pending_count=pending_count,
        donation_count=donation_count, recent_requests=recent_requests,
        recent_donations=recent_donations, chart_labels=chart_labels,
        chart_values=chart_values, month_labels=month_labels, month_values=month_values)

@main.route("/donors")
def donors():
    group, city, keyword = clean(request.args.get("blood_group")), clean(request.args.get("city")), clean(request.args.get("q"))
    query = Donor.query
    if group: query = query.filter_by(blood_group=group)
    if city: query = query.filter(Donor.city.ilike(f"%{city}%"))
    if keyword:
        query = query.filter(or_(Donor.name.ilike(f"%{keyword}%"),
                                    Donor.phone.ilike(f"%{keyword}%"),
                                    Donor.email.ilike(f"%{keyword}%")))
    rows = query.order_by(Donor.name.asc()).all()
    return render_template("donors.html", donors=rows, selected_group=group, selected_city=city, keyword=keyword)

@main.route("/donors/new", methods=["GET", "POST"])
def donor_new():
    if request.method == "POST":
        try:
            name, age, gender = clean(request.form.get("name")), int(request.form.get("age", "0")), clean(request.form.get("gender"))
            group, phone, city = clean(request.form.get("blood_group")), clean(request.form.get("phone")), clean(request.form.get("city"))
            email = clean(request.form.get("email")) or None
            available = request.form.get("available") == "yes"
            last = parse_date(request.form["last_donation"]) if request.form.get("last_donation") else None
            if not all([name, gender, group, phone, city]) or group not in BLOOD_GROUPS or not 18 <= age <= 65:
                raise ValueError("Check required fields, valid blood group, and donor age (18–65).")
            if len(phone) < 10:
                raise ValueError("Enter a valid contact number.")
            donor = Donor(name=name, age=age, gender=gender, blood_group=group, phone=phone,
                          email=email, city=city, available=available, last_donation=last)
            db.session.add(donor); db.session.commit()
            flash("Donor registered successfully.", "success")
            return redirect(url_for("main.donors"))
        except (ValueError, TypeError) as exc:
            flash(str(exc) or "Please enter valid donor details.", "error")
    return render_template("donor_form.html", donor=None, page_title="Register donor")

@main.route("/donors/<int:donor_id>/edit", methods=["GET", "POST"])
def donor_edit(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    if request.method == "POST":
        try:
            age = int(request.form.get("age", "0"))
            group = clean(request.form.get("blood_group"))
            if not 18 <= age <= 65 or group not in BLOOD_GROUPS:
                raise ValueError("Enter a valid age and blood group.")
            donor.name = clean(request.form.get("name")); donor.age = age
            donor.gender = clean(request.form.get("gender")); donor.blood_group = group
            donor.phone = clean(request.form.get("phone")); donor.email = clean(request.form.get("email")) or None
            donor.city = clean(request.form.get("city")); donor.available = request.form.get("available") == "yes"
            donor.last_donation = parse_date(request.form["last_donation"]) if request.form.get("last_donation") else None
            if not all([donor.name, donor.gender, donor.phone, donor.city]):
                raise ValueError("Please complete all required fields.")
            db.session.commit(); flash("Donor details updated.", "success")
            return redirect(url_for("main.donors"))
        except (ValueError, TypeError) as exc:
            flash(str(exc), "error")
    return render_template("donor_form.html", donor=donor, page_title="Edit donor")

@main.route("/donors/<int:donor_id>/delete", methods=["POST"])
def donor_delete(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    db.session.delete(donor); db.session.commit()
    flash("Donor and associated donation records deleted.", "success")
    return redirect(url_for("main.donors"))

@main.route("/requests", methods=["GET", "POST"])
def requests_page():
    if request.method == "POST":
        try:
            group = clean(request.form.get("blood_group"))
            units = int(request.form.get("units", "0"))
            required = parse_date(request.form.get("required_date", ""))
            if group not in BLOOD_GROUPS or not 1 <= units <= 20:
                raise ValueError("Select a valid blood group and enter 1–20 units.")
            if required < date.today():
                raise ValueError("Required date cannot be in the past.")
            record = BloodRequest(patient_name=clean(request.form.get("patient_name")),
                blood_group=group, units=units, hospital=clean(request.form.get("hospital")),
                city=clean(request.form.get("city")), contact=clean(request.form.get("contact")),
                required_date=required, urgency=clean(request.form.get("urgency")) or "Normal",
                notes=clean(request.form.get("notes")))
            if not all([record.patient_name, record.hospital, record.city, record.contact]):
                raise ValueError("Please complete all required request fields.")
            db.session.add(record); db.session.commit()
            flash("Blood request submitted.", "success")
            return redirect(url_for("main.requests_page"))
        except (ValueError, TypeError) as exc:
            flash(str(exc), "error")
    rows = BloodRequest.query.order_by(BloodRequest.created_at.desc()).all()
    return render_template("requests.html", requests=rows)

@main.route("/requests/<int:request_id>/status", methods=["POST"])
def request_status(request_id):
    record = BloodRequest.query.get_or_404(request_id)
    status = clean(request.form.get("status"))
    if status in ["Pending", "In Progress", "Fulfilled", "Cancelled"]:
        record.status = status; db.session.commit()
        flash("Request status updated.", "success")
    else:
        flash("Invalid request status.", "error")
    return redirect(url_for("main.requests_page"))

@main.route("/history", methods=["GET", "POST"])
def history():
    if request.method == "POST":
        try:
            donor = Donor.query.get(int(request.form.get("donor_id", "0")))
            donation_date = parse_date(request.form.get("donation_date", ""))
            units = float(request.form.get("units", "1"))
            location = clean(request.form.get("location"))
            if donor is None: raise ValueError("Select a registered donor.")
            if donation_date > date.today(): raise ValueError("Donation date cannot be in the future.")
            if not 0.5 <= units <= 2 or not location: raise ValueError("Enter 0.5–2 units and a donation location.")
            entry = Donation(donor=donor, donation_date=donation_date, units=units,
                             location=location, notes=clean(request.form.get("notes")))
            donor.last_donation = donation_date
            db.session.add(entry); db.session.commit()
            flash("Donation history saved.", "success")
            return redirect(url_for("main.history"))
        except (ValueError, TypeError) as exc:
            flash(str(exc), "error")
    entries = Donation.query.order_by(Donation.donation_date.desc(), Donation.id.desc()).all()
    donor_options = Donor.query.order_by(Donor.name).all()
    return render_template("history.html", history=entries, donors=donor_options)

@main.route("/history/<int:entry_id>/delete", methods=["POST"])
def history_delete(entry_id):
    entry = Donation.query.get_or_404(entry_id)
    db.session.delete(entry); db.session.commit()
    flash("Donation entry deleted.", "success")
    return redirect(url_for("main.history"))

@main.route("/reports/donors.csv")
def donor_export():
    rows = Donor.query.order_by(Donor.name).all()
    lines = ["Name,Age,Gender,Blood Group,Phone,Email,City,Available"]
    for d in rows:
        vals = [d.name, d.age, d.gender, d.blood_group, d.phone, d.email or "", d.city, "Yes" if d.available else "No"]
        lines.append(",".join('"' + str(v).replace('"', '""') + '"' for v in vals))
    return Response("\n".join(lines), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=donor_directory.csv"})
