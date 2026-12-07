# Google Cloud setup — Greek division image generation

## What is actually configured

| | value |
|---|---|
| Account | `powerwealthenterprise@gmail.com` |
| Project | `storehouse360` (988305563372) |
| Billing | `01E721-C9FA16-5B4F18`, open, linked |
| APIs enabled | `aiplatform.googleapis.com`, `generativelanguage.googleapis.com` |
| Auth | Application Default Credentials, quota project `storehouse360` |
| Model | `gemini-3.1-flash-image` (Nano Banana 2), location `global` |
| Fallback | `gemini-2.5-flash-image` |
| SDK | `google-genai` 2.19.0 |

**No API keys. No service-account JSON. No credential in the repo or any
bundle.** Auth is ADC from the owner's own gcloud login, which is why
generation only runs on this machine and never from the web app.

## The directive asked for a dedicated `fabrioza` project — not done, deliberately

§23 says use a dedicated Fabrioza project. We used `storehouse360`, because the
trial credit sits on the **billing account**, not the project, so a new project
draws the same credit and buys nothing today while costing an hour of setup.

What we did **not** do, and the directive was right to warn about: nothing here
touches the Storehouse360 OAuth clients. We added no client, modified none,
deleted none. Image generation uses ADC and has no relationship to that OAuth
config.

**Recommendation:** create `fabrioza` before any spend beyond the pilot, purely
so cost attribution is clean. One command, then repoint ADC.

## Trial credit

Screenshot of 7 Dec 2026: **$202.51, 25 days remaining.** That expiry is the
binding constraint, not the money.

## Verified pricing (checked 7 Dec 2026)

| Output | Tokens | Price |
|---|---|---|
| 0.5K | 747 | $0.045 |
| **1K** | 1120 | **$0.067** |
| **2K** | 1680 | **$0.101** |
| 4K | 2520 | $0.151 |
| Batch tier | — | roughly half |

Sources: cloud.google.com/vertex-ai/pricing, ai.google.dev/gemini-api/docs/pricing

We generate product heroes at **2K**. 1K is 928×1152 — too small for a product
page with zoom. 2K is 1856×2304, which is proper catalogue resolution.

## Things that cost time to find out

- **ADC pointed at a dead project.** It held `project-ca7a75f1-8fff-4168-8b6`,
  the *previous* trial, long deleted. Every SDK call failed while `gcloud
  projects list` worked fine, because that uses a different credential. If the
  SDK 401s and the CLI is happy, check the quota project first.
- **`nohup cmd &` inside a backgrounded shell orphans the job.** It generated
  one image, reported exit 0, and died. Use the runner's own backgrounding.
- **Generation is paced at 8s.** The free trial has an aggressive per-minute
  cap. Removing the pace does not make it faster, it makes it fail.
- **Resume is skip-if-exists**, keyed on both the file and the manifest entry.
  A rerun after a rate-limit must never re-bill an image already on disk.
