import asyncio
from app.database import get_db

async def check_users():
    db = get_db()
    result = db.table("users").select("id, email, role, created_at").execute()
    print("--- User Accounts ---")
    for user in result.data:
        print(f"ID: {user['id']} | Email: {user['email']} | Role: {user['role']} | Created: {user['created_at']}")
    print("--- End ---")

if __name__ == "__main__":
    asyncio.run(check_users())
