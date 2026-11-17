# A test takes the circle reader's real default path (rough draft, 2026-11-16)

Aria found, in her tree, that my circle module would have raised on first real use, because every test replaced `default_reader` and so the lines behind it never ran. On my seat that import is gone, but the gap is the same: no committed test goes through `judge_room(room, default_reader())` with only the outside world faked. A fault anywhere on that path (the settings file, the request body, the response reading, the time budget) would pass every test and fail on the first live circle.

The change is one test file's worth: a test that points the shared-settings lookup at a temp file, fakes only the HTTP call (`urllib.request.urlopen`) to return a canned model answer, and runs `judge_room` with `default_reader()` unchanged. Passing means settings read, request built, response parsed, budget respected, verdict returned, all real code. A second test fakes the server being down (URLError) and expects unread with the "did not run" reason. No product code changes.

Falsifier: if I can break the real path (rename the settings key, change the response field) and this test still passes, the test is theater.
