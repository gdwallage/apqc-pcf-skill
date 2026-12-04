# apqc-pcf

For any APQC, PCF, process classification, process taxonomy, L1/L2/L3, process landscape, register, SIPOC or process maturity task, read `SKILL.md` in this folder and follow it. It sets the rules; `README.md` is the human guide.

Essentials:
- Run `python3 scripts/pcf.py info` first. It must list 21 frameworks; if not, stop and report.
- Every number, ID and name must come from `scripts/pcf.py` output, never from memory. If you cannot run a shell, say so and ask the user to run the command or supply the dataset file.
- Settle which framework applies before classifying (`scripts/pcf.py choose`).
- Keep APQC's attribution on any deliverable that reproduces PCF content. Never invent APQC 5-digit IDs.
- Write outputs to the folder the user names, or `./outputs/`. Set `PCF_CUSTOM_DIR` if the working directory is read-only or changes between runs.
