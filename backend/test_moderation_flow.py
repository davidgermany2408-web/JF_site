import requests


def main():
    base = "http://localhost:8000"

    # create user + login
    requests.post(f"{base}/api/v1/auth/register", json={"email": "creator@x.com", "name": "Creator", "password": "x"})
    login = requests.post(f"{base}/api/v1/auth/login", json={"email": "creator@x.com", "password": "x"}).json()
    uid = (login.get("user") or {}).get("id", "creator")

    # create project -> pending
    p = requests.post(
        f"{base}/api/v1/projects",
        json={
            "title": "Moderated",
            "description": "D",
            "goal": 100,
            "category": "c",
            "creator_id": uid,
            "creator_name": "Creator",
            "image_urls": [],
        },
    ).json()
    print("created status:", p.get("status"), "id:", p.get("id"))

    # public list should hide pending
    public_1 = requests.get(f"{base}/api/v1/projects").json()
    print("public count after create:", len(public_1))

    # approve
    requests.post(f"{base}/api/v1/admin/projects/{p['id']}/approve")

    public_2 = requests.get(f"{base}/api/v1/projects").json()
    print("public count after approve:", len(public_2))


if __name__ == "__main__":
    main()






