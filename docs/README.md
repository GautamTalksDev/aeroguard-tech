# Documentation index

Use this index to find the guide for your task. Paths below refer to the
top-level project and its `packages` directory.

## Start and contribute

| Guide | Use it for |
| --- | --- |
| [Project README](../README.md) | Features, prerequisites, and the main startup workflow |
| [Quick start](../QUICKSTART.md) | An additional startup walkthrough |
| [Setup guide](../SETUP_GUIDE.md) | Setup details |
| [Local development](LOCAL_DEVELOPMENT.md) | Command locations and a troubleshooting sequence |
| [Contributing](../CONTRIBUTING.md) | Change preparation, validation, and review descriptions |
| [Demo scripts](../scripts/README.md) | Scripted demo setup and presentation steps |

## Understand the project

| Guide | Use it for |
| --- | --- |
| [Architecture](../ARCHITECTURE.md) | System components and their relationships |
| [Feature mapping](../FEATURE_MAPPING.md) | Feature-oriented navigation |
| [Dashboard UX specification](../SOC_DASHBOARD_UX_SPEC.md) | Dashboard interaction requirements |
| [API README](../packages/api/README.md) | Backend package overview |
| [Dashboard schemas](../packages/dashboard/src/schemas/README.md) | Frontend schema documentation |

## Configure integrations

| Guide | Use it for |
| --- | --- |
| [Dashboard environment](../packages/dashboard/ENV_SETUP.md) | Frontend environment setup |
| [MongoDB setup](../packages/api/MONGODB_SETUP.md) | Database configuration |
| [Change streams](../packages/api/CHANGE_STREAMS.md) | Database change notifications |
| [Vector search](../packages/api/VECTOR_SEARCH_SETUP.md) | Semantic search setup |
| [Triage agent](../packages/api/TRIAGE_AGENT.md) | Triage documentation |
| [Audio generation](../packages/api/AUDIO_GENERATION_SERVICE.md) | Audio service documentation |
| [Solana demo](../packages/solana-demo/README.md) | Blockchain demo package |

## Test and troubleshoot

| Guide | Use it for |
| --- | --- |
| [API testing](../packages/api/TESTING.md) | End-to-end prerequisites, commands, and failure diagnosis |
| [API troubleshooting](../packages/api/TROUBLESHOOTING.md) | Backend troubleshooting |
| [Dashboard API verification](../packages/dashboard/API_VERIFICATION.md) | Frontend/backend connection checks |
| [Dataset testing](../DATASET_TEST_GUIDE.md) | Dataset-focused testing instructions |

The running API also exposes interactive documentation at
<http://127.0.0.1:8000/docs>. Start the API before opening that address.

## Read historical notes in context

The repository includes implementation plans, checklists, status reports, and
fix summaries. These describe work at a particular point in time. Check the
current source and package scripts before treating a past completion report or
sample test output as evidence about your checkout.
