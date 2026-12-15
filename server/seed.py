import random
from faker import Faker
from app import app
from config import db
from models import User, Transaction

fake = Faker()

CATEGORIES = [
    "Food",
    "Rent",
    "Transport",
    "Utilities",
    "Entertainment",
    "Salary",
    "Freelance",
]


def seed_data():
    with app.app_context():
        print("Clearing existing data...")
        Transaction.query.delete()
        User.query.delete()
        db.session.commit()

        print("Seeding users...")
        users = []
        for _ in range(3):
            user = User(username=fake.unique.user_name())
            user.password_hash = "password123"
            users.append(user)

        db.session.add_all(users)
        db.session.commit()

        print("Seeding transactions...")
        transactions = []
        for user in users:
            for _ in range(12):
                transaction = Transaction(
                    amount=round(random.uniform(5, 500), 2),
                    category=random.choice(CATEGORIES),
                    description=fake.sentence(),
                    transaction_type=random.choice(["income", "expense"]),
                    transaction_date=fake.date_between(
                        start_date="-90d", end_date="today"
                    ),
                    user_id=user.id,
                )
                transactions.append(transaction)

        db.session.add_all(transactions)
        db.session.commit()

        print(f"Seeded {len(users)} users (password: password123):")
        for user in users:
            print(f"  - {user.username}")
        print(f"Seeded {len(transactions)} transactions.")


if __name__ == "__main__":
    seed_data()