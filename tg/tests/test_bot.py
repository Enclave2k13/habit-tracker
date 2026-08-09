from unittest import mock

from tg.management.commands.tg_bot import (
    LINK_NEED_EMAIL_TEXT,
    LINK_SUCCESS_TEXT,
    process_update,
)


@mock.patch("tg.management.commands.tg_bot.send_message")
def test_process_update_links_by_email(mock_send, user):
    process_update(
        {"update_id": 1, "message": {"chat": {"id": 999}, "text": user.email}}
    )
    user.refresh_from_db()
    assert user.telegram_chat_id == 999
    mock_send.assert_called_once_with(999, LINK_SUCCESS_TEXT)


@mock.patch("tg.management.commands.tg_bot.send_message")
def test_process_update_unknown_email(mock_send, db):
    process_update(
        {"update_id": 1, "message": {"chat": {"id": 777}, "text": "nobody@example.com"}}
    )
    mock_send.assert_called_once_with(777, LINK_NEED_EMAIL_TEXT)


@mock.patch("tg.management.commands.tg_bot.send_message")
def test_process_update_edited_message_and_without_text(mock_send, user):
    process_update(
        {
            "update_id": 2,
            "edited_message": {"chat": {"id": 555}, "text": user.email.upper()},
        }
    )
    user.refresh_from_db()
    assert user.telegram_chat_id == 555
    process_update({"update_id": 3, "message": {"chat": {"id": 444}}})
    mock_send.assert_called_once_with(555, LINK_SUCCESS_TEXT)
