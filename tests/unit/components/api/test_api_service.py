import pytest
from unittest.mock import MagicMock
from pigal_flask.components.api import APIService


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def service():
    # Given
    return APIService()


def test_publish_sends_signal(service):
    #  Given
    signal = MagicMock()

    # When
    service.publish(signal, x=0, y=1)

    # Then
    signal.send.assert_called_with(service, x=0, y=1)


def test_subscribe_connects_receiver_to_signal(service):
    #  Given
    from blinker import ANY

    signal = MagicMock()
    receiver = MagicMock()

    # When
    service.subscribe(signal, receiver)

    # Then
    signal.connect.assert_called_with(receiver, sender=ANY, weak=False)


def test_subscribe_returns_receiver(service):
    #  Given
    signal = MagicMock()
    receiver = MagicMock()

    # When
    result = service.subscribe(signal, receiver)

    # Then
    assert result is receiver


def test_unsubscribe_disconnects_receiver_to_signal(service):
    #  Given
    from blinker import ANY

    signal = MagicMock()
    receiver = MagicMock()

    # When
    service.unsubscribe(signal, receiver)

    # Then
    signal.disconnect.assert_called_with(receiver, sender=ANY)
