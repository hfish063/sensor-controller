import json
from pathlib import Path
from uuid import uuid4

import numpy as np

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
        if not 1 <= frame.bit_depth <= 16:
            raise StorageError(f"Unsupported bit depth: {frame.bit_depth}")

        if frame.pixels.max() >= 2**frame.bit_depth:
            raise StorageError("Pixel value exceeds the frame's bit depth")

        # Round up to whole bytes
        bytes_per_pixel = (frame.bit_depth + 7) // 8

        # Construct .raw byte matrix
        dtype = np.dtype(f"u{bytes_per_pixel}").newbyteorder(BYTE_ORDER)
        raw = np.asarray(frame.pixels, dtype=dtype).tobytes()

        path = self._folder / f"{uuid4()}.raw"

        # Attempt to save the .raw file
        try:
            self._folder.mkdir(parents=True, exist_ok=True)

            details = {
                "width": frame.width,
                "height": frame.height,
                "bit_depth": frame.bit_depth,
                "bytes_per_pixel": bytes_per_pixel,
                "byte_order": BYTE_ORDER,
                "exposure_us": frame.exposure_us,
                "captured_at": frame.captured_at.isoformat(),
            }

            # Write .json metadata
            path.with_suffix(".json").write_text(json.dumps(details))

            # Write .raw image data
            path.write_bytes(raw)
        except OSError as error:
            raise StorageError(f"Could not save image: {error}") from error

        return path
