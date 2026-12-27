import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectAPI


@pytest.fixture
def api():
    return ProjectAPI()


def test_publish_sends_signal(api):
    # Given
    signal = api.signal("auth.user_created")
    service = api.Service()
    receiver = MagicMock()

    # When
    service.subscribe(signal, receiver)
    service.publish(signal, user_id=42)

    # Then
    receiver.assert_called_with(service, user_id=42)


def test_multiple_services_receive_same_signal(api):
    # Given
    signal = api.signal("auth.user_created")
    service_a = api.Service()
    service_b = api.Service()
    receiver_a = MagicMock()
    receiver_b = MagicMock()

    # When
    service_a.subscribe(signal, receiver_a)
    service_b.subscribe(signal, receiver_b)
    service_a.publish(signal, user_id=42)

    # Then
    receiver_a.assert_called_with(service_a, user_id=42)
    receiver_b.assert_called_with(service_a, user_id=42)


def test_unsubscribe_stops_receiving_signal(api):
    # Given
    signal = api.signal("auth.user_created")
    service = api.Service()
    receiver = MagicMock()

    # When
    service.subscribe(signal, receiver)
    service.unsubscribe(signal, receiver)
    service.publish(signal, user_id=42)

    # Then
    receiver.assert_not_called()


# def test_publish_returns_receiver_responses(service, api):
#     signal = api.signal("auth.user_created")

#     def receiver(sender, **kwargs):
#         return "received"

#     service.subscribe(signal, receiver)

#     results = service.publish(signal)

#     assert results == [(receiver, "received")]
