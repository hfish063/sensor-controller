import json
from pathlib import Path
from uuid import uuid4

from sensor_controller.errors import StorageError
from sensor_controller.protocol.messages import Frame

BYTE_ORDER = "little"


class ImageStore:
    """Saves each frame as a .raw file, within a specified folder.
    
    Image metadata is saved in a .json sidecar file.
    """

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def save(self, frame: Frame) -> Path:
        # Round up to whole bytes
        bytes_per_pixel = (frame.bit_depth + 7) // 8

        # Construct .raw byte matrix
        raw = b"".join(
            pixel.to_bytes(bytes_per_pixel, BYTE_ORDER)
            for row in frame.pixels
            for pixel in row
        )

        path = self._folder / f"{uuid4()}.raw"

        # Attempt to save the .raw file
        try:
            self._folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)

            details = {
                "width": frame.width,
                "height": frame.height,
                "bit_depth": frame.bit_depth,
                "bytes_per_pixel": bytes_per_pixel,
                "byte_order": BYTE_ORDER,
                "exposure_us": frame.exposure_us,
                "captured_at": frame.captured_at.isoformat()
            }

            path.with_suffix(".json").write_text(json.dumps(details))
        except OSError as error:
            raise StorageError(f"Could not save image: {error}") from error

        return path
