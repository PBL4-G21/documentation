Running {#running}
=======

[TOC]

All commands are run from the repository folder with the virtual environment active
(see @ref setup).

# Pictures

```bash
python main.py settings.json --side left     # this Mac drives the left projector
python main.py settings.json --side right    # ... the right one (on the other Mac)
python main.py settings.json --side both     # one Mac with two projectors plugged in
```

Pictures have no sync: press the same keys on both Macs.

# Video on two Macs

Both Macs need the repository, the **same settings file** and the **same video file**.
Only the side differs.

**Mac B (right projector), start it first:**

```bash
python main.py settings.video.json --side right --follower
```

**Mac A (left projector):**

```bash
python main.py settings.video.json --side left --leader <IP of Mac B>
```

Mac A prints `sync: follower connected, settings match`. Press <kbd>Space</kbd> to start,
or add `--start-in 5`.

- The follower waits on the first frame, starts when the leader starts, joins at the right
  frame if it is started late, and stops when the leader stops.
- The leader sends its position 10 times a second. The follower corrects itself when it is
  more than 1.5 frames off. The two Macs' clocks do not need to agree.
- Keys pressed on the leader (<kbd>t</kbd> <kbd>b</kbd> <kbd>k</kbd> <kbd>g</kbd>/<kbd>h</kbd> <kbd>c</kbd>)
  change both projectors.

See stitcher::sync::SyncLeader and stitcher::sync::SyncFollower for the message format.

## Without a network

Give both Macs the same start time. Their clocks must be correct (automatic time on).

```bash
python main.py settings.video.json --side left  --start-at 14:30:00
python main.py settings.video.json --side right --start-at 14:30:00
```

## "Two videos" mode

Cut the video once into two blended projector videos; each Mac then plays its own file with
almost no processing. The files also play in any video player.

```bash
python tools/export_side_videos.py settings.video.json --out out
python main.py settings.video.json --side left  --prerendered out/left.mp4 --leader <IP>
python main.py settings.video.json --side right --prerendered out/right.mp4 --follower
```

## Settings fingerprint

Each run prints a settings fingerprint. It must be the same on both Macs. If it is not,
w, d, gamma, curve or the video (size, length, fps) differ and the seam will not line up.
The follower prints a warning when the leader's fingerprint differs.

# Keys while running

| Key | Action |
|---|---|
| <kbd>t</kbd> | Test pattern: grid → white → gray → off (through the normal blend) |
| <kbd>b</kbd> | Blend on/off (shows the seam) |
| <kbd>k</kbd> | Keystone on/off |
| <kbd>g</kbd> / <kbd>h</kbd> | Projector gamma −/+ 0.1 |
| <kbd>c</kbd> | Blend curve: smoothstep ↔ linear |
| <kbd>f</kbd> | Full screen on/off |
| <kbd>Space</kbd> / <kbd>Enter</kbd> | Start the video (no shared start, not a follower) |
| <kbd>q</kbd> / <kbd>Esc</kbd> | Quit |

When you have found the best gamma, write it into the settings file on both Macs.

# Command line options

| Option | Meaning |
|---|---|
| `settings` | Settings JSON file (first argument) |
| `--side left\|right\|both` | Projector(s) to drive; overrides `side` in the settings |
| `--preview` | Simulated wall (both halves added in light) in one window |
| `--save DIR` | Pictures: write the frames as PNG to DIR and quit |
| `--no-blend` | Start with the edge fade off |
| `--no-keystone` | Start with the perspective warp off |
| `--windowed` | Normal windows, not full screen |
| `--screen N` | Use the N-th external screen (0 = leftmost) for a single side |
| `--start-at TIME` | Video: shared start time, e.g. `14:30:05` (local) |
| `--start-in SEC` | Video: start SEC seconds from now |
| `--leader PEER_IP` | Video: send the playback position to this Mac |
| `--follower` | Video: follow the leader Mac's position |
| `--port N` | Video: UDP port for the sync (default 50555) |
| `--prerendered VIDEO` | Video: play this side's already-blended video as it is |
| `--max-seconds SEC` | Stop by itself after this many seconds |

Exit codes: 0 ok, 1 file could not be read, 2 wrong settings or options. `python main.py --help`
prints the same list (see build_parser() in main.py).
