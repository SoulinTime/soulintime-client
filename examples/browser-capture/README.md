# Browser camera capture reference

This is an opt-in reference implementation for capturing a photo or short video through a browser, building a local evidence manifest, and submitting only the manifest SHA-256 to SoulInTime.

## Run

Serve this directory over HTTPS or localhost. Open `index.html` in a modern browser, enable the camera, and grant permission. Geolocation is optional and requested only after the user presses the location button.

## Flow

1. The browser captures a still image from the camera preview or records a video with MediaRecorder.
2. The media stays on the user's device. The browser calculates its SHA-256 locally.
3. An optional geolocation observation and capture-session context are placed in a versioned JSON manifest. Coordinates are included only after explicit user action. Browser/device context is off by default and is included only if the user opts in.
4. The manifest references the original media hash. The browser hashes the manifest locally.
5. After a second confirmation, only the manifest hash and a source label are submitted to `POST /functions/apiV1Receipts`. The original media and manifest contents are not uploaded. The request has a 15-second timeout; a timeout is treated as an unknown outcome, never as proof that no receipt was created.
6. The user downloads the original media, manifest, and receipt response separately.

The manifest is the timestamped commitment that binds the media hash to the accompanying capture metadata. A verifier can hash the retained media, compare it with `manifest.media.sha256`, hash the exact manifest bytes, and verify the resulting SoulInTime statement and OpenTimestamps proof.

## Important boundaries

- This demo does not upload media or GPS coordinates to SoulInTime.
- The client-reported capture time, browser identity, camera settings, and GPS are assertions, not trusted hardware attestations.
- The browser may be compromised; the camera feed may be synthetic; device clocks and GPS can be spoofed. The timestamp establishes that the submitted manifest bytes existed by the confirmed Bitcoin block, not that every claim inside the manifest is true.
- The photo is a canvas capture of the browser preview and may not preserve camera-original EXIF metadata. This is a deliberate, visible limitation of this simple reference.
- The API initially returns a receipt, not necessarily a confirmed Bitcoin statement. Follow the API's returned status and verify later. Never describe a pending receipt as anchored.
- The free create path is rate-limited (documented as one fresh hash per network per hour). Production usage must respect current API limits and pricing. Do not retry blindly or create duplicate receipts.
- This static reference does not implement account management, secure retention, encrypted media storage, chain-of-custody signatures, device attestation, consent management for third parties, or production legal workflows.

## Production direction

Before integrating this into the main SoulInTime website/app:

- Confirm the deployed API's CORS behavior and exact response schema for browser-origin requests.
- Add explicit user confirmation of the manifest before stamping.
- Canonicalize and version the manifest format; do not silently change v0.1 field meanings.
- Add offline verification tooling that checks both the media hash and the signed SoulInTime statement / OTS proof.
- Support private location by default, redaction, and a separate public-safe manifest.
- Add optional trusted device keys and hardware-backed attestation where supported, without making them prerequisites for basic capture.
- Add video chunking / periodic sequence commitments for long recordings, with explicit gap reporting.
- Add a privacy-preserving capture session identifier and signed event sequence if the user opts in.
- Add retention and deletion controls for any optional hosted media. Timestamped hashes cannot be deleted from Bitcoin.
- Keep the existing SoulInTime statement and OpenTimestamps protocols as the timestamp authority. This feature is a capture client, not a new timestamping system.

## Manual test checklist

- [ ] HTTPS / localhost camera permission works and denial is handled.
- [ ] Photo capture produces a downloadable original media file and stable SHA-256.
- [ ] Video recording starts, stops, and produces a downloadable WebM.
- [ ] Location is never requested until explicitly selected.
- [ ] Coordinates appear only in the local manifest and are not sent in the API request.
- [ ] Network request contains the manifest hash, not media bytes or coordinates.
- [ ] API pending, confirmed, duplicate, rate-limited, offline, and malformed responses are shown without falsely claiming confirmation.
- [ ] Downloaded media hashes to the value in the manifest.
- [ ] Re-hashing the exact downloaded manifest reproduces the request hash.
- [ ] The eventual signed statement and OTS proof verify offline.

## Offline verification

The browser demo's downloaded receipt response is not the final signed statement. After the receipt becomes anchored, retrieve the signed statement and OpenTimestamps proof for the **manifest hash** using the existing SoulInTime verification/proof endpoints. Save these alongside the exact downloaded manifest and media file.

From this directory, run:

```sh
python3 verify_capture.py soulintime-capture-manifest.json capture.jpg \
  --statement statement.json --ots proof.ots
```

Use the actual media filename (for video, for example, `capture.webm`). The script:
1. Hashes the retained media and compares it with `manifest.media.sha256`.
2. Hashes the exact manifest bytes and passes that digest to the existing `verifier/verify_statement.py`.
3. Checks the signed statement, published signing key, statement hash, and that the downloaded OTS file matches the digest committed by the signed statement.

The existing verifier prints the `ots verify` command. Run that command with the downloaded proof to check Bitcoin inclusion. The Python wrapper checks the proof-file commitment but does not itself execute `ots verify`. These checks establish integrity and timestamp inclusion, not the truth of the manifest's capture claims.

Keep the manifest byte-for-byte unchanged. Reformatting JSON, changing whitespace, or editing a field changes the manifest hash. If you need to correct metadata, create a new version and timestamp it as a new event; do not overwrite the earlier evidence.

The API's initial create response is not the signed statement. Follow the returned receipt/status, then retrieve the statement and proof only when the API reports the hash as anchored. Respect the existing API's duplicate and rate-limit behavior.

### Run local package-integrity tests

No third-party Python packages are required:

```sh
python3 -m unittest -v test_verify_capture.py
```

These tests cover valid media, changed media, changed size, unsupported manifest schema, malformed hashes, and the fact that even a whitespace change changes the exact manifest digest. They do not replace the end-to-end test using a real signed statement and confirmed OTS proof.
