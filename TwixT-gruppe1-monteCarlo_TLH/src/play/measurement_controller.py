from dataclasses import dataclass

from ..statistics.play_measurements import PlayMeasurements


@dataclass
class MeasurementController:
    """Interface for measurements in the controller"""
    _play_measurements: PlayMeasurements

    @property
    def play_measurements(self) -> PlayMeasurements:
        return self._play_measurements

# TODO: Controller so anpassen, dass die Messdaten vom Gewinner eingesammelt werden und an den Sammler geschickt werden
