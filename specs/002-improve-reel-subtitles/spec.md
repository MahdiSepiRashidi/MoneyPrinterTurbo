# Feature Specification: Improve Reel Subtitles for Instagram

**Feature Branch**: `002-improve-reel-subtitles`

**Created**: 2026-10-16

**Status**: Draft

**Input**: The subtitles in Instagram Reels are currently too small and get hidden behind Instagram's UI elements (caption, music info, like/comment/share buttons, profile) at the bottom of the screen. Users want subtitles that are more beautiful, Instagram-like, and readable.

## Clarifications

### Session 2026-10-16

- Q: Should the fixed Instagram subtitle style apply to every generated video (all aspect ratios) or only to 9:16 portrait reels? → A: Only to 9:16 portrait reels; other aspect ratios (16:9 landscape, 1:1 square) are out of scope and keep their existing configurable defaults. (FR-004)

- Q: Where on the vertical axis should the 9:16 reel subtitle block sit so it avoids Instagram's bottom UI and top row? → A: ≈67% down the frame (≈33% up from the bottom), just above the bottom-UI bar. (FR-001, SC-001)

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Content creator generates a Reel with readable subtitles (Priority: P1)

A content creator uses MoneyPrinterTurbo to generate an Instagram Reel. The generated video has subtitles that are clearly visible, properly positioned in the Instagram safe zone (not overlapping with Instagram's bottom UI), and styled to match Instagram's aesthetic.

**Why this priority**: Readable subtitles are essential for Reel engagement. If subtitles are hidden behind Instagram's UI or too small to read, viewers miss the content.

**Independent Test**: Generate a Reel with subtitles enabled; verify the output video has subtitles positioned in the upper safe zone, with sufficient font size and contrast for readability on mobile screens.

**Acceptance Scenarios**:

1. **Given** subtitle generation is enabled, **When** a 9:16 Reel is generated, **Then** the subtitle block is centered at ≈67% down the frame (≈33% up from the bottom), just above Instagram's bottom-UI bar.
2. **Given** a Reel with subtitles, **When** viewed on a mobile device, **Then** subtitle text is legible without zooming (minimum effective font size for 1080x1920 output).
3. **Given** subtitle background is enabled, **When** subtitles render, **Then** the background provides sufficient contrast against varying video content without obscuring too much of the video.

---

### User Story 2 — Every Reel uses one fixed Instagram-style subtitle look (Priority: P2)

A creator generates many Reels over time. Each Reel's subtitles automatically use one fixed, Instagram-like style: a larger readable font, safe-zone position, white text on a semi-transparent black background with rounded corners, and a subtle entrance animation. No per-video configuration is required — the style is a built-in system default applied to every video.

**Why this priority**: A consistent visual style across all Reels builds recognition and saves creators from repeating the same setup. The style is fixed in the system, not a user-facing customization option.

**Independent Test**: Generate multiple Reels without changing subtitle settings; verify every output has the identical Instagram-style subtitle look.

**Acceptance Scenarios**:

1. **Given** a Reel generated with the default subtitle settings, **When** subtitles render, **Then** they use the fixed Instagram style: safe-zone position, white text on a semi-transparent black rounded background, and a larger readable font size — no user configuration needed.
2. **Given** two Reels generated in separate runs with no subtitle configuration changes, **When** both are reviewed, **Then** their subtitles are visually identical in style.
3. **Given** the fixed subtitle style, **When** each subtitle segment appears, **Then** it animates in with a subtle entrance effect, consistent across all videos.

---

### User Story 3 — Subtitles remain readable across diverse video content (Priority: P2)

Video backgrounds vary from light to dark, busy to simple. Subtitles must remain readable regardless of the underlying footage.

**Why this priority**: Stock footage backgrounds are unpredictable. The fixed style must stay legible on every kind of background.

**Independent Test**: Generate Reels with various background types (light, dark, high-contrast, busy); verify subtitle readability in all cases.

**Acceptance Scenarios**:

1. **Given** any video background, **When** subtitles render, **Then** white text on the semi-transparent black background is clearly readable — the fixed style applies identically regardless of the footage underneath.
2. **Given** a busy or high-contrast video background, **When** subtitles render, **Then** the semi-transparent black background provides a consistent readable surface so the white text stays legible.
3. **Given** a light or a dark video background, **When** subtitles render, **Then** the subtitle appearance is unchanged: white text on a semi-transparent black rounded background in every case.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: For 9:16 portrait reels, the subtitle block MUST be centered at ≈67% down the frame (≈33% up from the bottom edge), keeping it clear of Instagram's bottom UI elements (caption, music, engagement buttons) and top row (profile/username).

- **FR-002**: System MUST use a default font size large enough for comfortable mobile reading on 1080x1920 output — increased from the current 60 to a minimum of 80px, accounting for stroke and background padding.

- **FR-003**: System MUST fix the subtitle text color to white (#FFFFFF) and the background to a semi-transparent black (#000000 at ~55-60% opacity) with rounded corners. This gives a dark but slightly see-through background that keeps the video visible underneath while guaranteeing readable contrast. The white-on-dark-black combination is fixed and not user-configurable for this feature.

- **FR-004**: System MUST apply the fixed Instagram subtitle style (safe-zone position + white text on a semi-transparent black rounded background + larger font size + pop-spring entrance animation) to every **9:16 portrait** reel, unconditionally. For 9:16 reels the style is enforced regardless of user configuration; subtitle styling parameters from config.toml or task request overrides MUST be ignored. **Other aspect ratios (16:9 landscape, 1:1 square) are out of scope for this feature and keep their existing configurable defaults.**

- **FR-005**: System MUST use a subtle entrance animation (pop-spring style, ~180ms) for each subtitle segment by default, providing a consistent Instagram-like appearance effect across all videos. The animation MUST be enabled automatically without requiring a separate user toggle.

- **FR-006**: Because the subtitle style is fixed to white text on a semi-transparent black background, contrast is guaranteed by construction; no color-contrast validation or user auto-adjustment is required.

- **FR-007**: System MUST support word-by-word subtitle display mode (already exists) with the fixed Instagram styling applied consistently.

- **FR-008**: System MUST ensure subtitle background width adapts to text content (tight to text for the rounded style) without excessive padding that wastes screen space.

### Key Entities

- **VideoParams**: Extended with fixed Instagram-style defaults applied to **9:16 portrait reels**: `subtitle_position` (fixed ≈67% down the frame), `text_fore_color` (#FFFFFF), `text_background_color` (#000000 at ~55-60% opacity, semi-transparent), `rounded_subtitle_background` (true), `subtitle_animation` (pop_spring), and `font_size` increased to 80. These values are authoritative for 9:16 reels and cannot be overridden by user configuration; **for other aspect ratios the subtitle fields remain user-configurable as before.**

- **SubtitleRequest**: Mirrors VideoParams subtitle settings for standalone subtitle generation; the same fixed style defaults apply.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of generated 9:16 Reels with subtitles enabled have the subtitle block centered at ≈67% down the frame, staying clear of Instagram's bottom-UI zone (bottom ~25% of the frame).

- **SC-002**: Subtitle text is readable on mobile devices (tested at 1080x1920) without requiring zoom — default font size is 80px, well above the 48px minimum character height threshold.

- **SC-003**: Subtitle background is semi-transparent black (#000000, ~55-60% opacity) with rounded corners and subtitle text is white (#FFFFFF) on every generated Reel by default.

- **SC-004**: Entrance animation completes within 180ms per subtitle segment without visual artifacts (black frames, clipping), and is applied consistently to every generated Reel by default.

- **SC-005**: The fixed white-on-black style guarantees legible contrast on every generated Reel by construction.

---

## Assumptions

- For 9:16 Reels, the subtitle block sits at ≈67% down the frame (≈33% up from the bottom), keeping clear of Instagram's bottom-UI zone (~bottom 25%).
- Current default font size of 60 is too small for comfortable mobile reading; fixed to 80 for the Instagram subtitle style.
- White text (#FFFFFF) on a semi-transparent black rounded background (#000000, ~55-60% opacity) is the fixed Instagram aesthetic for subtitles.
- Pop-spring animation duration of 180ms matches Instagram's native subtitle animation feel.
- Vazirmatn/MicrosoftYaHeiBold fonts in resource/fonts/ support the required glyphs for target languages.
- No changes to the video encoding pipeline (FFmpeg, MoviePy) are needed — only parameter defaults and rendering logic.
- The fixed Instagram subtitle style is authoritative for **9:16 portrait reels** and cannot be overridden by user configuration; **other aspect ratios (16:9, 1:1) are out of scope and keep their existing configurable defaults.**
