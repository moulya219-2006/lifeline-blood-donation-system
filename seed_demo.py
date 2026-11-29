from datetime import date, timedelta
from app import create_app, db
from app.models import Donor, BloodRequest, Donation, BLOOD_GROUPS

# All records created by this script are fictional demonstration data.
# Re-running the script does not duplicate the seeded donors, requests, or donations.
app = create_app()

FIRST_NAMES = [
    "Aarav", "Diya", "Kabir", "Ananya", "Rohan", "Meera", "Ishaan", "Priya",
    "Arjun", "Sneha", "Kiran", "Aadhya", "Vihaan", "Kavya", "Aditya", "Nisha",
    "Reyansh", "Pooja", "Sanjay", "Aishwarya", "Varun", "Tanvi", "Rahul", "Sahana",
    "Manoj", "Divya", "Nikhil", "Keerthi", "Vikram", "Shreya", "Harish", "Lavanya",
    "Suraj", "Deepa", "Abhinav", "Swathi", "Gaurav", "Pallavi", "Pranav", "Bhavana",
    "Akash", "Ritika", "Darshan", "Madhuri", "Yash", "Shalini", "Siddharth", "Aparna",
    "Tejas", "Namrata", "Mohan", "Raksha", "Chirag", "Anusha", "Suresh", "Neha",
    "Ajay", "Vani", "Karthik", "Monica"
]
SURNAMES = [
    "Sharma", "Rao", "Nair", "Iyer", "Das", "Joshi", "Patel", "Reddy", "Kumar", "Shetty",
    "Gowda", "Menon", "Kulkarni", "Naidu", "Bhat"
]
CITIES = ["Bengaluru", "Mysuru", "Tumakuru", "Mandya", "Hassan", "Shivamogga", "Mangaluru", "Hubballi"]
CENTRES = ["Demo Blood Centre - Bengaluru", "Demo Blood Centre - Mysuru", "Demo Community Camp"]

with app.app_context():
    # Fill the donor directory to 60 total records, retaining any records already present.
    existing_emails = {d.email for d in Donor.query.all() if d.email}
    donor_index = 1
    while Donor.query.count() < 60 and donor_index <= 60:
        name = f"{FIRST_NAMES[donor_index - 1]} {SURNAMES[(donor_index * 7) % len(SURNAMES)]}"
        email = f"lifeline.demo.donor{donor_index:02d}@example.test"
        if email not in existing_emails:
            donor = Donor(
                name=name,
                age=20 + (donor_index % 26),
                gender="Female" if donor_index % 2 == 0 else "Male",
                blood_group=BLOOD_GROUPS[(donor_index - 1) % len(BLOOD_GROUPS)],
                phone=f"90000{donor_index:05d}",
                email=email,
                city=CITIES[(donor_index - 1) % len(CITIES)],
                available=(donor_index % 5 != 0),
                last_donation=(date.today() - timedelta(days=60 + donor_index * 3)) if donor_index % 3 == 0 else None,
            )
            db.session.add(donor)
            existing_emails.add(email)
        donor_index += 1
    db.session.flush()

    # Add 20 clearly labelled fictional blood requests unless already seeded.
    demo_requests = BloodRequest.query.filter(BloodRequest.notes.like("Fictional LifeLine demo%" )).count()
    for i in range(demo_requests + 1, 21):
        db.session.add(BloodRequest(
            patient_name=f"Demo Patient {i:02d}",
            blood_group=BLOOD_GROUPS[(i - 1) % len(BLOOD_GROUPS)],
            units=1 + (i % 3),
            hospital=f"Demo General Hospital {1 + (i % 4)}",
            city=CITIES[(i - 1) % len(CITIES)],
            contact=f"90001{i:05d}",
            required_date=date.today() + timedelta(days=(i % 14) + 1),
            urgency="Urgent" if i % 4 == 0 else "Normal",
            notes="Fictional LifeLine demo record - not a real patient or request",
            status="Fulfilled" if i % 5 == 0 else "Pending",
        ))
    db.session.flush()

    # Add donation history spread across recent months so dashboard charts have data.
    demo_donations = Donation.query.filter(Donation.notes.like("Fictional LifeLine demo%" )).count()
    donors = Donor.query.order_by(Donor.id).all()
    for i in range(demo_donations + 1, 31):
        donor = donors[(i - 1) % len(donors)]
        db.session.add(Donation(
            donor=donor,
            donation_date=date.today() - timedelta(days=(i * 9) % 180),
            units=1.0 if i % 4 else 2.0,
            location=CENTRES[(i - 1) % len(CENTRES)],
            notes="Fictional LifeLine demo donation record",
        ))

    db.session.commit()
    print(f"Demo data ready: {Donor.query.count()} donors, {BloodRequest.query.count()} total blood requests, {Donation.query.count()} total donation records.")
    print("All generated entries are fictional demo data; do not contact these details or treat them as real requests.")
