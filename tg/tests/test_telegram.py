from unittest import mock

from tg.telegram import get_updates, send_message


@mock.patch("tg.telegram.requests.post")
def test_send_message(mock_post):
    mock_post.return_value.json.return_value = {"ok": True}
    mock_post.return_value.raise_for_status.return_value = None
    assert send_message(123456, "Привет!") == {"ok": True}
    url = mock_post.call_args[0][0]
    data = mock_post.call_args[1]["data"]
    assert "sendMessage" in url
    assert data["chat_id"] == 123456
    assert data["text"] == "Привет!"
    send_message(1, "text", bot_token="custom-token")
    assert "botcustom-token" in mock_post.call_args[0][0]


@mock.patch("tg.telegram.requests.get")
def test_get_updates(mock_get):
    mock_get.return_value.json.return_value = {
        "ok": True,
        "result": [{"update_id": 1}],
    }
    mock_get.return_value.raise_for_status.return_value = None
    assert get_updates(bot_token="token", offset=5, timeout=30) == [{"update_id": 1}]
    params = mock_get.call_args[1]["params"]
    assert params["offset"] == 5
    assert params["timeout"] == 30
    get_updates(bot_token="token")
    assert "offset" not in mock_get.call_args[1]["params"]
