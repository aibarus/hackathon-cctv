# Handoff: UI redesign + video-file camera (work in progress)

Branch `ui-redesign-wip`. This was moved here from the old laptop (Celeron N4120, 3 GB RAM) mid-task on 2026-11-26.
`main` holds the finished, verified day-1 build (232 tests passed).

## User request (verbatim)
> the ui of the dashboard is too ai make it not sloppy more polished and apple like. also make a browse file thing in connecting a camera but connecting a video

The full design brief: macOS System Settings feel, background #f5f5f7, white panels, one system-blue accent
(#0071e3 / #0a84ff dark). Yellow is used only for road markings drawn on video. Includes iOS switches,
segmented controls, grouped inset lists, a KZ plate chip, and a wall that fills the screen with 1–3 cameras.
All i18n is kk/ru/en, and Kazakh is the default.

## Done (not yet reviewed)
- Visual redesign across the console: tokens.css, base.css, App shell, all views and components.
  `npm run build` (vue-tsc) passes.
- Backend: `POST /api/cameras/upload-video` in `api/routes/cameras.py`. A camera `options` field was added in
  `api/models.py` and `api/dto.py`, there is a test in `tests/api/test_api_video_upload.py`, and docs/contracts.md
  is updated.
- `console/src/api/http.ts` has the upload client call.
- Before screenshots are in `console/.captures/before/`.

## Left to do
1. **Camera wizard UI** (`console/src/views/CameraWizard.vue`): when the source is "Video file", show a
   Browse… button (accept video/*) with drag-and-drop, the file name, size and an upload progress bar.
   On success, set the url to the returned path and show a "Loop video" switch (default on → `options.loop`).
   Keep typing a manual path as an advanced option. Add kk/ru/en strings.
2. Run the full test suite: `.venv/bin/python -m pytest tests -q`. This was still running when the work was
   moved, so the result is unknown.
3. After screenshots: start `.venv/bin/python app.py --headless --engine fake --port 8010 --data <tmpdir>`,
   then POST /api/setup `{username:"admin",password:"admin12345",language:"kk",modules:["yellow_line","parking"]}`,
   add 2–3 cameras, and run
   `.venv/bin/python tools/capture.py http://127.0.0.1:8010 admin admin12345 console/.captures/after /@1440 /parking@1440 /yellow-line@1440 /cameras/new@1440 /testing@1440 /settings@1440 /@390`.
4. Run an anti-ui-slop critique by a fresh reviewer on the after shots, then fix what it finds.
5. Merge into main.

## Setup on a new machine
- Python 3.12 venv: `uv venv --python 3.12 .venv && uv pip install -e .` (check pyproject for the extras).
- Console: `cd console && npm install && npm run build`.
- `models/`, `data/` and `*.mp4` are gitignored. Fetch the models and samples again (see README).
- The console uses hash routing (`/#/route`).
