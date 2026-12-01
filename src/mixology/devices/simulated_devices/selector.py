"""Simulated Selector"""

import logging


class SimSelector:
    def __init__(
        self, positions: int, position_map: dict | None = None, name: str | None = None
    ):
        logger_name = self.__class__.__name__ + (f".{name}" if name else "")
        self.log = logging.getLogger(logger_name)
        self.nominal_position_count = positions
        self.position_count = positions
        self._position_dict = position_map if position_map else {}

    def move_to_position(self, position: int | str):
        self.log.debug(f"Moving to position: {position}")


class SimCloseableSelector(SimSelector):
    def __init__(
        self, port_count: int, port_map: dict | None = None, name: str | None = None
    ):
        self.port_count = port_count
        self.port_map = port_map
        super().__init__(positions=port_count, position_map=port_map, name=name)

    def open(self):
        self.log.debug("Opening flow.")

    def close(self):
        self.log.debug("Closing flow.")

    def move_to_port(self, port: int | str):
        self.log.debug(f"Moving to port: {port}")
