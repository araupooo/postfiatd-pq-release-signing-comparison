# Release-signing interface inventory (pinned postfiatd)

Pinned commit: `0085a1ff885d6a446369cf73a4430f75af22be55` (`postfiatd_head` in `outputs/inventory.log`,
verified by `scripts/inventory.py` via git). Term hits:
ml_dsa 0, slh_dsa 0, artifact_signing 0, checksum_manifest 0,
auto_update 0, rollback 6, docker_push 15, ed25519 737,
secp256k1 12746. Verdicts: `pq_release_signing_present: NO`,
`artifact_signing_present: NO`, `checksum_manifest_present: NO`,
`auto_update_present: NO`, `INVENTORY: OK`.

Key-type anchor: `include/xrpl/protocol/KeyType.h:28`
`enum class KeyType {` with only `secp256k1 = 0` (:29) and
`ed25519 = 1` (:30). No PQ key type, no artifact-signing or
checksum-manifest machinery exists in the pinned tree; the drill in
this pack is a candidate design, not existing behavior.

## Anchors (first exact hit per label, from outputs/inventory.log)

| Label | Location |
|---|---|
| version_source | `src/libxrpl/protocol/BuildInfo.cpp:39: char const* const versionString = "1.0.9"` |
| key_type_enum | `include/xrpl/protocol/KeyType.h:28: enum class KeyType {` |
| docker_login | `.github/workflows/build.yml:81: uses: docker/login-action@v3` |
| docker_build_push | `.github/workflows/build.yml:87: uses: docker/build-push-action@v5` |
| docker_push_true | `.github/workflows/build.yml:92: push: true` |
| existing_tag_check | `.github/workflows/build.yml:56: - name: Check for existing versioned tag` |
| github_release_create | `.github/workflows/testnet-build.yml:70: gh release create "$TAG" --repo "$GITHUB_REPOSITORY" --target "$GITHUB_SHA" \` |
| release_rollback_doc | `docs/RELEASE.md:79: ## Rollback` |
| release_overwrite_doc | `docs/RELEASE.md:53: ## Overwrite Protection` |
| update_version_input | `.github/workflows/update.yml:26: description: 'Image version to deploy (e.g., 1.0.0). Mutually exclusive with image_tag.'` |
| update_compose_pull | `.github/workflows/update.yml:98: docker compose pull` |
| deploy_rolling_image | `.github/workflows/deploy.yml:159: image: agtipft/postfiatd:${NETWORK:-devnet}-light-latest` |
| vl_master_key | `scripts/generate_vl.py:12: - Master key (Ed25519): identifies the publisher in node configs` |
| vl_ephemeral_key | `scripts/generate_vl.py:13: - Ephemeral signing key (secp256k1): signs the VL blob` |
| exclusion_ed25519 | `scripts/sign_exclusion_list.py:59: def sign_message_ed25519(message: str, secret_key_hex: str) -> str:` |
| dockerfile_base | `Dockerfile:17: FROM ubuntu:24.04 AS builder` |
