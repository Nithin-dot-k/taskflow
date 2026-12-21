def test_read_root(client):
    """
    Smoke Test: Verify that the root endpoint '/' is accessible
    and returns a 200 OK status with the welcome message.
    """
    # 1. Send simulated GET request to '/'
    response = client.get("/")

    # 2. Verify HTTP status code is 200 OK
    assert response.status_code == 200

    # 3. Verify the response body contains a JSON object with 'message'
    data = response.json()
    assert "message" in data

    # 4. Verify that our app name 'TaskFlow' is inside the message
    assert "TaskFlow" in data["message"]