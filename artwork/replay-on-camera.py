"""Reprocess the four matched utterances using only the local desktop models."""
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import os
import sys

import av
import numpy as np

SENTENCE = "明天就轮到我上台答辩了。"
TAKES = (("234442", 0), ("234506", 0), ("235250", 0), ("235250", 1))
MODES = ("complete", "no_visual", "no_audio", "no_text", "asr")


def extract(source, start, duration):
    with av.open(str(source)) as inp:
        resample = av.AudioResampler(format="flt", layout="mono", rate=16000)
        chunks = [p.to_ndarray().reshape(-1) for f in inp.decode(audio=0)
                  for p in resample.resample(f)]
        chunks.extend(p.to_ndarray().reshape(-1) for p in resample.resample(None))
        audio = np.concatenate(chunks)
    with av.open(str(source)) as inp:
        images = [(float(f.time) - start, f.to_ndarray(format="bgr24"))
                  for f in inp.decode(video=0) if start <= f.time < start + duration]
    lo, hi = round(start * 16000), round((start + duration) * 16000)
    assert images and 0 <= lo < hi <= len(audio)
    return SimpleNamespace(start=0., frames=images, samples=np.ascontiguousarray(audio[lo:hi]))


def still(path, time):
    """Nearest frame in the saved movie, with original colour and geometry."""
    with av.open(str(path)) as inp:
        video = inp.streams.video[0]
        inp.seek(int(max(0., time - .1) / video.time_base), stream=video)
        for f in inp.decode(video):
            if f.time >= time - .5 / float(video.average_rate) - 1.e-7:
                return f.to_image()
    raise ValueError((path, time))


def panels(raw, output):
    """Export the source crops and 32 ms RMS values to a new local directory."""
    output.mkdir(parents=True, exist_ok=False)
    levels = []
    for idx, ((stamp, num), at) in enumerate(zip(TAKES, (9., 7.4667, 13.6667, 20.8)), 1):
        folder, = raw.glob("实时观察-20261221-" + stamp + "-*")
        meta = json.loads((folder / "剪辑时间点.json").read_text(encoding="utf-8-sig"))
        track = [v for v in meta["音轨"] if v["声源"] == "本人"][num]
        start, duration = track["开始秒"], track["长度秒"]
        source = folder / "本人近景.mp4"
        clip = extract(source, start, duration)
        assert not meta["画面队列溢出次数"]
        blocks = clip.samples.astype("float64").reshape(-1, 512)
        rms = np.sqrt((blocks ** 2).mean(axis=1))
        levels.append([round(v, 6) for v in rms])
        for n in (1, 2, 3):
            face = still(source, start + duration * n / 4)
            assert face.size == (640, 480)
            face.crop((205, 54, 557, 480)).save(output / f"take{idx}-q{n}.png")
        screen = still(folder / "项目窗口.mp4", at)
        assert screen.size == (1920, 1080)
        screen.crop((1317, 869, 1678, 1021)).save(output / f"take{idx}-result.png")
    rows = ",\n".join("  " + json.dumps(row) for row in levels)
    (output / "rms.json").write_text("[\n" + rows + "\n]\n", encoding="utf-8")
    parts = raw.parent / "剪辑素材"
    for source, time, name, box in (
        ("K", 115.68, "default", (1575, 538, 1800, 729)),
        ("K", 118.6, "report", (620, 641, 895, 785)),
        ("K", 118.6, "state", (1004, 115, 1819, 648)),
        ("G", 12., "reason", (344, 165, 1570, 878)),
        ("G", 16.8, "prompt", (959, 244, 1824, 787)),
        ("G", 21.6, "rating", (958, 176, 1822, 855)),
    ):
        movie, = parts.glob(source + "_*.mp4")
        field = still(movie, time)
        assert field.size == (1920, 1080)
        field.crop(box).save(output / (name + ".png"))


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("raw", type=Path, help="local directory containing the original paired takes")
    arg.add_argument("output", type=Path, help="new local JSONL file, or new asset directory with --panels")
    arg.add_argument("--panels", action="store_true", help="extract figures only, without running inference")
    opts = arg.parse_args()
    if opts.panels:
        return panels(opts.raw, opts.output)
    sys.path.insert(0, str(Path.cwd()))
    os.environ["HF_HUB_OFFLINE"] = os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    for k in ("MODEL_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY"):
        os.environ.pop(k, None)
    from emotion_assistant.paths import RUNTIME, configure_environment
    configure_environment()
    from emotion_assistant.desktop_teacher import (
        analyze_light_mer_media, close_light_mer_workers, write_live_media,
    )
    try:
        with TemporaryDirectory(dir=RUNTIME / "tmp", prefix="paired-on-camera-") as tmp, \
                opts.output.open("x", encoding="utf-8") as dest:
            text = Path(tmp, "fixed.txt")
            text.write_text(SENTENCE, encoding="utf-8")
            for idx, (timecode, num) in enumerate(TAKES, 1):
                folder, = opts.raw.glob("实时观察-20261221-" + timecode + "-*")
                tracks = json.loads((folder / "剪辑时间点.json").read_text(encoding="utf-8-sig"))["音轨"]
                track = [v for v in tracks if v["声源"] == "本人"][num]
                start, duration = track["开始秒"], track["长度秒"]
                src = folder / "本人近景.mp4"
                clip = extract(src, start, duration)
                path = Path(tmp, f"cam{idx}.mkv")
                write_live_media(path, clip)
                digest = hashlib.sha256(src.read_bytes()).hexdigest()
                for mode in MODES:
                    fixed = mode not in ("no_text", "asr")
                    result = analyze_light_mer_media(
                        path, combined=True, transcribe=mode != "no_text",
                        condition="complete" if mode == "asr" else mode,
                        transcript_file=text if fixed else None,
                    )
                    if result.get("status") not in ("ok", "insufficient_evidence"):
                        raise RuntimeError((idx, mode, result.get("status"), result.get("reasons")))
                    spoken = result.get("transcript") or ""
                    if fixed and spoken != SENTENCE or mode == "no_text" and spoken:
                        raise RuntimeError((idx, mode, "unexpected transcript"))
                    flags = result.get("decision_inputs") or {}
                    record = dict(take=idx, mode=mode, start=start, duration=duration,
                                  frames=len(clip.frames), sha256=digest,
                                  text=spoken, rule=result.get("fusion", {}).get("rule"))
                    for k in ("decision_inputs", "used_modalities", "scores", "label", "status", "transcription", "fusion"):
                        record[k] = result.get(k)
                    dest.write(json.dumps(record, ensure_ascii=False) + "\n")
                    dest.flush()
                    print(idx, mode, record["used_modalities"],
                          [flags.get(k, {}).get("label") for k in "LHT"],
                          record["label"], record["rule"], spoken, flush=True)
    finally:
        close_light_mer_workers()


if __name__ == "__main__":
    main()
