import json
from pathlib import Path

from sensor_controller.ground.store import ImageStore
from sensor_controller.protocol.messages import Frame


def test_pixels_are_saved_as_raw_bytes(tmp_path: Path) -> None:
    path = ImageStore(tmp_path).save(Frame([[1, 2]], bit_depth=8, exposure_us=5000))

    assert path.suffix == ".raw"
    assert path.read_bytes() == b"\x01\x02"


def test_frame_details_are_stored_next_to_image(tmp_path: Path) -> None:
    frame = Frame([[1, 2]], bit_depth=12, exposure_us=5000)

    path = ImageStore(tmp_path).save(frame)

    assert json.loads(path.with_suffix(".json").read_text()) == {
        "width": 2,
        "height": 1,
        "bit_depth": 12,
        "bytes_per_pixel": 2,
        "byte_order": "little",
        "exposure_us": 5_000,
        "captured_at": frame.captured_at.isoformat(),
    }


def test_each_image_gets_its_own_file(tmp_path: Path) -> None:
    store = ImageStore(tmp_path)
    frame = Frame([[1, 2]], bit_depth=12, exposure_us=5000)

    assert store.save(frame) != store.save(frame)
