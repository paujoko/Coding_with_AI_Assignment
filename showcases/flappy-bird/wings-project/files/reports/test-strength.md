# Test strength

Injected 8 small bug(s) into the code, one at a time, and ran the tests against each (42.0 s). Checked by code, no model involved.

**3 of 8 injected bugs caught.**

Score: 38% (caught / (caught + survived)).
5 survived: every test still passed with the bug in place.
0 not counted: the run stopped before the tests or hit the time limit.
8 of 329 possible spots were tried.

| # | Where | Injected bug | Outcome | Failing tests |
|---|---|---|---|---|
| M1 | flappy/__main__.py line 23 | `1` became `2` | survived |  |
| M2 | flappy/bird.py line 25 | `*` became `/` | survived |  |
| M3 | flappy/catalog.py line 47 | `is` became `is not` | caught | test_req_011_catalog_refuses_paths_outside_the_static_folder[/../config.py], test_req_011_catalog_refuses_paths_outside_the_static_folder[/static/../catalog.py], test_req_011_catalog_refuses_paths_outside_the_static_folder[/static/js/../../handler.py], test_req_011_catalog_refuses_paths_outside_the_static_folder[/flappy/static/index.html], test_req_011_catalog_refuses_paths_outside_the_static_folder[/config.py], test_req_011_catalog_serves_only_packaged_static_files, test_req_011_windows_style_separators_do_not_escape_root, test_req_011_a_directory_is_not_served, test_req_001_root_path_maps_to_index_page, test_req_001_query_string_is_ignored, test_req_001_server_answers_head_without_body, test_req_001_served_javascript_uses_module_imports, test_req_001_every_client_module_is_served_as_javascript[static/js/main.js], test_req_001_every_client_module_is_served_as_javascript[static/js/game.js], test_req_001_every_client_module_is_served_as_javascript[static/js/bird.js], test_req_001_every_client_module_is_served_as_javascript[static/js/pipes.js], test_req_001_every_client_module_is_served_as_javascript[static/js/collision.js], test_req_001_every_client_module_is_served_as_javascript[static/js/scoreboard.js], test_req_001_every_client_module_is_served_as_javascript[static/js/renderer.js], test_req_001_every_client_module_is_served_as_javascript[static/js/input.js], test_req_001_every_client_module_is_served_as_javascript[static/js/constants.js], test_req_001_page_boots_the_client_and_animation_loop, test_req_001_renderer_draws_a_start_state, test_req_009_control_hints_are_part_of_the_served_client, test_req_007_client_never_persists_the_score, test_req_011_client_makes_no_remote_requests, test_req_007_scoreboard_starts_at_zero_and_supports_reset, test_req_001_started_server_reports_url_and_answers_page, test_req_001_main_check_mode_prints_url_and_returns_zero, test_req_001_second_server_run_still_serves_the_page, test_req_011_all_client_assets_are_packaged_and_local, test_req_011_page_references_only_local_relative_assets, test_req_011_every_referenced_asset_is_served_ok (REQ-011, REQ-001, REQ-009, REQ-007) |
| M4 | flappy/collision.py line 37 | `<=` became `<` | survived |  |
| M5 | flappy/config.py line 18 | `False` became `True` | survived |  |
| M6 | flappy/game.py line 61 | the call `self._buildPlayers()` was removed | caught | test_req_001_main_check_mode_prints_url_and_returns_zero (REQ-001) |
| M7 | flappy/handler.py line 36 | removed `not` | caught | test_req_001_server_answers_404_for_missing_path, test_req_001_server_answers_head_without_body, test_req_001_served_javascript_uses_module_imports, test_req_001_every_client_module_is_served_as_javascript[static/js/main.js], test_req_001_every_client_module_is_served_as_javascript[static/js/game.js], test_req_001_every_client_module_is_served_as_javascript[static/js/bird.js], test_req_001_every_client_module_is_served_as_javascript[static/js/pipes.js], test_req_001_every_client_module_is_served_as_javascript[static/js/collision.js], test_req_001_every_client_module_is_served_as_javascript[static/js/scoreboard.js], test_req_001_every_client_module_is_served_as_javascript[static/js/renderer.js], test_req_001_every_client_module_is_served_as_javascript[static/js/input.js], test_req_001_every_client_module_is_served_as_javascript[static/js/constants.js], test_req_001_started_server_reports_url_and_answers_page, test_req_001_main_check_mode_prints_url_and_returns_zero, test_req_001_second_server_run_still_serves_the_page, test_req_011_page_references_only_local_relative_assets, test_req_011_every_referenced_asset_is_served_ok (REQ-001, REQ-011) |
| M8 | flappy/input.py line 50 | `return 0` became `return None` | survived |  |

## Survived

M1, flappy/__main__.py line 23: `1` became `2`

```diff
- config = AppConfig.parse(list(sys.argv[1:]) if argv is None else argv)
+ config = AppConfig.parse(list(sys.argv[2:]) if argv is None else argv)
```
No test failed with this bug in place.

M2, flappy/bird.py line 25: `*` became `/`

```diff
- self.y = PLAYFIELD_HEIGHT * 0.45
+ self.y = PLAYFIELD_HEIGHT / 0.45
```
No test failed with this bug in place.

M4, flappy/collision.py line 37: `<=` became `<`

```diff
- if box["y"] <= 0:
+ if box["y"] < 0:
```
No test failed with this bug in place.

M5, flappy/config.py line 18: `False` became `True`

```diff
- def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, check: bool = False) -> None:
+ def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, check: bool = True) -> None:
```
No test failed with this bug in place.

M8, flappy/input.py line 50: `return 0` became `return None`

```diff
- return 0  # solo: a click anywhere flaps
+ return None  # solo: a click anywhere flaps
```
No test failed with this bug in place.

## Per requirement

| Requirement | Injected bugs its tests caught |
|---|---|
| REQ-001 | 3 |
| REQ-007 | 1 |
| REQ-009 | 1 |
| REQ-011 | 2 |