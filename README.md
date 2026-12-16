[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000541-blue)](https://doi.org/10.82901/nemar.nm000541)

# Hierarchical and Context-Dependent Encoding of Actions in Human Posterior Parietal and Motor Cortex

Two tetraplegic participants of a BCI clinical study (JJ: two 96-channel Utah arrays, MC and PPC/SPL; RD: four 64-channel arrays, MCM, MCL,
SPL, SMG), Main Experiment, two task formats: `task-intention` (instructed actions) and `task-observation` (observed actions); 12 conditions
(hand x action x direction). 2.80 h of epoched LFP at 1 kHz.

- Data: the release `lfp_concatenated` (trials x 3.5 s; the first 500 ms of each trial are baseline) written as BrainVision float32 with the
  trials back-to-back (`trial_index`, condition and `baseline_end` rows in events.tsv). The authors concatenated sessions; session boundaries
  are not in the release. Amplitude unit is not stated (units n/a; values as released).
- Channels are named `<array><electrode>` from the release `elecMaps`; channel type SEEG (penetrating micro-electrode arrays), group = array.
  For JJ, `elecMaps` gives MC as channels 1-96 and PPC as 129-224 of a 256-channel numbering, while the LFP holds 192 columns:
  columns 1-96 are MC001-MC096 and columns 97-192 are PPC001-PPC096 (since 1.0.1; 1.0.0 named them ch097-ch128 and PPC001-PPC064).
- Not converted: spike data (100 ms bins, net-normalised to baseline, Trials x Bins x Units) and eye tracking; the Dissociation Experiments
  (spikes only); code. No electrode coordinates, age or sex are released.
- Licence CC0-1.0 (CaltechDATA record).

## What the numbers are (updated 19 Oct 2026)

Units stay `n/a`. The values are the release's `lfp_concatenated` arrays copied unchanged (processed Utah-array LFP, 1 kHz). The
CaltechDATA record, its code README and the article (Bougou et al.; Blackrock NeuroPort, LFP at 1 kHz) do not state their unit.
They are continuous floats, neither integers nor multiples of 0.25, so they are not Blackrock A/D counts as stored, and
quantisation cannot tell their scale. Measured on 18 Oct 2026: robust SD per trial JJ 25-56 (some observation blocks 140-165),
RD 100-152; sample-to-sample noise 22-29. Read as µV these magnitudes are plausible for Utah-array LFP (as 0.25 µV counts they
would be 6-40 µV, low for LFP), but that is an inference, not a statement of the release, and a single scale across the
concatenated sessions is not documented. MNE (`mne_bids.read_raw_bids`, `mne.io.read_raw_brainvision`) reads channels whose unit is `n/a` with scale 1 and labels them volts: `raw.get_data()` returns the stored numbers unchanged, but plots, scalings and any µV conversion treat them as volts (a stored 20 is shown as 20 V = 2e7 µV). Factor: stored number = MNE value x 1 (not x 1e6). If you assume µV, multiply the MNE values by 1e-6 to obtain volts.

## Ethics

From the article (Methods, Participants): Bougou V, Gamez J, Rosario ER, Liu C, Pejsa K, Bari A, Andersen RA (2026). Hierarchical and context-dependent encoding of actions in human posterior parietal and motor cortex. Cell 189(17): 5304-5317.e7, doi:10.1016/j.cell.2026.07.032 (PMC13626129):

> Participants JJ and RD are right-handed males (ages 55 and 40) enrolled in a brain–machine interface (BMI) clinical trial (clinicaltrials.gov identifier: NCT01958086), approved by the institutional review boards of Caltech, Casa Colina Hospital, and UCLA.

`EthicsApprovals` in dataset_description.json gives the board and protocol number as printed there.


## Citation and contact

Bougou V, Gamez J, Rosario ER, Liu C, Pejsa K, Bari A, Andersen RA. "Hierarchical and Context-Dependent Encoding of Actions in Human Posterior Parietal and Motor Cortex". CaltechDATA (https://doi.org/10.22002/6bhj2-vy860, https://data.caltech.edu/records/6bhj2-vy860); Cell (2026), https://doi.org/10.1016/j.cell.2026.07.032. This deposit is a converted from upstream recordings BIDS conversion of the Utah-array LFP release.

## Licence and ethics status (2026-12-02)

- Licence recorded for this deposit: CC0-1.0 (matching the CC0-1.0 public-domain dedication explicitly declared on CaltechDATA record 10.22002/6bhj2-vy860).
- Ethics approvals recorded in dataset_description.json: Institutional Review Boards of Caltech, Casa Colina Hospital, and UCLA (ClinicalTrials.gov identifier: NCT01958086). Quoted from Bougou et al. (2026), Cell, doi:10.1016/j.cell.2026.07.032, STAR Methods (Experimental model and study participant details): "Participants JJ and RD are right-handed males (ages 55 and 40) enrolled in a brain-machine interface (BMI) clinical trial (clinicaltrials.gov identifier: NCT01958086), approved by the institutional review boards of Caltech, Casa Colina Hospital, and UCLA.".

## At a glance

- 2 participant(s); task(s): intention, observation (conversion is converted from upstream recordings; details in Conversion below).
