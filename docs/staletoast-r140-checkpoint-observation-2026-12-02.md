# R-140 OpenMontage checkpoint observation

On December 2, 2026, GitHub resolved both calesthio/openmontage and OpenMontageInc/OpenMontage to repository ID 1195360525. R-140 retains its original assessment. This observation covers revision `2e003e65fa99a0f329478a2c1cdcf26bc481933a`.

The checkpoint writer rejects a completed proposal unless its approval field records `approved` or `approved_with_changes`. [Checkpoint writer, lines 145 to 157](https://github.com/OpenMontageInc/OpenMontage/blob/2e003e65fa99a0f329478a2c1cdcf26bc481933a/lib/checkpoint.py#L145-L157)

The prerequisite test creates a predecessor awaiting human approval, changes its stored status to completed with `human_approved` set to false, then expects the next completion attempt to raise a validation error. This checks the distinction between recorded completion and recorded approval. [Prerequisite test](https://github.com/OpenMontageInc/OpenMontage/blob/2e003e65fa99a0f329478a2c1cdcf26bc481933a/tests/lib/test_checkpoint_prerequisites.py)

The source was inspected without execution. Who can write the approval field, whether every render passes through this check, maintenance status and editing outcomes remain unverified. A synthetic check could vary only the approval field and compare which proposal completions persist. The root license contains GNU AGPL v3. Media and bundled components require separate rights checks. [Root license](https://github.com/OpenMontageInc/OpenMontage/blob/2e003e65fa99a0f329478a2c1cdcf26bc481933a/LICENSE)
