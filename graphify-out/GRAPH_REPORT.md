# Graph Report - MoneyPrinterTurbo  (2026-10-15)

## Corpus Check
- 193 files · ~286,490 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 8, .ttf 7, .ttc 4)

## Summary
- 5413 nodes · 10740 edges · 399 communities (149 shown, 250 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 656 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b0553439`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Main.py
- pathlib
- config/config.py
- flow.py
- TestTaskService
- IdeaCardStore
- MemoryState
- bgm_pexels.py
- UploadPostService
- TestCli
- InMemoryTaskManager
- Tasks: IG Reel Agent — Daily Supervisor
- DailyRun
- TestLiteLLMProvider
- TestWaveSpeedProvider
- scriptgen.py
- ._request
- TestClaudeCodeProvider
- TestMaterialSearchCache
- TestSoniloService
- TestVideoParams
- store.py
- _video_params
- voice.py
- TestFishAudioErrorHandling
- TestSubtitleService
- TestScriptPromptOptions
- TestVideoService
- TestWebuiBackgroundMusic
- common.sh
- _schedule_cross_post
- BufferClient
- schema.py
- TestElevenLabsMusicService
- HttpException
- _Response
- material.py
- test_batch_material_allocation.py
- _single_tts
- TestWebuiI18n
- asgi.py
- LoomLoomAPIError
- test_webui_task_history.py
- SubMaker
- TestOFoxService
- clip_rank.py
- ofox.py
- LoomLoomQuote
- test_metaso_minimax.py
- TestVoiceService
- TestVolcEngineSeedanceService
- test_webui_settings_transfer.py
- MaterialInfo
- _request_bgm
- volcengine_seedance.py
- TestASGICORS
- tr
- TestBackgroundMusicService
- _run_pipeline
- muapi.py
- _request_bgm
- _render_loomloom_video_settings
- VideoAspect
- test_voxcpm.py
- llm
- TestMptAgentSkill
- TestMaterialTlsVerification
- test_webui_tts_settings.py
- cache_manager.py
- create_subtitle
- TestMaterialUploadService
- _stage_bgm_upload
- _render_audio_settings
- TestVideoControllerHelpers
- TestLoomLoomSettings
- test_kokoro.py
- _button_by_key
- cli.py
- MoneyPrinterTurbo Project
- TestControllerAuthentication
- test_controller_video.py
- _render_video_settings
- _run_generation
- .unused
- TestElevenLabsVoice
- farsi_norm.py
- test_webui_voice_preview.py
- material_upload.py
- preprocess_video
- services/llm.py
- Scheduler
- _FakeVideoDownloadResponse
- TestCoverrProvider
- TestZoomTransitions
- ._capture_source_ranges_for_clip_speed
- _render_key_backup_settings
- task.py
- video_effects.py
- Path
- Data Model: IG Reel Agent — Daily Supervisor
- TestVideoCacheManager
- _image_response
- _png_bytes
- VideoSocialMetadataRequest
- generate_video
- TestSocialMetadata
- .test_download_videos_openai_image_skips_rejected_segment
- _FakeMoviePyClip
- test_webui_local_material_upload.py
- LLMProviderSpec
- storage_dir
- _render_settings_dialog
- TelegramClient
- TestAgnesProvider
- .test_script_order_does_not_skip_unattempted_candidates
- TestAsyncUpdateChecker
- .test_combine_videos_cleans_failed_encoded_clip_and_reader
- _GroupedSelectHarness
- _render_generation_controls
- mpt_agent.py
- IG Reel Agent — Status Report for Product Owner
- TestAPIAuthenticationHTTP
- TestSubtitleBackgroundSettings
- TestTwelveLabsService
- test_webui_custom_audio_upload.py
- _generate_response
- verify_token
- twelvelabs.py
- ._call_with_capture
- root_dir
- TestOFoxMaterialIntegration
- generate_social_metadata
- VideoParams
- test_webui_generation_defaults.py
- SupervisorConfig
- LLMProviderEndpoint
- ._use_litellm_provider
- RedisState
- azure_tts_v1
- Spec: Farsi Instagram Reel Generation Agent (MoneyPrinterTurbo)
- TestConfigPersistence
- TestOpenAIImageProvider
- TestVersionChecker
- .test_pause_leading_and_trailing
- widget
- patch_script_data
- concat_video_clips_with_ffmpeg
- TestRedisTaskManager
- ingest_book
- _render_script_settings
- RedisTaskManager
- test_connection
- Core Principles
- test_youtube_audience.py
- TestTaskStaticFiles
- TestFishAudioVoiceHelpers
- TestTaskArtifacts
- LoomLoomRunError
- AsyncUpdateChecker
- reuse_existing_llm_provider
- TestVideoControllerDeleteHTTP
- _download_response
- TestRedisState
- _get_effective_video_codec
- test_webui_upload_post_settings.py
- BaseState
- _SynchronizedConfig
- WaveSpeedDownloadError
- get_ffmpeg_binary
- 3. Supervisor — the Reel Agent
- buffer_poc.py
- test_webui_kokoro.py
- list_bgm_files
- Test Material Image 1
- TestCliUiDefaults
- .test_nonblocking_update_is_applied_after_runtime_task_finishes
- subtitle.py
- TestLoomLoomVideoBackend
- .test_concat_video_clips_does_not_disable_codec_when_fallback_also_fails
- .test_minimax_tts_reuses_cn_llm_key_and_endpoint
- .test_tts_with_pauses_decode_timeout_returns_failure
- _widget_by_key
- _apply_subtitle_spring_animation
- User Scenarios & Testing *(mandatory)*
- Docker API Service
- validate_pexels_config
- Quickstart: Validate the IG Reel Supervisor End-to-End
- trello
- Specification Quality Checklist: IG Reel Agent — Daily Supervisor
- Implementation Plan: IG Reel Agent — Daily Supervisor
- .test_save_video_streams_chunks_without_materializing_response_content
- _build_redis_url
- _parse_version
- _write_videofile_with_codec_fallback
- Contracts: CLI Commands (supervisor/__main__.py)
- 6. Configuration reference
- 2. Base MPT — generate a video three ways
- Plan: Farsi Instagram Reel Agent (from intent.md 2026-09-29)
- .organizations
- Feature Specification: IG Reel Agent — Daily Supervisor
- test_fluxionai_http_errors_are_not_successful_text
- TestRuntimeEnvironmentDetection
- TestLLMConnection
- redirect_servers
- redirect_servers
- _FakeRedis
- _FakeRedisPipeline
- TestTwelveLabsLive
- generate_script
- .test_cross_post_state_update_retries_transient_backend_failure
- _render_application
- missing_config
- .test_generate_subtitle_uses_whisper_word_timing_without_correction
- TestCheckFfmpegReady
- TestMaterialResolutionTolerance
- .test_gemini_tts_uses_google_genai_and_compatible_submaker_fields
- .test_gemini_tts_uses_configured_model_name
- wrap_text
- MoneyPrinterTurbo + IG Reel Agent — Operator Runbook
- azure_tts_v2
- TestVideoControllerCreateHTTP
- TestFishAudioTaskRestore
- TestFishAudioAPIKey
- TestLiteLLMLiveIntegration
- TestRetryWarningBoundary
- FakeHttpResponse
- webui.sh
- AGENTS.md
- CI Python Tests Job
- Supervisor Implementation Plan
- TestFishAudioDispatch
- .test_real_multi_segment_concatenation_no_drift
- _FakeClip
- _render_subtitle_settings
- WebUI Screenshot (Chinese)
- IG Reel Agent Architecture Plan
- Supervisor CLI Contract
- TestProjectVersionMetadata
- Feature-Scoped Test Rule (never full suite)
- Farsi ZWNJ Broken Fixture
- Farsi Dense-Punctuation Fixture
- Meta-Safe Farsi Reel Script Skill
- DailyRun / IdeaCard Data Model
- Graphify Knowledge-Graph Rules
- Ops Runbook (RUNBOOK.md)
- APIMart Sponsor Logo
- AstraFlow Sponsor Logo
- BytePlus Sponsor Logo
- CCSub Sponsor Logo
- Fluxion AI Sponsor Logo
- Infistar.cc Sponsor Logo
- Metaso Sponsor Logo
- OfoxAI Sponsor Logo
- Picwish Sponsor Logo
- RecCloud Sponsor Logo
- Shengsuan Cloud Sponsor Logo
- Volcengine Sponsor Logo
- Farsi Punctuation-OK Fixture
- moneyprinterturbo

## God Nodes (most connected - your core abstractions)
1. `VideoParams` - 165 edges
2. `TestCli` - 80 edges
3. `TestTaskService` - 76 edges
4. `MaterialInfo` - 73 edges
5. `VideoAspect` - 70 edges
6. `DailyRun` - 70 edges
7. `TestVideoService` - 64 edges
8. `MemoryState` - 58 edges
9. `TestLiteLLMProvider` - 58 edges
10. `llm()` - 55 edges

## Surprising Connections (you probably didn't know these)
- `III. LLM Provider Abstraction` --references--> `LLMProviderSpec`  [INFERRED]
  .specify/memory/constitution.md → app/models/llm_provider.py
- `Constitution Check` --references--> `LLMProviderSpec`  [INFERRED]
  specs/001-ig-reel-supervisor/plan.md → app/models/llm_provider.py
- `3. Data Model` --references--> `VideoParams`  [INFERRED]
  intent/2026-09-29-ig-reel-agent/spec.md → app/models/schema.py
- `Implementation for User Story 2` --references--> `IdeaCard`  [INFERRED]
  specs/001-ig-reel-supervisor/tasks.md → supervisor/store.py
- `3.3 Resume a stuck daily run (FR-13) [LIVE]` --references--> `DailyRun`  [INFERRED]
  docs/ops/RUNBOOK.md → supervisor/store.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **CI/CD Pipeline** — github_workflows_ci_tests, github_workflows_ci_windows_smoke, github_workflows_docker_ghcr, test_readme_pytest [EXTRACTED 1.00]
- **Constitution Governance Principles** — specify_memory_constitution_test_scoped_execution, specify_memory_constitution_trello_first_workflow, specify_memory_constitution_llm_provider_abstraction, specify_memory_constitution_video_pipeline_integrity [EXTRACTED 1.00]
- **Docker Deployment Variants** — docker_compose_webui, docker_compose_api, docker_compose_release, docker_compose_gpu, docker_compose_claude [EXTRACTED 1.00]
- **Farsi TTS-Readiness Test Fixtures** — farsi_fixture_broken_zwnj, farsi_fixture_correct_zwnj, farsi_fixture_dense_punct, farsi_fixture_punct_ok, farsi_fixture_sparse_punct [EXTRACTED 1.00]
- **Farsi Reel Generation Pipeline** — intent_2026_09_29_ig_reel_agent_intent, intent_2026_09_29_ig_reel_agent_intent_2026_09_29_ig_reel_agent_meta_graph_api, intent_2026_09_29_ig_reel_agent_intent_2026_09_29_ig_reel_agent_idea_cards [EXTRACTED 1.00]
- **IG Reel Agent Design Documents** — intent_ig_reel_agent_spec, plan_2026_09_29_ig_reel_agent_plan_ig_reel_agent, po_status_report, specs_001_checklists_requirements [INFERRED 0.85]
- **Supervisor Spec 001 Document Set** — specs_001_spec, specs_001_plan, specs_001_research, specs_001_tasks, specs_001_quickstart, specs_001_data_model [INFERRED 0.95]

## Communities (399 total, 250 thin omitted)

### Community 0 - "Main.py"
Cohesion: 0.08
Nodes (30): is_task_busy(), _resolve_reusable_voice_preview(), task_dir(), _active_generation_tasks(), _build_video_download_name(), _collect_task_summaries(), _count_processing_tasks(), _delete_task() (+22 more)

### Community 2 - "config/config.py"
Cohesion: 0.04
Nodes (31): _can_resolve_hostname(), _decode_linux_route_gateway(), get_container_default_gateway_ip(), get_default_ollama_base_url(), is_running_in_container(), load_config(), _load_toml_config(), __init_logger() (+23 more)

### Community 3 - "flow.py"
Cohesion: 0.06
Nodes (27): make_clips_stage(), run_stage(), build_drivable_stages(), checkpoint_index(), _classify_tts_failure(), _default_day_missed_alert(), _default_manual_fallback(), get_registered_stages() (+19 more)

### Community 5 - "IdeaCardStore"
Cohesion: 0.06
Nodes (39): 3.2 Daily pipeline (FR-2 → FR-12) [BUILD / POC parts], 3.5 Manual daily cycle: pick → send → lock (FR-2 bridge) [LIVE], ack_post(), _default_send(), _fail_reason(), handle_command(), miss_day(), resolve_run() (+31 more)

### Community 6 - "MemoryState"
Cohesion: 0.03
Nodes (3): MemoryState, TestMemoryState, test_queued_audience_survives_config_change()

### Community 7 - "bgm_pexels.py"
Cohesion: 0.06
Nodes (19): list_builtin_bgm_files(), BgmPexelsError, BgmSelection, default_bgm_dir(), default_builtin_files(), _default_proxies(), _default_verify(), download_track() (+11 more)

### Community 8 - "UploadPostService"
Cohesion: 0.06
Nodes (11): UploadPostService, _get_all(), _has_key(), _mock_response(), TestUploadPostService, TestUploadPostServiceDynamicConfig, TestUploadPostYouTubePayload, test_audience_payload_and_snapshot_override() (+3 more)

### Community 10 - "InMemoryTaskManager"
Cohesion: 0.05
Nodes (4): _coerce_task_limit(), TaskManager, InMemoryTaskManager, TestInMemoryTaskManager

### Community 11 - "Tasks: IG Reel Agent — Daily Supervisor"
Cohesion: 0.09
Nodes (22): Dependencies & Execution Order, Format: `[ID] [P?] [Story] Description`, Implementation for User Story 1, Implementation for User Story 2, Implementation Strategy, Incremental Delivery, MVP First (User Story 1 Only), Notes (+14 more)

### Community 12 - "DailyRun"
Cohesion: 0.09
Nodes (25): Implementation for User Story 4, Phase 2: Foundational (Blocking Prerequisites), Phase 6: User Story 4 — Final reel assembled and posted to Instagram (Priority: P4), _re_drive_script_stage(), choose_hook_type(), _recent_hooks(), run_scriptgen_job(), build_tts_params() (+17 more)

### Community 15 - "scriptgen.py"
Cohesion: 0.08
Nodes (16): build_review_request(), build_system_prompt(), build_user_prompt(), caption_flags(), count_farsi_words(), _first_line(), generate_script(), hashtag_flags() (+8 more)

### Community 16 - "._request"
Cohesion: 0.05
Nodes (3): TaskQueueFullError, TestVideoControllerFiles, TestVideoControllerTasks

### Community 18 - "TestMaterialSearchCache"
Cohesion: 0.06
Nodes (3): TestMaterialSearchCache, remote_search(), run_search()

### Community 19 - "TestSoniloService"
Cohesion: 0.05
Nodes (4): _event(), _StreamingResponse, TestSoniloService, create_proxy()

### Community 21 - "store.py"
Cohesion: 0.06
Nodes (7): _atomic_write_json(), ClipUsageStore, _FileLock, IngestProgressStore, JsonStore, MusicUsageStore, StorageDir

### Community 23 - "voice.py"
Cohesion: 0.06
Nodes (18): get_all_azure_voices(), _get_audio_duration_from_file(), get_chatterbox_voices(), get_elevenlabs_api_key(), get_elevenlabs_voices(), get_fish_audio_api_key(), get_fish_audio_voices(), get_gemini_voices() (+10 more)

### Community 24 - "TestFishAudioErrorHandling"
Cohesion: 0.14
Nodes (4): _FakeResponse, TestFishAudioErrorHandling, validate(), _fake_post()

### Community 29 - "common.sh"
Cohesion: 0.11
Nodes (30): check-prerequisites.sh script, check_dir(), check_file(), find_specify_root(), format_speckit_command(), get_current_branch(), get_feature_paths(), get_invoke_separator() (+22 more)

### Community 30 - "_schedule_cross_post"
Cohesion: 0.13
Nodes (11): _ensure_cross_post_terminal_state(), _finalize_cross_post_future(), _patch_cross_post_state(), _record_cross_post_failure(), _register_cross_post_future(), _run_cross_post(), record_background_request(), _run_cross_post_with_slot() (+3 more)

### Community 31 - "BufferClient"
Cohesion: 0.12
Nodes (5): 8. **LIVE** Buffer Reel POC (needs Buffer key + proxy), Tests for User Story 4, BufferClient, BufferError, _gql_str()

### Community 32 - "schema.py"
Cohesion: 0.10
Nodes (27): BaseResponse, BgmRetrieveData, BgmRetrieveResponse, BgmUploadData, BgmUploadResponse, FileData, _get_valid_ui_choice(), SubtitleRequest (+19 more)

### Community 33 - "TestElevenLabsMusicService"
Cohesion: 0.06
Nodes (3): _StreamingResponse, TestElevenLabsMusicService, __init__()

### Community 34 - "HttpException"
Cohesion: 0.09
Nodes (29): ping(), create_audio(), create_subtitle(), create_task(), create_video(), delete_video(), download_video(), get_all_tasks() (+21 more)

### Community 35 - "_Response"
Cohesion: 0.13
Nodes (3): LoomLoomRun, _Response, TestLoomLoomScriptBackend

### Community 36 - "material.py"
Cohesion: 0.06
Nodes (33): _creator_info(), generate_images_openai(), generate_videos_wavespeed(), get_api_key(), _get_tls_verify(), _is_cloudflare_challenge(), is_openai_image_enabled(), _is_wavespeed_retryable_error() (+25 more)

### Community 37 - "test_batch_material_allocation.py"
Cohesion: 0.06
Nodes (19): _get_material_source_groups(), _prioritize_unique_source_clips(), SubClippedVideoClip, FakeClip, render_batch(), run(), test_allocation_tracks_actual_duration_and_speed(), test_failed_clip_does_not_count_as_used() (+11 more)

### Community 38 - "_single_tts"
Cohesion: 0.17
Nodes (19): get_voxcpm_voices(), is_azure_v1_voice(), is_azure_v2_voice(), is_chatterbox_voice(), is_elevenlabs_voice(), is_fish_audio_voice(), is_gemini_voice(), is_kokoro_voice() (+11 more)

### Community 39 - "TestWebuiI18n"
Cohesion: 0.08
Nodes (7): _duplicate_translation_keys(), _format_placeholders(), _load_translation(), _markdown_urls(), _required_translation_keys(), TestWebuiI18n, _TrKeyVisitor

### Community 40 - "asgi.py"
Cohesion: 0.08
Nodes (11): application_lifespan(), configure_browser_access(), reject_untrusted_browser_origin(), configure_cors(), get_application(), is_browser_origin_allowed(), _normalize_allowed_origin(), parse_cors_allowed_origins() (+3 more)

### Community 41 - "LoomLoomAPIError"
Cohesion: 0.15
Nodes (9): LoomLoomAPIError, LoomLoomCandidateError, LoomLoomScriptBackend, LoomLoomScriptBatch, LoomLoomScriptBatchResult, LoomLoomScriptCandidate, LoomLoomVideoBackend, LoomLoomVideoBatch (+1 more)

### Community 42 - "test_webui_task_history.py"
Cohesion: 0.10
Nodes (7): _load_task_history_helpers(), test_build_video_download_name_does_not_overmatch_similar_names(), test_find_final_task_video_ignores_intermediate_files(), test_find_final_task_video_returns_first_numbered_output(), test_history_scan_skips_non_object_script_payload(), test_restore_requirements_allow_replacing_upload_with_other_voice_modes(), test_restore_requirements_require_file_in_upload_voice_mode()

### Community 43 - "SubMaker"
Cohesion: 0.11
Nodes (18): chatterbox_tts(), _configure_pydub_ffmpeg(), elevenlabs_tts(), ensure_file_path_exists(), ensure_legacy_submaker_fields(), fish_audio_tts(), gemini_tts(), get_audio_duration() (+10 more)

### Community 45 - "clip_rank.py"
Cohesion: 0.11
Nodes (13): candidates_from_materials(), _clean_terms(), ClipRankError, ClipSelection, _default_llm(), default_material_factory(), default_search(), derive_scene_terms() (+5 more)

### Community 46 - "ofox.py"
Cohesion: 0.12
Nodes (19): _base_url(), _bounded_float(), _config_bool(), _duration_bounds(), generate_videos(), get_api_key(), is_enabled(), _is_retryable_error() (+11 more)

### Community 47 - "LoomLoomQuote"
Cohesion: 0.12
Nodes (18): LoomLoomExecution, LoomLoomQuote, LoomLoomVideoCapability, LoomLoomVideoModel, helpers(), quote_page(), test_batch_script_and_video_use_settings_key_without_local_llm(), test_capability_cache_isolated_by_endpoint_and_key_and_recovers() (+10 more)

### Community 48 - "test_metaso_minimax.py"
Cohesion: 0.07
Nodes (31): _base_url(), _bounded_float(), generate_videos(), get_api_key(), is_enabled(), _is_retryable_error(), MetasoMiniMaxDownloadError, MetasoMiniMaxError (+23 more)

### Community 51 - "test_webui_settings_transfer.py"
Cohesion: 0.10
Nodes (20): _encode(), _FakeStreamlit, _load_settings_transfer_helpers(), _record_runtime_config(), _sample_config_sections(), test_credential_widget_state_keys_cover_shared_input_aliases(), test_key_backup_carries_llm_provider_extra_fields_with_the_key(), test_key_backup_collects_credentials_and_their_companion_settings() (+12 more)

### Community 52 - "MaterialInfo"
Cohesion: 0.10
Nodes (23): MaterialInfo, _download_materials_in_parallel(), download_videos(), _download_videos_by_script_order(), _download_videos_metaso_minimax_on_demand(), _download_videos_muapi_on_demand(), _download_videos_ofox_on_demand(), _download_videos_openai_image_on_demand() (+15 more)

### Community 53 - "_request_bgm"
Cohesion: 0.13
Nodes (9): _create_video_proxy(), generate_bgm(), get_api_key(), _model_id(), _remove_file(), _request_bgm(), _request_timeout(), _safe_response_error() (+1 more)

### Community 54 - "volcengine_seedance.py"
Cohesion: 0.13
Nodes (20): _download_videos_seedance_on_demand(), _base_url(), _bounded_float(), _config_bool(), _duration_bounds(), generate_videos(), get_api_key(), is_enabled() (+12 more)

### Community 56 - "tr"
Cohesion: 0.14
Nodes (16): poll_available_update(), _create_loomloom_script_backend(), _handle_loomloom_poll_error(), _loomloom_script_signature(), _friendly(), _render_brand(), _render_loomloom_candidates(), _render_loomloom_run_progress() (+8 more)

### Community 57 - "TestBackgroundMusicService"
Cohesion: 0.07
Nodes (4): _FakeRequest, TestBackgroundMusicService, _TextUpload, _UnseekableUpload

### Community 58 - "_run_pipeline"
Cohesion: 0.08
Nodes (30): VideoConcatMode, VideoFitMode, VideoTransitionMode, generate_audio(), generate_final_videos(), generate_script(), generate_subtitle(), generate_terms() (+22 more)

### Community 59 - "muapi.py"
Cohesion: 0.09
Nodes (33): _base_url(), _bounded_float(), _config_bool(), _duration_bounds(), _endpoint(), generate_videos(), get_api_key(), is_enabled() (+25 more)

### Community 60 - "_request_bgm"
Cohesion: 0.11
Nodes (13): _base_url(), _create_video_proxy(), generate_bgm(), get_api_key(), _normalize_service_id(), _parse_event(), _remove_file(), _request_bgm() (+5 more)

### Community 61 - "_render_loomloom_video_settings"
Cohesion: 0.08
Nodes (17): snapshot_config_with_pending(), _create_loomloom_video_backend(), _current_loomloom_video_quote_context(), _effective_loomloom_api_token(), _effective_script_generation_backend(), _format_loomloom_video_model_option(), _format_numeric_range(), _load_loomloom_video_capability() (+9 more)

### Community 62 - "VideoAspect"
Cohesion: 0.11
Nodes (16): VideoAspect, _cache_dir(), _cache_key(), _cache_path(), _cached_source_info(), cleanup_expired_material_search_cache(), get_material_search_cache_lock(), load_material_search_cache() (+8 more)

### Community 63 - "test_voxcpm.py"
Cohesion: 0.09
Nodes (24): _encode_voxcpm_audio_data_uri(), _iter_voxcpm_sse_events(), prepare_voxcpm_reference_audio(), voxcpm_tts(), _FakeSegment, _sse_event(), _sse_lines(), test_prepare_voxcpm_reference_audio_bounds_conversion_and_cleans_temps() (+16 more)

### Community 64 - "llm"
Cohesion: 0.11
Nodes (4): llm(), TestLLMFallbackProvider, fake(), test_generated_long_script_autofills_video_count_once_and_shows_shortfall()

### Community 67 - "test_webui_tts_settings.py"
Cohesion: 0.11
Nodes (13): _load_translation(), test_all_tts_api_key_labels_include_an_official_configuration_link(), test_elevenlabs_environment_key_is_used_without_persisting_it(), test_elevenlabs_reconnect_restores_saved_key_before_loading_voices(), test_minimax_reconnect_restores_saved_tts_key(), test_minimax_shared_llm_key_is_not_duplicated_in_tts_config(), test_minimax_voice_selector_accepts_a_custom_voice_id(), test_minimax_voices_load_only_on_demand_and_sync_the_selected_voice() (+5 more)

### Community 68 - "cache_manager.py"
Cohesion: 0.19
Nodes (9): clean_video_cache(), get_video_cache_stats(), _is_cleanup_candidate(), _iter_video_cache_entries(), _validate_max_age_days(), video_cache_dir(), VideoCacheCleanupResult, _VideoCacheEntry (+1 more)

### Community 69 - "create_subtitle"
Cohesion: 0.08
Nodes (19): correct(), _build_subtitle_formatter(), formatter(), _build_subtitle_items_from_edge_cues(), _build_subtitle_items_from_edge_cues_words(), _build_subtitle_items_from_legacy_submaker(), _build_subtitle_items_from_legacy_submaker_words(), create_subtitle() (+11 more)

### Community 70 - "TestMaterialUploadService"
Cohesion: 0.09
Nodes (4): _image_bytes(), TestMaterialUploadService, _TextUpload, _UnseekableUpload

### Community 71 - "_stage_bgm_upload"
Cohesion: 0.14
Nodes (9): BgmServiceError, BgmUploadError, _remove_staged_file(), sanitize_upload_filename(), save_bgm_upload(), _stage_bgm_upload(), _validate_audio(), validate_audio_file() (+1 more)

### Community 72 - "_render_audio_settings"
Cohesion: 0.07
Nodes (26): size(), _cache_minimax_voices(), _clear_voxcpm_prompt_state(), _clear_voxcpm_prompt_transcript(), _clear_voxcpm_separate_prompt_audio(), _credential_signature(), _detect_audio_mime(), _get_cached_minimax_voices() (+18 more)

### Community 74 - "TestLoomLoomSettings"
Cohesion: 0.10
Nodes (7): _coerce_seconds_setting(), LoomLoomConfigurationError, LoomLoomConfirmedVideoRequest, LoomLoomSettings, resolve_api_token(), video_settings_from_mapping(), TestLoomLoomSettings

### Community 75 - "test_kokoro.py"
Cohesion: 0.15
Nodes (12): get_kokoro_voices(), _normalize_kokoro_voices(), test_live_voice_discovery(), kokoro_config(), test_failed_audio_never_overwrites_output(), test_pinned_voices_do_not_request_server(), test_transient_error_retries_successfully(), test_transport_closes_audio_and_preserves_contract() (+4 more)

### Community 76 - "_button_by_key"
Cohesion: 0.12
Nodes (9): _button_by_key(), test_full_preview_reports_when_tts_returns_no_audio(), test_full_preview_returns_immediately_when_runtime_config_is_busy(), test_full_preview_uses_script_and_reuses_identical_cached_audio(), test_full_preview_warns_when_audio_duration_is_unavailable(), test_full_voiceover_preview_is_disabled_until_script_exists(), test_script_shows_estimate_and_enables_full_voiceover_preview(), test_short_preview_autoplays_only_after_explicit_click_and_reuses_cache() (+1 more)

### Community 77 - "cli.py"
Cohesion: 0.07
Nodes (36): get_uuid(), _bgm_type(), _build_batch_tasks(), build_video_params(), _CliHelpFormatter, _clip_speed(), _hex_color(), _load_batch_manifest() (+28 more)

### Community 78 - "MoneyPrinterTurbo Project"
Cohesion: 0.10
Nodes (21): Edge TTS Voice List, Bug Report Issue Template, Issue Template Config, Feature Request Issue Template, Vulnerability Reporting Process, Farsi Instagram Reel Agent Intent, Idea Card Store, Maktab Jazheh Brand (+13 more)

### Community 80 - "test_controller_video.py"
Cohesion: 0.08
Nodes (14): format_log_record(), _project_relative_path(), TestVideoControllerListHTTP, _attribute_name(), _log_record(), test_active_task_uses_terminal_state_when_outside_runtime_page(), test_generation_controls_submit_background_task_instead_of_blocking_page(), test_generation_log_fragment_refreshes_within_half_a_second() (+6 more)

### Community 81 - "_render_video_settings"
Cohesion: 0.10
Nodes (15): normalize_clip_speed(), _effective_voice_rate_before_audio_panel(), _estimate_voiceover_duration_range(), grouped_selectbox(), localized_widget_key(), _loomloom_video_coverage_plan(), _matching_full_voice_preview_duration(), _render_metaso_minimax_video_settings() (+7 more)

### Community 82 - "_run_generation"
Cohesion: 0.11
Nodes (11): file_iterator(), start(), _append_task_log(), get_task_logs(), _run_generation(), test_task_preflight_rejects_missing_key_before_script_generation(), test_task_preflight_rejects_missing_key_before_script_generation(), test_webui_worker_forwards_reference_audio_to_pipeline() (+3 more)

### Community 83 - ".unused"
Cohesion: 0.22
Nodes (8): 4. Operator surface (Telegram) [PARTIAL — outbound live, reply loop BUILD], 7. Data & storage layout, Contracts: Telegram Bot Commands (FR-15), Outbound bot messages (bot → operator), 6. End-to-end daily flow (fully mocked), Functional Requirements, Key Entities, Requirements *(mandatory)*

### Community 85 - "farsi_norm.py"
Cohesion: 0.09
Nodes (20): 3. Farsi normalization + validator, 1. Public media host for Buffer (R-9 revised), 2. TTS provider + rate-limit fallback, 3. LLM provider abstraction + fallback, 4. Scheduling — our-side, immediate post (R-4), 5. Egress through SOCKS5 proxy (R-7), 7. Deterministic card ids for idempotent ingest (R-11), 8. Out of scope (R-8 / R-13) (+12 more)

### Community 86 - "test_webui_voice_preview.py"
Cohesion: 0.16
Nodes (12): _FakeAudioUpload, _load_duration_estimator(), _load_provider_signature(), _load_voxcpm_state_helpers(), _session_audio(), test_duration_estimator_is_local_and_respects_voice_rate(), test_invalid_reference_upload_blocks_voxcpm_preview_only(), test_provider_signature_changes_when_api_key_changes() (+4 more)

### Community 87 - "material_upload.py"
Cohesion: 0.21
Nodes (10): _material_kind(), MaterialServiceError, MaterialUploadError, _remove_staged_file(), sanitize_material_filename(), save_material_upload(), _stage_material_upload(), uploaded_material_dir() (+2 more)

### Community 88 - "preprocess_video"
Cohesion: 0.15
Nodes (11): close_clip(), process_one_clip(), delete_files(), _fit_clip_to_canvas(), is_material_resolution_acceptable(), _open_image_clip_with_fallback(), _open_video_clip_quietly(), preprocess_video() (+3 more)

### Community 89 - "services/llm.py"
Cohesion: 0.08
Nodes (13): get_llm_provider(), LLMProviderField, normalize_provider_override(), _config_toml(), main(), _pexels_keys(), _proxies(), test_fluxionai_registry_metadata() (+5 more)

### Community 90 - "Scheduler"
Cohesion: 0.16
Nodes (4): get_scheduler(), now_tehran(), Scheduler, start_scheduler()

### Community 93 - "TestZoomTransitions"
Cohesion: 0.13
Nodes (4): _detail_frame(), _gradient_clip(), TestFadeAndSlideTransitions, TestZoomTransitions

### Community 95 - "_render_key_backup_settings"
Cohesion: 0.09
Nodes (15): resolve_builtin_bgm_file(), _apply_key_backup(), _build_key_backup_payload(), _build_settings_preset_payload(), _collect_key_backup(), _count_backup_keys(), _credential_widget_state_keys(), _is_backup_config_key() (+7 more)

### Community 96 - "task.py"
Cohesion: 0.08
Nodes (13): _is_cross_post_active_in_process(), _is_cross_post_owner_alive(), _is_windows_process_alive(), recover_interrupted_cross_posts(), _subtitle_font_supports_sample(), subtitle_font_supports_text(), run_in_background(), text_to_srt() (+5 more)

### Community 97 - "video_effects.py"
Cohesion: 0.18
Nodes (10): fadein_transition(), fadeout_transition(), slidein_transition(), position(), slideout_transition(), _zoom_frame(), zoomin_transition(), scale_effect() (+2 more)

### Community 98 - "Path"
Cohesion: 0.18
Nodes (7): ensure_config(), ensure_project(), generate_video(), log(), run_checked(), _safe_extract(), SkillError

### Community 99 - "Data Model: IG Reel Agent — Daily Supervisor"
Cohesion: 0.25
Nodes (7): ClipUsageLog, DailyRun, Data Model: IG Reel Agent — Daily Supervisor, HookRotationLog, IdeaCard, IngestProgress, MusicUsageLog

### Community 103 - "VideoSocialMetadataRequest"
Cohesion: 0.13
Nodes (10): generate_video_script(), generate_video_social_metadata(), generate_video_terms(), VideoScriptParams, VideoScriptRequest, VideoSocialMetadataParams, VideoSocialMetadataRequest, VideoTermsParams (+2 more)

### Community 104 - "generate_video"
Cohesion: 0.17
Nodes (7): generate_video(), create_text_clip(), resolve_subtitle_background_color(), _get_temp_audio_dir(), _get_visible_center_position(), _hex_to_rgb(), _rounded_subtitle_background_clip()

### Community 108 - "test_webui_local_material_upload.py"
Cohesion: 0.23
Nodes (9): _FakeStreamlit, _image_bytes(), _run_webui_upload_block(), _StoppedUpload, test_webui_enforces_image_size_limit(), test_webui_persists_valid_image_and_session_materials(), test_webui_rejects_invalid_image_before_starting_task(), test_webui_rolls_back_earlier_files_when_later_upload_is_invalid() (+1 more)

### Community 110 - "storage_dir"
Cohesion: 0.18
Nodes (9): resolve_bgm_file(), uploaded_bgm_dir(), save_video(), get_bgm_file(), md5(), storage_dir(), Epic C — Media, default_download() (+1 more)

### Community 111 - "_render_settings_dialog"
Cohesion: 0.12
Nodes (11): _format_file_size(), format_llm_connection_error(), get_llm_provider_label(), get_llm_provider_tips(), _get_material_api_keys(), _get_video_cache_stats(), _get_video_cache_stats_data(), _render_cache_management_settings() (+3 more)

### Community 112 - "TelegramClient"
Cohesion: 0.17
Nodes (3): get_client(), _load_proxies(), TelegramClient

### Community 115 - "TestAsyncUpdateChecker"
Cohesion: 0.21
Nodes (3): TestAsyncUpdateChecker, check(), slow_check()

### Community 117 - "_GroupedSelectHarness"
Cohesion: 0.16
Nodes (6): _GroupedSelectHarness, _running_app(), test_grouped_video_source_applies_first_change_and_allows_switching_back(), test_grouped_video_source_ignores_unknown_event_and_repairs_saved_value(), test_grouped_video_source_keeps_groups_and_accessible_label_binding(), test_stock_concurrency_only_appears_for_stock_sources()

### Community 118 - "_render_generation_controls"
Cohesion: 0.09
Nodes (23): should_use_bgm(), is_enabled(), is_enabled(), _add_active_generation_task(), _build_uploaded_file_path(), _get_reusable_full_voice_preview(), _get_unmet_restore_upload_requirements(), _get_voice_preview_provider_signature() (+15 more)

### Community 119 - "mpt_agent.py"
Cohesion: 0.20
Nodes (6): main(), parse_args(), report_invalid_pexels_config(), report_missing_config(), result_manifest_path(), write_result_manifest()

### Community 120 - "IG Reel Agent — Status Report for Product Owner"
Cohesion: 0.14
Nodes (13): Content Pipeline (Epic A — Complete), Decisions & Architecture (settled), Dependencies & Order of Work, Epic C — Media Production (5 tasks, not started), Epic D — Publishing & Deployment (6 tasks, mostly not started), Executive Summary, Final Validation (1 task), IG Reel Agent — Status Report for Product Owner (+5 more)

### Community 124 - "test_webui_custom_audio_upload.py"
Cohesion: 0.21
Nodes (8): _FakeStreamlit, _run_webui_audio_block(), _StoppedUpload, test_webui_enforces_custom_audio_size_limit(), test_webui_keeps_valid_voiceover_in_the_current_task_directory(), test_webui_rejects_corrupt_custom_audio_before_task_start(), _upload(), _wav_bytes()

### Community 125 - "_generate_response"
Cohesion: 0.10
Nodes (12): build_claude_code_env(), coerce_claude_code_timeout(), _extract_chat_completion_text(), _extract_qwen_generation_text(), _generate_response(), _get_response_field(), _is_conflicting_claude_code_env(), _normalize_text_response() (+4 more)

### Community 126 - "verify_token"
Cohesion: 0.16
Nodes (7): exception_handler(), protect_generated_task_files(), get_api_key(), get_api_key_values(), get_task_id(), normalize_task_id(), verify_token()

### Community 127 - "twelvelabs.py"
Cohesion: 0.26
Nodes (7): analyze_clip(), _client(), _cosine(), embed_text(), _embed_text_cached(), is_enabled(), rerank_terms_by_subject()

### Community 129 - "root_dir"
Cohesion: 0.08
Nodes (17): _apply_pending_config_updates_locked(), delete_config_nonblocking(), _flush_pending_config_locked(), _pending_update_key(), _run_deferred_config_flush(), runtime_config_lock(), save_config(), _schedule_deferred_config_flush() (+9 more)

### Community 131 - "generate_social_metadata"
Cohesion: 0.16
Nodes (15): build_social_metadata_prompt(), _clamp_text(), _fallback_app_config(), _fallback_social_metadata(), generate_social_metadata(), generate_terms(), parse_terms(), _limit_social_text() (+7 more)

### Community 132 - "VideoParams"
Cohesion: 0.05
Nodes (11): VideoParams, submit_generation(), TestClipSpeed, TestVolcEngineSeedanceMaterialIntegration, test_scheduling_failure_is_saved_as_terminal_task_state(), test_submit_generation_copies_params_before_starting_worker(), test_submit_generation_keeps_voxcpm_reference_audio_out_of_params(), test_submit_generation_returns_while_pipeline_is_still_running() (+3 more)

### Community 133 - "test_webui_generation_defaults.py"
Cohesion: 0.31
Nodes (8): _new_app(), test_invalid_saved_generation_settings_fall_back_without_breaking_webui(), test_loomloom_tuning_survives_restart_without_persisting_payment_state(), test_ofox_source_shows_unchecked_paid_task_confirmation(), test_reusable_generation_settings_survive_a_new_webui_session(), test_script_order_constraint_does_not_replace_saved_concat_preference(), test_seedance_source_shows_unchecked_paid_task_confirmation(), _widget_by_key()

### Community 134 - "SupervisorConfig"
Cohesion: 0.23
Nodes (5): SupervisorConfig, _cloudinary_url(), host_video(), MediaHostError, _r2_url()

### Community 138 - "azure_tts_v1"
Cohesion: 0.13
Nodes (7): azure_tts_v1(), convert_rate_to_percent(), create_edge_tts_communicate(), get_edge_tts_timeout_seconds(), parse_voice_name(), stream_edge_tts_chunks(), _stream_edge_tts_sync_with_timeout()

### Community 139 - "Spec: Farsi Instagram Reel Generation Agent (MoneyPrinterTurbo)"
Cohesion: 0.14
Nodes (13): 10. Out of Scope, 1. Problem Summary, 2.1 Functional, 2.2 Non-Functional, 2. Requirements, 3. Data Model, 4. API Contracts, 5. UX / UI Design (+5 more)

### Community 143 - ".test_pause_leading_and_trailing"
Cohesion: 0.24
Nodes (6): fake_silence(), fake_single_tts(), fake_silence(), fake_silence(), fake_single_tts(), _write_test_wav()

### Community 144 - "widget"
Cohesion: 0.36
Nodes (6): test_batch_candidate_autofill_once_preserves_manual_count(), test_changed_billable_inputs_allow_one_new_quote_attempt(), test_failed_quote_pauses_until_manual_retry_and_recovers(), test_incomplete_input_clears_failed_quote_without_network(), test_unrelated_edits_do_not_retry_failed_quote(), widget()

### Community 145 - "patch_script_data"
Cohesion: 0.25
Nodes (5): patch_script_data(), _script_file(), _write_json_atomic(), write_script_data(), save_script_data()

### Community 146 - "concat_video_clips_with_ffmpeg"
Cohesion: 0.20
Nodes (8): concat_video_clips_with_ffmpeg(), build_command(), run_concat(), _describe_concat_output_progress(), _escape_ffmpeg_concat_path(), _format_ffmpeg_concat_path(), _run_concat_with_heartbeat(), log_heartbeat()

### Community 148 - "ingest_book"
Cohesion: 0.20
Nodes (6): chunk_text(), ingest_book(), IngestResult, _parse_llm_response(), read_book_text(), _read_pdf()

### Community 149 - "_render_script_settings"
Cohesion: 0.12
Nodes (8): _open_material_settings_dialog(), _open_settings_dialog(), _render_local_script_generation(), render_script_prompt_preview(), _render_script_settings(), reset_script_system_prompt(), _run_llm_read_operation(), _saved_ui_choice()

### Community 151 - "test_connection"
Cohesion: 0.18
Nodes (6): _base_url(), ElevenLabsAuthenticationError, ElevenLabsMusicError, ElevenLabsPaidPlanRequiredError, test_connection(), validate_generation_access()

### Community 152 - "Core Principles"
Cohesion: 0.18
Nodes (10): Additional Constraints, Core Principles, Development Workflow, Governance, I. Test-Scoped Execution, II. Trello-First Task Workflow, III. LLM Provider Abstraction, IV. Video Pipeline Integrity (+2 more)

### Community 160 - "AsyncUpdateChecker"
Cohesion: 0.20
Nodes (3): AsyncUpdateChecker, UpdateCheckSnapshot, catalan_app()

### Community 161 - "reuse_existing_llm_provider"
Cohesion: 0.24
Nodes (5): apply_environment_config(), _plain_config_value(), _provider_is_ready(), _replace_config_value(), reuse_existing_llm_provider()

### Community 167 - "_get_effective_video_codec"
Cohesion: 0.33
Nodes (3): _ffmpeg_encoder_exists(), _get_configured_video_codec(), _get_effective_video_codec()

### Community 168 - "test_webui_upload_post_settings.py"
Cohesion: 0.27
Nodes (5): test_webui_upload_post_checkboxes_stay_decoupled(), test_webui_upload_post_youtube_privacy_fallback_to_public(), test_youtube_audience_hidden_for_other_platforms(), test_youtube_audience_selection_persists_on_first_change(), _widget_by_key()

### Community 172 - "get_ffmpeg_binary"
Cohesion: 0.15
Nodes (7): get_ffmpeg_binary(), _concat_audio_files(), generate_silent_audio(), _publish_tts_ffmpeg_output(), _run_tts_ffmpeg(), check_ffmpeg_ready(), get_ffmpeg_binary()

### Community 173 - "3. Supervisor — the Reel Agent"
Cohesion: 0.33
Nodes (6): 3.1 Ingest a book into idea cards (FR-1) [LIVE], 3.3 Resume a stuck daily run (FR-13) [LIVE], 3.4 Serve (scheduler + bot) [BUILD], 3.6 Buffer post POC [POC], 3.7 Media-chain proof (R-10) [POC], 3. Supervisor — the Reel Agent

### Community 174 - "buffer_poc.py"
Cohesion: 0.43
Nodes (4): _banner(), _load_config_toml(), main(), _proxies_from_config()

### Community 175 - "test_webui_kokoro.py"
Cohesion: 0.27
Nodes (5): selected_voice(), test_endpoint_or_credential_change_invalidates_cache(), test_first_open_offline_preserves_saved_voice(), test_manual_voices_and_clearing_them(), test_online_offline_recovery_retains_selection()

### Community 177 - "Test Material Image 1"
Cohesion: 0.22
Nodes (9): Test Material Image 1, Test Material Image 2, Test Material Image 3, Test Material Image 4, Test Material Image 5, Test Material Image 6, Test Material Image 7, Test Material Image 8 (+1 more)

### Community 180 - "subtitle.py"
Cohesion: 0.19
Nodes (7): create(), _ensure_model_loaded(), file_to_subtitles(), levenshtein_distance(), similarity(), transcribe_audio_bytes(), str_contains_punctuation()

### Community 181 - "TestLoomLoomVideoBackend"
Cohesion: 0.11
Nodes (3): _DownloadResponse, TestLoomLoomVideoBackend, _video_capability_payload()

### Community 186 - "_widget_by_key"
Cohesion: 0.22
Nodes (5): test_ai_video_settings_prioritize_sponsors_and_own_shengsuan_key(), test_configure_llm_link_opens_settings_on_llm_tab(), test_fluxionai_settings_defaults_and_connection_button(), test_kimi_platform_selection_keeps_endpoint_configuration_consistent(), _widget_by_key()

### Community 187 - "_apply_subtitle_spring_animation"
Cohesion: 0.25
Nodes (4): _apply_subtitle_spring_animation(), transform_frame(), _get_subtitle_spring_scale(), _scale_subtitle_frame_on_canvas()

### Community 188 - "User Scenarios & Testing *(mandatory)*"
Cohesion: 0.33
Nodes (6): Edge Cases, User Scenarios & Testing *(mandatory)*, User Story 1 — Operator ingests a book into the idea-card pool (Priority: P1), User Story 2 — Operator picks today's card at 08:00 Tehran (Priority: P2), User Story 3 — Farsi script generated and auto-validated before video build (Priority: P3), User Story 4 — Final reel assembled and posted to Instagram (Priority: P4)

### Community 189 - "Docker API Service"
Cohesion: 0.36
Nodes (8): Docker API Service, Docker Claude Subscription Variant, Docker GPU Override, Docker Release Compose (Prebuilt Image), Docker WebUI Service, MPT AI Agent Video Skill, Docker GHCR Publish Workflow, AI Agent Workflow

### Community 190 - "validate_pexels_config"
Cohesion: 0.25
Nodes (4): _parse_string_list(), selected_video_source(), validate_pexels_config(), _validate_pexels_key()

### Community 191 - "Quickstart: Validate the IG Reel Supervisor End-to-End"
Cohesion: 0.22
Nodes (7): 1. Ingest a book (offline-OK with a stub LLM), 2. Store invariants, 4. Script generation + auto-validation gate, 5. Retry / backoff / resume engine, After any code change, Prerequisites, Quickstart: Validate the IG Reel Supervisor End-to-End

### Community 192 - "trello"
Cohesion: 0.25
Nodes (7): mcp, trello, plugin, $schema, enabled, type, url

### Community 193 - "Specification Quality Checklist: IG Reel Agent — Daily Supervisor"
Cohesion: 0.25
Nodes (5): Content Quality, Feature Readiness, Notes, Requirement Completeness, Specification Quality Checklist: IG Reel Agent — Daily Supervisor

### Community 194 - "Implementation Plan: IG Reel Agent — Daily Supervisor"
Cohesion: 0.25
Nodes (8): Complexity Tracking, Constitution Check, Documentation (this feature), Implementation Plan: IG Reel Agent — Daily Supervisor, Project Structure, Source Code (repository root), Summary, Technical Context

### Community 199 - "_write_videofile_with_codec_fallback"
Cohesion: 0.40
Nodes (3): _disable_runtime_video_codec(), _fallback_write_videofile(), _write_videofile_with_codec_fallback()

### Community 200 - "Contracts: CLI Commands (supervisor/__main__.py)"
Cohesion: 0.33
Nodes (5): Contracts: CLI Commands (supervisor/__main__.py), `ingest-books <file>`, POC / debug commands (ops, not part of the shipped pipeline), `resume <run_id>`, `serve`

### Community 201 - "6. Configuration reference"
Cohesion: 0.40
Nodes (5): 6. Configuration reference, API key for MPT (LLM/TTS/footage), `[app]` — LLM + media, `[proxy]` — egress relay (R-7), `[supervisor]` — the Reel Agent

### Community 202 - "2. Base MPT — generate a video three ways"
Cohesion: 0.50
Nodes (4): 2.1 WebUI [LIVE], 2.2 API service [LIVE], 2.3 Pure CLI [LIVE], 2. Base MPT — generate a video three ways

### Community 204 - "Plan: Farsi Instagram Reel Agent (from intent.md 2026-09-29)"
Cohesion: 0.20
Nodes (9): Config key contract (defines everything below; add to `config.example.toml`, expose in `app/config/config.py`), Data model (store: `supervisor/store.py`, JSON files under `storage/`, created with `mkdir -p` at startup; atomic write = temp+rename; file lock per store), Epic B — Content, Epic D — Post, operator surface, ship, Features, Order of work, Plan: Farsi Instagram Reel Agent (from intent.md 2026-09-29), Resolve first (+1 more)

### Community 205 - ".organizations"
Cohesion: 0.33
Nodes (4): Config keys (`[supervisor]`), Contracts: Buffer Reel Post (FR-11), Failure & fallback, Post flow

### Community 206 - "Feature Specification: IG Reel Agent — Daily Supervisor"
Cohesion: 0.29
Nodes (7): Assumptions, Clarifications, Feature Specification: IG Reel Agent — Daily Supervisor, Measurable Outcomes, Session 2026-10-07, Session 2026-10-11, Success Criteria *(mandatory)*

### Community 207 - "test_fluxionai_http_errors_are_not_successful_text"
Cohesion: 0.33
Nodes (3): test_fluxionai_defaults_and_group_overrides(), respond(), test_fluxionai_http_errors_are_not_successful_text()

### Community 210 - "redirect_servers"
Cohesion: 0.38
Nodes (5): redirect_servers(), do_GET(), do_POST(), _redirect(), test_music_provider_rejects_redirect_without_replaying_credentials_or_video()

### Community 211 - "redirect_servers"
Cohesion: 0.38
Nodes (5): redirect_servers(), do_GET(), do_POST(), _redirect(), test_paid_video_provider_rejects_redirect_without_replaying_request()

### Community 218 - "generate_script"
Cohesion: 0.53
Nodes (6): build_script_prompt(), generate_script(), format_response(), run_attempt(), _limit_script_text(), _normalize_script_paragraph_number()

### Community 220 - "_render_application"
Cohesion: 0.20
Nodes (7): _apply_pending_settings_preset(), _apply_pending_task_restore(), _apply_restored_params(), _build_restore_upload_requirements(), _render_application(), reset_subtitle_settings(), _set_stable_widget_value()

### Community 221 - "missing_config"
Cohesion: 0.33
Nodes (3): has_cli_option(), _has_configured_value(), missing_config()

### Community 233 - "wrap_text"
Cohesion: 1.00
Nodes (3): wrap_text(), get_text_size(), split_long_token()

### Community 234 - "MoneyPrinterTurbo + IG Reel Agent — Operator Runbook"
Cohesion: 0.18
Nodes (9): _force_utf8_console(), 0. System map, 10. Troubleshooting & recovery, 11. TL;DR operator loop (today), 1. Environment setup, 5. Daily timing, 8. Deployment (Docker) [LIVE for MPT; supervisor service pending], 9. Tests (+1 more)

### Community 235 - "azure_tts_v2"
Cohesion: 0.50
Nodes (4): azure_tts_v2(), _format_duration_to_offset(), speech_synthesizer_word_boundary_cb(), _build_azure_v2_ssml()

### Community 245 - "webui.sh"
Cohesion: 0.60
Nodes (4): find_available_port(), find_port(), PYTHONPATH, webui.sh script

### Community 250 - "CI Python Tests Job"
Cohesion: 0.67
Nodes (4): CI Python Tests Job, CI Windows Smoke Tests, Test Directory Documentation, Pytest Test Runner

### Community 252 - "Supervisor Implementation Plan"
Cohesion: 0.50
Nodes (4): Supervisor Implementation Plan, Supervisor Quickstart Validation Guide, Supervisor Research Decisions (TTS fallback, LLM, media host), Supervisor Task Breakdown (T001..T054)

### Community 260 - "_render_subtitle_settings"
Cohesion: 0.09
Nodes (15): subtitle_colors_are_indistinguishable(), font_dir(), public_dir(), resolve_ui_language(), resource_dir(), song_dir(), get_all_fonts(), get_all_songs() (+7 more)

### Community 262 - "WebUI Screenshot (Chinese)"
Cohesion: 0.67
Nodes (3): API Demo Screenshot, WebUI Screenshot (English), WebUI Screenshot (Chinese)

### Community 263 - "IG Reel Agent Architecture Plan"
Cohesion: 0.67
Nodes (3): IG Reel Agent Intent Spec (original), IG Reel Agent Architecture Plan, Python Dependency Manifest (requirements.txt)

### Community 264 - "Supervisor CLI Contract"
Cohesion: 0.67
Nodes (3): Buffer Reel Post Contract (FR-11), Supervisor CLI Contract, Telegram Bot Command Contract (FR-15)

## Knowledge Gaps
- **156 isolated node(s):** `$schema`, `plugin`, `type`, `url`, `enabled` (+151 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2456 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **250 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `VideoParams` connect `VideoParams` to `Main.py`, `pathlib`, `TestOFoxMaterialIntegration`, `flow.py`, `_render_subtitle_settings`, `TestTaskService`, `MemoryState`, `bgm_pexels.py`, `Spec: Farsi Instagram Reel Generation Agent (MoneyPrinterTurbo)`, `DailyRun`, `TestRedisTaskManager`, `TestVideoParams`, `RedisTaskManager`, `_video_params`, `test_youtube_audience.py`, `_schedule_cross_post`, `TestTaskArtifacts`, `schema.py`, `test_batch_material_allocation.py`, `test_metaso_minimax.py`, `test_webui_settings_transfer.py`, `_run_pipeline`, `muapi.py`, `cli.py`, `test_controller_video.py`, `_run_generation`, `test_webui_voice_preview.py`, `_render_application`, `.test_generate_subtitle_uses_whisper_word_timing_without_correction`, `task.py`, `_render_key_backup_settings`, `generate_video`, `test_webui_local_material_upload.py`, `storage_dir`, `TestSubtitleBackgroundSettings`, `test_webui_custom_audio_upload.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `TestConfigPersistence` connect `TestConfigPersistence` to `.test_runtime_config_lock_allows_idempotent_page_writes`, `.test_try_runtime_config_lock_returns_immediately_when_busy`, `.test_nonblocking_delete_is_applied_after_runtime_task_finishes`, `.test_load_config_accepts_repeated_utf8_bom_without_rewriting_file`, `.test_load_config_recovers_empty_config_directory`, `.test_load_config_preserves_nonempty_config_directory`, `.test_kimi_uses_current_default_model`, `.test_nonblocking_update_is_applied_after_runtime_task_finishes`, `.test_save_config_falls_back_for_bind_mounted_file`, `.test_save_config_does_not_hide_other_replace_errors`, `services/llm.py`, `.test_save_config_uses_parseable_atomic_output`, `._wait_for_deferred_flush`, `.test_update_queued_during_save_is_flushed_after_lock_release`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Why does `TestSubtitleService` connect `TestSubtitleService` to `pathlib`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `VideoParams` (e.g. with `RedisTaskManager` and `_get_video_music_prompt()`) actually correct?**
  _`VideoParams` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `TestCli` (e.g. with `MaterialInfo` and `VideoTransitionMode`) actually correct?**
  _`TestCli` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `TestTaskService` (e.g. with `MaterialInfo` and `VideoParams`) actually correct?**
  _`TestTaskService` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 20 inferred relationships involving `MaterialInfo` (e.g. with `_cached_source_info()` and `save_material_search_cache()`) actually correct?**
  _`MaterialInfo` has 20 INFERRED edges - model-reasoned connections that need verification._