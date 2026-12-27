# X add-on changelog

## 0.1.1 — 2026-12-28

- Fixed: reading a profile failed although X had delivered it. Profiles include
  their follower and post counts again.
- Fixed: a preview that the AI app had reformatted was shown, but its approval was
  rejected. Code blocks, line breaks and the complete tool result now work.
- If X refuses a post, the message says so and names the reason. The approval stays
  valid until it expires. Only an unclear outcome asks you to check your timeline.
- The bearer token is now required, so the install form asks for it. Incomplete or
  invalid settings are refused when you save them, with the reason.
- If you already publish: download the approval page again and open it in the same
  browser. If it shows a different public key there, copy it to the settings.

## 0.1.0 — 2026-12-13

- Read X profiles and posts with links to the originals. Search recent posts or
  explicitly select the full archive.
- Review standalone text posts offline and approve them once for the connected
  account. Publishing is optional. Replies and profile changes are unavailable.
