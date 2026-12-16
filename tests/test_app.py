import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app


def test_home_page_says_hello():
    client = create_app().test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Hello" in response.data
