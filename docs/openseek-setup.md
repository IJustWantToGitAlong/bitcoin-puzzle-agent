# OpenSeek setup for bitcoin-puzzle-agent

This guide adds an optional local coding-agent workflow and a separate evaluation path for BAAI's OpenSeek Small model. It does not change the existing puzzle-monitoring or quantum-hardware workflows.

## Important separation

- **OpenSeek coding agent**: a terminal tool that can inspect and edit this repository. The upstream project is MIT-licensed and requires Bun >= 1.3. It does not include free model inference; it uses a provider you configure.
- **BAAI OpenSeek-Small-v1-SFT**: a separate model to evaluate in a hosted notebook or compatible local inference server. Do not assume it can be plugged directly into the coding agent until an OpenAI-compatible serving path is verified.
- **Cost policy**: no paid API keys, hosted inference, cloud compute upgrades, or QPU submissions. No automatic paid fallback.

## 1. Install the coding agent on Windows

The upstream agent supports Windows through WSL2.

In Windows PowerShell (administrator), if WSL2 is not already installed:

```powershell
wsl --install -d Ubuntu
```

Restart if Windows asks, then open Ubuntu.

In the Ubuntu terminal:

```bash
curl -fsSL https://bun.sh/install | bash
source ~/.bashrc
bun --version
```

Confirm Bun is version 1.3.0 or newer, then install the agent:

```bash
npm install -g openseek
openseek --help
openseek doctor
```

The upstream project currently documents `openseek setup` for provider configuration. Do not enter a paid provider key. If no suitable free/local provider is configured, stop after installation; the agent can be installed without authorizing paid inference.

Start the agent from the repository directory:

```bash
cd ~/bitcoin-puzzle-agent
openseek
```

Use **Plan** mode first. Keep write/shell approvals enabled. Do not use YOLO mode on the research repository.

Upstream source and instructions:
- https://github.com/LichAmnesia/openseek
- https://openseek.dev/

## 2. Evaluate the BAAI model separately

Use the companion notebook `notebooks/openseek_small_research_eval.ipynb` (or the downloaded copy supplied with this setup) in Kaggle or Colab.

Model under evaluation: `BAAI/OpenSeek-Small-v1-SFT`.

Before loading:
1. Visit https://huggingface.co/BAAI/OpenSeek-Small-v1-SFT and accept any repository access conditions.
2. Review the model repository's Python files before enabling Transformers' `trust_remote_code=True`.
3. Check the model's license. The model card identifies OpenMDW-1.0, while Hugging Face metadata may display a different license label. The model files should not be redistributed as part of this repository.
4. Use notebook secrets for any Hugging Face token. Never commit tokens or paste them into chat.

The model card reports GSM8K Pass@1 of 20.698% for the SFT variant. This is a reason to test it cautiously, not evidence that it is a strong cryptography or coding agent. Evaluation prompts use small, public, independently checkable examples only.

License reference: https://openmdw.ai/license/1-0/

## 3. Research and safety boundaries

Allowed:
- Public test vectors and small arithmetic/modular-arithmetic examples.
- Toy elliptic-curve and toy discrete-log demonstrations.
- Reproducible CPU/GPU benchmarks that measure ordinary computation.
- Quantum circuit simulation and approved, verified zero-cost hardware experiments.
- Model evaluation with human/independent verification.

Not part of this workflow:
- Enumerating or scanning Bitcoin private keys.
- Attempting to derive Puzzle #71's private key.
- Signing transactions or handling wallet secrets.
- Treating model-generated claims as verified results.
- Paid compute, API usage, QPU jobs, or paid fallbacks without explicit approval.

## 4. First task for the agent

In Plan mode, ask it to:
1. Read the README and existing research/quantum-provider documentation.
2. Propose a non-destructive review of the benchmark notebook and project test structure.
3. Identify tests and dependencies needed for reproducible toy-cryptography and quantum-simulation experiments.
4. Make no edits, network submissions, key searches, or spending actions until the plan is reviewed.
