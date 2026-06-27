"""
Seeds the four Phase-1 complaint categories and their subcategories.
Run with:  python -m app.db.seed_data
"""
from app.db.session import SessionLocal
from app.models.category import Category, Subcategory

SEED_DATA = {
    "Consumer": [
        "Damaged product",
        "Refund not received",
        "Online order dispute",
        "Service fraud",
        "Billing issue",
    ],
    "Cyber": [
        "UPI fraud",
        "Phishing",
        "Scam message",
        "Fake job scam",
        "Account hacking / impersonation",
    ],
    "Employment": [
        "Unpaid salary",
        "Stipend not paid",
        "Wrongful termination",
        "Offer/promise violation",
        "Workplace grievance",
    ],
    "Rental": [
        "Deposit not returned",
        "Forced eviction",
        "Rent agreement conflict",
        "Maintenance refusal",
        "Tenant-landlord money dispute",
    ],
}


def seed() -> None:
    db = SessionLocal()
    try:
        for category_name, subcategory_names in SEED_DATA.items():
            category = db.query(Category).filter(Category.name == category_name).first()
            if not category:
                category = Category(name=category_name)
                db.add(category)
                db.flush()  # get category.id without a full commit
                print(f"Created category: {category_name}")

            for sub_name in subcategory_names:
                exists = (
                    db.query(Subcategory)
                    .filter(Subcategory.category_id == category.id, Subcategory.name == sub_name)
                    .first()
                )
                if not exists:
                    db.add(Subcategory(category_id=category.id, name=sub_name))
                    print(f"  Created subcategory: {sub_name}")

        db.commit()
        print("Seeding complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
