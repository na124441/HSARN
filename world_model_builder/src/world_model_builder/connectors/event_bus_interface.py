# ingestion/world_model_builder/connectors/event_bus_interface.py
"""Abstract base class for event bus/message queue connectors."""

from abc import ABC, abstractmethod
from typing import Callable, Any


class EventBusInterface(ABC):
    """
    Interface for consuming messages from and publishing messages to an event bus.
    """

    @abstractmethod
    def connect(self):
        """Establishes a connection to the event bus."""
        pass

    @abstractmethod
    def disconnect(self):
        """Closes the connection to the event bus."""
        pass

    @abstractmethod
    def subscribe(self, topic: str, handler: Callable[[Any], None]):
        """
        Subscribes to a topic/channel to receive messages.

        Args:
            topic: The name of the topic/channel to subscribe to.
            handler: A function to call when a message is received.
                     The function should accept the message payload as its argument.
        """
        pass

    @abstractmethod
    def publish(self, topic: str, message: Any):
        """
        Publishes a message to a topic/channel.

        Args:
            topic: The name of the topic/channel to publish to.
            message: The message payload to send.
        """
        pass

    @abstractmethod
    def start_consuming(self):
        """Starts the loop to listen for incoming messages."""
        pass

    @abstractmethod
    def stop_consuming(self):
        """Stops the loop listening for messages."""
        pass

