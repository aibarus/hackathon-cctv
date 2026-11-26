"""POST /api/cameras/upload-video: a video file becomes a file camera's url."""
from pathlib import Path

import cv2
import numpy as np


def _tiny_mp4(path: Path, frames: int = 20, fps: float = 10.0) -> bytes:
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (160, 120))
    assert out.isOpened()
    for i in range(frames):
        img = np.full((120, 160, 3), 40, np.uint8)
        cv2.rectangle(img, (i * 6, 40), (i * 6 + 30, 80), (0, 200, 240), -1)
        out.write(img)
    out.release()
    return path.read_bytes()


def test_upload_valid_video_and_use_it_as_camera(api, tmp_path):
    data = _tiny_mp4(tmp_path / "clip.mp4")
    r = api.post("/api/cameras/upload-video", files={"file": ("Сатпаев 1 (copy).mp4", data, "video/mp4")})
    assert r.status_code == 200, r.text
    body = r.json()
    stored = Path(body["path"])
    assert stored.exists() and stored.parent.name == "videos" and stored.parent.parent == api.ctx.data_dir.resolve()
    assert stored.read_bytes() == data
    assert body["filename"] == "Сатпаев 1 (copy).mp4" and body["size"] == len(data)
    assert (body["width"], body["height"]) == (160, 120)
    assert body["fps"] == 10.0 and abs(body["duration_s"] - 2.0) < 0.3
    assert " " not in stored.name and "(" not in stored.name

    # the wizard tests the stored file, then saves it with loop on
    cam = {"name": "Clip", "source_type": "file", "url": body["path"], "modules": ["parking"], "options": {"loop": True}}
    test = api.post("/api/cameras/test", json=cam).json()
    assert test["ok"] and test["width"] == 160
    created = api.post("/api/cameras", json=cam).json()
    assert created["options"] == {"loop": True}
    upd = api.put(f"/api/cameras/{created['id']}", json={"options": {"loop": False}}).json()
    assert upd["options"] == {"loop": False}
    # deleting the camera keeps the file
    assert api.delete(f"/api/cameras/{created['id']}").status_code == 204
    assert stored.exists()


def test_upload_rejects_non_video(api):
    r = api.post("/api/cameras/upload-video", files={"file": ("notes.mp4", b"this is not a video" * 100, "video/mp4")})
    assert r.status_code == 400
    folder = api.ctx.data_dir / "videos"
    assert not folder.exists() or not any(folder.iterdir())
    # no file field at all
    assert api.post("/api/cameras/upload-video", data={"other": "x"}).status_code == 400


def test_upload_needs_operator(api):
    assert api.as_(None).post("/api/cameras/upload-video", files={"file": ("a.mp4", b"x", "video/mp4")}).status_code == 401
