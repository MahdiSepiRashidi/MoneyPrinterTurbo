# Contracts: Buffer Reel Post (FR-11)

**Client**: `supervisor/buffer.py::BufferClient(api_key, base_url, organization_id, proxies)`
wraps the Buffer GraphQL API (`https://api.buffer.com`), auth
`Authorization: Bearer <buffer_api_key>`. `[proxy]` honored (R-7).

## Config keys (`[supervisor]`)

| Key | Notes |
|-----|-------|
| `buffer_api_key` | Single posting credential; rotate via `refresh-key` |
| `buffer_base_url` | `https://api.buffer.com` |
| `buffer_organization_id` | Empty = auto-resolve via `organizations()` |
| `buffer_channel_id` | Instagram channel id; empty = first "instagram" channel via `channels(input:{organizationId})` |
| `buffer_reel_type` | `reel` (metadata.instagram.type: post\|story\|reel) |
| `buffer_media_host` | `cloudinary` (default) or `r2` — public URL provider |

## Post flow

1. `organizations()` → resolve org id.
2. `find_channel("instagram", preferred_id=buffer_channel_id)` → channel id
   (Buffer ids are custom scalars — inline as string literals).
3. `media_host.py` (R-9) → public, non-expiring MP4 URL.
4. `create_post(channel_id, caption, video_url, reel_type, publish_now=True)`:
   ```
   createPost(input: {
     text: caption + "\n" + inline-hashtags,
     channelId,
     schedulingType: automatic,
     mode: shareNow,
     needsApproval: false,
     saveToDraft: false,
     assets: [{ video: { url, metadata: { thumbnailOffset: 2000 } } }],
     metadata: { instagram: { type: reel, shouldShareToFeed: false, isAiGenerated: true } }
   })
   ```
   Hashtags travel **inline** in the caption (Buffer has no separate hashtag field).
5. `find_post(id)` until `status: "sent"` → picked card `status: used`.
   `status: "error"` or GraphQL `errors[]` → `post_status: failed` + Telegram alert.

## Failure & fallback

- Retries with backoff (30 s / 120 s / 600 s, FR-13).
- Auth 401/403 → `refresh-key` (R-6).
- All retries exhausted → FR-12 manual fallback (video + caption to Telegram).
