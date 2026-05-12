from pathlib import Path

from fastapi.testclient import TestClient

from improc.web_api import create_app


def main() -> None:
    app = create_app(web_dir=str(Path("web").resolve()))
    client = TestClient(app)

    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json().get("ok") is True

    r = client.get("/api/filters")
    assert r.status_code == 200
    filters = r.json()
    assert isinstance(filters, list) and len(filters) > 5

    img_path = Path("assets/images/cat.jpg")
    with img_path.open("rb") as f:
        files = {"image": ("cat.jpg", f, "image/jpeg")}
        data = {"filterKey": "bonus_sepia", "p1": "0.85", "p2": "0"}
        r = client.post("/api/apply", data=data, files=files)
        assert r.status_code == 200
        assert r.headers.get("content-type", "").startswith("image/png")
        assert len(r.content) > 1000

    print("web_api_ok")


if __name__ == "__main__":
    main()
