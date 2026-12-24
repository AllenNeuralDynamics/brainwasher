import logging
from abc import ABC, abstractmethod

import serial
from pydantic import BaseModel, Field

from mixology.devices.serial_device import SerialDevice


class Selector(ABC):
    """Base interface for all serial-connected selector devices."""

    port_map: dict[str, int]

    @abstractmethod
    def move_to_position(self, position: int | str) -> None:
        """Move the selector to the specified position."""
        ...


class SerialSelectorConfig(BaseModel):
    """Configuration for a single serial-connected selector unit."""

    selector_name: str = Field(..., description="A unique name for the selector.")
    port: str = Field(..., description="The serial COM port for the selector.")
    baudrate: int = Field(..., description="The baudrate for the serial connection.")


class SerialSelector(Selector, SerialDevice):
    """Generic serial-connected selector.

    Vendor-specific (e.g. ElveflowSelector), simulated and cascaded (CascadedMux)
    selectors derive from this, so callers can type against SerialSelector alone.
    """


class ElveflowSelector(SerialSelector):
    """Elveflow selector valve that communicates over a serial port."""

    def __init__(
        self,
        name: str,
        port: str,
        baudrate: int,
        position_map: dict[str, int] | None = None,
    ):
        """Initialize the ElveflowSelector with a name, serial port, and optional position map.
        name: A unique name for the selector.
        port: The serial COM port to which the selector is connected.
        position_map: Optional dictionary mapping reagent names to port numbers.
        """
        self.config = SerialSelectorConfig(
            selector_name=name, port=port, baudrate=baudrate
        )
        self.log = logging.getLogger(
            f"{self.__class__.__name__}.{self.config.selector_name}"
        )
        self._connection: serial.Serial | None = None
        self.port_map = position_map or {}

    def connect(self) -> None:
        """Open the serial connection to the device."""
        self.log.info(f"Connecting to selector on {self.config.port}")
        try:
            self._connection = serial.Serial(
                port=self.config.port,
                baudrate=self.config.baudrate,
                parity=serial.PARITY_NONE,
                bytesize=serial.EIGHTBITS,
                stopbits=serial.STOPBITS_ONE,
                timeout=1,
            )
            self.log.info(f"Connected to selector on {self.config.port}")

            valve_address = 1
            init_command = f"/{valve_address}ZR\r"
            self.log.debug(f"Initializing valve with command: {init_command!r}")
            self._connection.write(init_command.encode())

            # Read the response to clear the buffer
            init_response = self._connection.readline()
            self.log.debug(f"Initialization response: {init_response}")

        except serial.SerialException as e:
            self.log.error(f"Failed to connect to selector on {self.config.port}: {e}")
            raise

    def disconnect(self) -> None:
        """Close the serial connection and release resources."""
        if self._connection and self._connection.is_open:
            self._connection.close()
            self.log.info(f"Disconnected from selector on {self.config.port}")

    def is_connected(self) -> bool:
        """Return True if the device is currently connected."""
        return self._connection and self._connection.is_open

    def move_to_position(self, position: int | str) -> None:
        """Send a move command to this selector device."""
        if not self.is_connected():
            raise RuntimeError("Selector is not connected.")

        if isinstance(position, str):
            if position not in self.port_map:
                raise ValueError(f"Reagent '{position}' not found in port map.")
            port_number = self.port_map[position]
        else:
            port_number = int(position)

        valve_address = 1  # Default for Elveflow devices
        command = f"/{valve_address}B{port_number}R\r"
        self.log.debug(f"Sending command to {self.config.port}: {command!r}")
        self._connection.write(command.encode())

        response = (
            self._connection.readline()
        )  # Clears the acknowledgement from the buffer
        self.log.debug(f"Valve response: {response}")


if __name__ == "__main__":
    import logging
    from time import sleep

    logging.basicConfig(level=logging.DEBUG)

    test_port_map = {
        "water": 1,
        "juice": 2,
        "buffer": 3,
        "wash": 6,
    }

    selector1 = SerialSelector(
        name="ElveflowSelector_1",
        port="COM6",
        baudrate=9600,
        position_map=test_port_map,
    )

    try:
        selector1.connect()
        sleep(1)  # Brief pause after opening the serial port

        test_positions = ["water", "juice", "wash"]
        for pos in test_positions:
            print(f"\nMoving to position: {pos} (Port {test_port_map[pos]})")
            selector1.move_to_position(pos)
            sleep(3)

        # Test moving directly by integer to port 1 to reset it
        print("\nMoving directly to integer port: 1")
        selector1.move_to_position(1)
        sleep(3)

    except Exception as e:  # noqa: BLE001 - demo script reports any failure
        logging.getLogger(__name__).error(
            f"An error occurred during selector operation: {e}"
        )
    finally:
        if selector1.is_connected():
            print("\nDisconnecting...")
            selector1.disconnect()
