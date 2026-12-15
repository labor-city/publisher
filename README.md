# Labor City Publisher

[![Labor City](https://raw.githubusercontent.com/labor-city/.github/main/profile/assets/labor-city.svg)](https://labor.city/)

**Your game. Your vision. Our city.**

The public submission repository for [The Independents](https://labor.city/independents/), a curated showcase of published independent games. Free listing, no exclusivity, no external-sales commission in Genesis. Game IP remains with the creator.

## Status

Bootstrap in review. Submissions are not open until the maintainer confirms the validation workflow, required review settings and catalog delivery are ready.

## Prepare your application

Read [CONTRIBUTING.md](CONTRIBUTING.md), [publishing policy](PUBLISHING_POLICY.md), [content guidelines](CONTENT_GUIDELINES.md) and [schema](schemas/game.schema.json). Use the [AI submission prompt](prompts/submit-game.md) or prepare the same data manually.

One game per draft PR. Fork this public repository, create a branch, add only your game manifest and authorized raster images, validate locally, and open a draft PR. You need authenticated GitHub access and permission to fork, push and open PRs. Never include source code, binaries or secrets.

`python3 scripts/validate_catalog.py`

The maintainer tests the game, verifies rights and store links, and approves or rejects the listing. Merge does not automatically publish until City integration is enabled. No commercial publishing contract is implied.

[Website](https://labor.city/) · [Publisher portal](https://labor.city/publisher/) · [Organization](https://github.com/labor-city)
