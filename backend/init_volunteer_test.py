#!/usr/bin/env python3
import sys
import os
import sqlalchemy as sa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal

def print_result(msg):
    # Simple replacement for symbols
    clean_msg = msg.replace('✓', 'OK').replace('✗', 'FAIL')
    print(clean_msg)

def test_database_connection():
    print_result("Testing database connection...")
    try:
        with SessionLocal() as db:
            result = db.execute(sa.text("SELECT 1")).fetchone()
            if result[0] == 1:
                print_result("OK Database connection successful")
                return True
            else:
                print_result("FAIL Database query failed")
                return False
    except Exception as e:
        print_result(f"FAIL Database connection error: {e}")
        return False

def test_models_exist():
    print_result("\nTesting model definitions...")
    try:
        with SessionLocal() as db:
            result = db.execute(sa.text("SELECT * FROM projects LIMIT 1"))
            columns = result.keys()
            volunteer_fields = ['max_volunteers', 'volunteers_count', 'volunteer_type', 'requirements']
            for field in volunteer_fields:
                if field in columns:
                    print_result(f"OK ProjectDB has {field} field")
                else:
                    print_result(f"FAIL ProjectDB missing {field} field")
                    return False
            # Check that DonationDB class is commented out in models_db.py
            with open('models_db.py', 'r', encoding='utf-8') as f:
                content = f.read()
            if 'class DonationDB(Base):' in content and '# class DonationDB(Base):' not in content:
                print_result("FAIL DonationDB class not commented out in models_db.py")
                return False
            else:
                print_result("OK DonationDB class is commented out in models_db.py")
            return True
    except Exception as e:
        print_result(f"FAIL Model test error: {e}")
        return False

def test_volunteer_participation():
    print_result("\nTesting volunteer participation functionality...")
    try:
        with SessionLocal() as db:
            result = db.execute(sa.text("SELECT * FROM volunteer_participations LIMIT 1"))
            columns = result.keys()
            required_columns = ['id', 'project_id', 'user_id', 'user_name', 'status', 'joined_at']
            for col in required_columns:
                if col in columns:
                    print_result(f"OK VolunteerParticipationDB has {col} column")
                else:
                    print_result(f"FAIL VolunteerParticipationDB missing {col} column")
                    return False
            return True
    except Exception as e:
        print_result(f"FAIL Volunteer participation test error: {e}")
        return False

def test_volunteer_endpoints():
    print_result("\nChecking volunteer endpoints in main.py...")
    try:
        with open('main.py', 'r', encoding='utf-8') as f:
            content = f.read()
        volunteer_endpoints = [
            '@app.post("/api/v1/projects/{project_id}/join")',
            '@app.delete("/api/v1/projects/{project_id}/join")',
            '@app.get("/api/v1/projects/{project_id}/volunteer/{user_id}")',
            '@app.get("/api/v1/projects/{project_id}/volunteers", response_model=List[dict])'
        ]
        for endpoint in volunteer_endpoints:
            if endpoint in content:
                print_result(f"OK Found endpoint: {endpoint}")
            else:
                print_result(f"FAIL Missing endpoint: {endpoint}")
                return False
        return True
    except Exception as e:
        print_result(f"FAIL Volunteer endpoints test error: {e}")
        return False

def main():
    print("=" * 60)
    print("VOLUNTEER PLATFORM PIVOT VERIFICATION")
    print("=" * 60)
    tests = [
        ("Database Connection", test_database_connection),
        ("Model Definitions", test_models_exist),
        ("Volunteer Participation", test_volunteer_participation),
        ("Volunteer Endpoints", test_volunteer_endpoints),
    ]
    passed = 0
    for test_name, test_func in tests:
        if test_func():
            passed += 1
        else:
            print(f"FAILED: {test_name}")
    print(f"\nRESULTS: {passed}/{len(tests)} tests passed")
    return 0 if passed == len(tests) else 1

if __name__ == "__main__":
    sys.exit(main())
