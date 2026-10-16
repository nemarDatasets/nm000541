"""src-aggregators-1 (CaltechDATA 6bhj2-vy860, CC0-1.0; Bougou et al., Cell 2026, 'Hierarchical and Context-Dependent Encoding of Actions in
Human Posterior Parietal and Motor Cortex') -> BIDS-iEEG (LFP part).
Release data_and_code.zip: Data/<P>/MAIN EXPERIMENT/<INTENTION|OBSERVATION>/LFP/lfp_concatenated.mat (v7.3; MATLAB Channels x Time x Trials,
h5 (trials, time, channels); Fs 1000 Hz; first 500 ms of each trial = baseline), labels.mat (condition name per trial), labels_names.mat,
elecMaps.mat (per array: channel indices + array name). Spikes (100 ms bins, net-normalised) and eye tracking are not converted.
Participants JJ (2 x 96-ch Utah arrays) and RD (4 x 64-ch) keep the codes used in the release/article.
Usage: python c1014s7_conv_agg1.py <record dir> <bids root>"""
import io, json, os, re, shutil, sys, zipfile
import numpy as np, h5py, scipy.io as sio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1014s7_common import wtsv, wjson, finalize_common, copy_code7, GEN, CH_COLS
from b3w3_common import write_vhdr

REC, OUT = sys.argv[1], sys.argv[2]
ZP = os.path.join(REC, "files", "data_and_code.zip")
TMP = os.path.join(os.path.dirname(OUT.rstrip("/").replace(".tmp", "")), "tmp_extract")
os.makedirs(TMP, exist_ok=True)
z = zipfile.ZipFile(ZP)
report = []


def lm(name):
    return sio.loadmat(io.BytesIO(z.read(name)), squeeze_me=True)


for P in ("JJ", "RD"):
    for task in ("INTENTION", "OBSERVATION"):
        base_in = f"Data/{P}/MAIN EXPERIMENT/{task}/LFP/"
        if base_in + "lfp_concatenated.mat" not in z.namelist():
            continue
        labels = [str(x) for x in np.atleast_1d(lm(base_in + "labels.mat")["labels"])]
        lnames = [str(x) for x in np.atleast_1d(lm(base_in + "labels_names.mat")["labels_names"])]
        labels = [lnames[int(float(l)) - 1] if re.match(r"^\d+(\.0)?$", l) else l for l in labels]
        em = lm(base_in + "elecMaps.mat")["elecMaps"]
        em = np.atleast_2d(np.asarray(em, dtype=object))
        arrays = []
        # elecMaps: pairs (channel indices, array name); find the orientation in which each pair holds one string and one index vector
        isstr = np.vectorize(lambda v: isinstance(v, str))(em)
        rows_ = em if all(isstr[i].sum() == 1 for i in range(em.shape[0])) else em.T
        for r_ in rows_:
            nm = [v for v in r_ if isinstance(v, str)][0]; idx = [v for v in r_ if not isinstance(v, str)][0]
            arrays.append((str(nm), [int(i) for i in np.atleast_1d(idx).ravel()]))
        tmpf = os.path.join(TMP, f"{P}_{task}.mat")
        with z.open(base_in + "lfp_concatenated.mat") as src, open(tmpf, "wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 24)
        f = h5py.File(tmpf, "r"); ds = f["lfp_concatenated"]
        ntr, nt, nch = ds.shape
        assert ntr == len(labels), (ds.shape, len(labels))
        chan_arr = {}
        if max(max(ix) for _, ix in arrays) > nch and sum(len(ix) for _, ix in arrays) == nch:
            # julien-fixes-1016: elecMaps indices are in a wider amplifier numbering (JJ: PPC = 129-224 of 256 while the LFP
            # holds 192 columns); the LFP columns are the arrays' channels in elecMaps order, so renumber them 1..nch.
            _c = 0; _arr2 = []
            for nm, idx in sorted(arrays, key=lambda a: min(a[1])):
                _arr2.append((nm, list(range(_c + 1, _c + len(idx) + 1)))); _c += len(idx)
            arrays = _arr2
        for nm, idx in arrays:
            for k, c in enumerate(idx):
                chan_arr[c] = (nm, k + 1)
        names = [f"{chan_arr[c + 1][0]}{chan_arr[c + 1][1]:03d}" if (c + 1) in chan_arr else f"ch{c + 1:03d}" for c in range(nch)]
        sub = f"sub-{P}"; tl = task.lower(); D = os.path.join(OUT, sub, "ieeg"); os.makedirs(D, exist_ok=True)
        stem = f"{sub}_task-{tl}_run-01"; bp = os.path.join(D, stem + "_ieeg")
        fs = 1000.0
        maxerr = 0.0
        with open(bp + ".eeg", "wb") as fo:
            for i in range(ntr):
                x = np.asarray(ds[i], dtype=np.float64)  # (time, channels)
                x32 = x.astype("<f4")
                fin = np.isfinite(x)
                if fin.any():
                    maxerr = max(maxerr, float(np.max(np.abs(x32[fin].astype(np.float64) - x[fin]))))
                fo.write(np.ascontiguousarray(x32).tobytes())
        marks = [("New Segment", f"trial {i + 1}", i * nt, 1) for i in range(1, ntr)]
        write_vhdr(bp, nch, fs, names, ["n/a"] * nch, comment=f"c1014s7_conv_agg1.py: {base_in}lfp_concatenated.mat trials back-to-back, float32, unit not stated",
                   markers=marks)
        crow = [[n, "SEEG", "n/a", "n/a", "n/a", fs, "n/a", (chan_arr.get(c + 1, ("n/a",))[0]), "good", "n/a",
                 f"Utah array {chan_arr[c + 1][0]} electrode {chan_arr[c + 1][1]} (release elecMaps); LFP channel {c + 1}" if (c + 1) in chan_arr else f"LFP channel {c + 1} (not in elecMaps)"]
                for c, n in enumerate(names)]
        wtsv(os.path.join(D, stem + "_channels.tsv"), CH_COLS, crow)
        ev = []
        for i, lab in enumerate(labels):
            parts = lab.split("_")
            ev.append([round(i * nt / fs, 6), round(nt / fs, 6), i * nt, i + 1, lab,
                       {"lh": "left", "rh": "right"}.get(parts[0], "n/a") if len(parts) == 3 else "n/a",
                       {"rot": "rotate"}.get(parts[1], parts[1]) if len(parts) == 3 else "n/a", parts[2] if len(parts) == 3 else "n/a"])
            ev.append([round((i * nt + 500) / fs, 6), 0.0, i * nt + 500, i + 1, "baseline_end", "n/a", "n/a", "n/a"])
        wtsv(os.path.join(D, stem + "_events.tsv"), ["onset", "duration", "sample", "trial_index", "trial_type", "hand", "action", "direction"], ev)
        wjson(os.path.join(D, stem + "_events.json"), {
            "trial_type": {"Description": "condition label of the epoch (release labels.mat: <hand>_<action>_<direction>); 'baseline_end' marks 500 ms into the epoch (release: first 500 ms of each trial are baseline)"},
            "sample": {"Description": "first sample of the epoch in this file (epochs written back-to-back)"},
            "trial_index": {"Description": "epoch number in the release (lfp_concatenated trial order; sessions concatenated by the authors)"},
            "hand": {"Description": "lh/rh"}, "action": {"Description": "lift, slide or rotate"}, "direction": {"Description": "left or right"}})
        wjson(bp + ".json", {
            "TaskName": tl,
            "TaskDescription": ("Instructed (intended) actions" if tl == "intention" else "Observed actions") + ": 2 hands x 3 actions (lift, slide, rotate) x 2 directions (12 conditions); tetraplegic BCI participant with Utah arrays in motor and posterior parietal cortex (Bougou et al., Cell 2026).",
            "Instructions": "n/a", "SamplingFrequency": fs, "PowerLineFrequency": "n/a", "SoftwareFilters": "n/a", "HardwareFilters": "n/a",
            "iEEGReference": "n/a (not stated in the release)",
            "iEEGPlacementScheme": "Utah micro-electrode arrays: " + ", ".join(f"{nm} ({len(ix)} ch)" for nm, ix in arrays) + " (release elecMaps)",
            "ElectricalStimulation": False, "RecordingType": "epoched", "EpochLength": nt / fs, "RecordingDuration": round(ntr * nt / fs, 3),
            "SEEGChannelCount": nch, "ECOGChannelCount": 0, "Manufacturer": "Blackrock Microsystems (Utah arrays)"})
        import mne
        rr = mne.io.read_raw_brainvision(bp + ".vhdr", preload=False, verbose="error")
        A = rr.get_data(start=0, stop=nt); B = np.asarray(ds[0], dtype=np.float64).T
        fct = np.median(A[np.abs(B) > 0] / B[np.abs(B) > 0])
        ok = bool(rr.n_times == ntr * nt and np.allclose(A, fct * B, rtol=1e-5, atol=1e-9))
        f.close(); os.remove(tmpf)
        wtsv(os.path.join(OUT, sub, f"{sub}_scans.tsv") + f".{tl}", ["filename", "acq_time"], [[f"ieeg/{stem}_ieeg.vhdr", "n/a"]])
        report.append({"sub": sub, "task": tl, "n_trials": ntr, "n_samples_per_trial": nt, "n_channels": nch, "arrays": [(a, len(i)) for a, i in arrays],
                       "float32_max_abs_err": maxerr, "roundtrip_ok": ok, "duration_s": ntr * nt / fs})
        print(stem, json.dumps(report[-1]), flush=True)
os.rmdir(TMP)
subs = sorted(set(r["sub"] for r in report))
for sub in subs:
    rows = []
    for fn in sorted(os.listdir(os.path.join(OUT, sub))):
        if fn.startswith(f"{sub}_scans.tsv."):
            rows += [ln.split("\t") for ln in open(os.path.join(OUT, sub, fn)).read().splitlines()[1:]]
            os.remove(os.path.join(OUT, sub, fn))
    wtsv(os.path.join(OUT, sub, f"{sub}_scans.tsv"), ["filename", "acq_time"], rows)
    D = os.path.join(OUT, sub, "ieeg"); nm = []
    for ch in sorted(f_ for f_ in os.listdir(D) if f_.endswith("_channels.tsv")):
        for ln in open(os.path.join(D, ch)).read().splitlines()[1:]:
            c = ln.split("\t")
            if c[0] not in [n[0] for n in nm]:
                nm.append((c[0], c[7]))
    wtsv(os.path.join(D, f"{sub}_space-Other_electrodes.tsv"), ["name", "x", "y", "z", "size", "group"], [[n, "n/a", "n/a", "n/a", "n/a", g] for n, g in nm])
    wjson(os.path.join(D, f"{sub}_space-Other_coordsystem.json"), {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "n/a",
          "iEEGCoordinateSystemDescription": "No electrode coordinates are released; each channel's Utah array (cortical area) is the 'group' (release elecMaps). x/y/z n/a."})
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "age", "sex", "arrays"],
     [[s_, "n/a", "n/a", ";".join(f"{a}" for a, _ in next(r["arrays"] for r in report if r["sub"] == s_))] for s_ in subs])
wjson(os.path.join(OUT, "participants.json"), {"participant_id": {"Description": "participant code used in the release README and article"},
      "age": {"Description": "not in the release"}, "sex": {"Description": "not in the release"}, "arrays": {"Description": "Utah arrays in the LFP data (release elecMaps)"}})
copy_code7(OUT, __file__)
hrs = sum(r["duration_s"] for r in report) / 3600
finalize_common(OUT, name="Hierarchical and context-dependent encoding of actions in human posterior parietal and motor cortex: Utah-array LFP (CaltechDATA 6bhj2-vy860)",
    dtype="raw", license_="CC0-1.0",
    authors=["Bougou V", "Gamez J", "Rosario ER", "Liu C", "Pejsa K", "Bari A", "Andersen RA"],
    refs=["https://data.caltech.edu/records/6bhj2-vy860"],
    howto="Cite Bougou V, Gamez J, Rosario ER, Liu C, Pejsa K, Bari A, Andersen RA. Hierarchical and Context-Dependent Encoding of Actions in Human Posterior Parietal and Motor Cortex. Cell (2026), and the CaltechDATA record https://data.caltech.edu/records/6bhj2-vy860.",
    keywords=["Utah array", "posterior parietal cortex", "motor cortex", "action observation", "brain-computer interface", "local field potential"],
    source=[{"URL": "https://data.caltech.edu/records/6bhj2-vy860", "Version": "data_and_code.zip (md5 fab221939882abead4c4fbfaf0ec6a81, downloaded 2026-10-14)"}],
    generated_by=GEN("c1014s7_conv_agg1.py", "Release lfp_concatenated trial cubes (1 kHz) written as BrainVision float32 epochs back-to-back; condition labels as events; array membership from elecMaps."),
    readme=f"""# Encoding of intended and observed actions in human PPC and motor cortex: Utah-array LFP (CaltechDATA 6bhj2-vy860)

Two tetraplegic participants of a BCI clinical study (JJ: two 96-channel Utah arrays, MC and PPC/SPL; RD: four 64-channel arrays, MCM, MCL,
SPL, SMG), Main Experiment, two task formats: `task-intention` (instructed actions) and `task-observation` (observed actions); 12 conditions
(hand x action x direction). {hrs:.2f} h of epoched LFP at 1 kHz.

- Data: the release `lfp_concatenated` (trials x 3.5 s; the first 500 ms of each trial are baseline) written as BrainVision float32 with the
  trials back-to-back (`trial_index`, condition and `baseline_end` rows in events.tsv). The authors concatenated sessions; session boundaries
  are not in the release. Amplitude unit is not stated (units n/a; values as released).
- Channels are named `<array><electrode>` from the release `elecMaps`; channel type SEEG (penetrating micro-electrode arrays), group = array.
- Not converted: spike data (100 ms bins, net-normalised to baseline, Trials x Bins x Units) and eye tracking; the Dissociation Experiments
  (spikes only); code. No electrode coordinates, age or sex are released.
- Licence CC0-1.0 (CaltechDATA record).
""", changes_note="BIDS conversion of the LFP part of CaltechDATA 6bhj2-vy860 for NEMAR (convert_20261014 slice 7).")
json.dump({"recordings": report}, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1, default=str)
print(json.dumps({"recordings": len(report), "hours": hrs, "rt_all": all(r["roundtrip_ok"] for r in report)}))
print("CONVERT_DONE")
