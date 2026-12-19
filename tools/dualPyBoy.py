#!/usr/bin/env python3
"""Dual-ROM PyBoy comparison tool with translation coverage logging.

Runs an original ROM (left) and a translated ROM (right) side by side, feeding the same input to
both. Every time the game starts showing a script message, the stream/message id is appended to
`translation-coverage.txt` as `SnnMnnn` (e.g. S00M006), one id per line, once per id, across runs.

    python3 dualPyBoy.py original.gb translated.gb
    python3 dualPyBoy.py original.gb translated.gb --coverage my-run.txt --coverage-from both

Needs PyBoy >= 2.0 (uses button_press/button_release, tick(count, render, sound), hook_register),
Pillow with Tk support, and (for audio) pysdl2, which PyBoy already depends on.
"""
import argparse
import ctypes
import os
import sys
import time

from pyboy import PyBoy

# ---------------------------------------------------------------------------------------------
# Game specific constants (Meitantei Conan: Chika Yuuenchi Satsujin Jiken, bank 0 code).
# 0x191C is state 1 of the message loader (dispatcher at 0x190E, state var $C2A5). It runs once
# for every message request, whichever script opcode / menu routine made the request, and at that
# moment $C2BA holds the stream index and $C2B9 the message index. The translated ROM keeps this
# code and the stream/message numbering unchanged, so the same hook works on both ROMs.
# ---------------------------------------------------------------------------------------------
MSG_HOOK_BANK, MSG_HOOK_ADDR = 0, 0x191C
VAR_STREAM, VAR_MSG = 0xC2BA, 0xC2B9
N_STREAMS = 37

FRAME_TIME = 1 / 59.7275          # Game Boy frame rate
TURBO_FRAMES = 8                  # emulated frames per UI update while turbo is on

# Tk keysym -> PyBoy button name
KEY_TO_BUTTON = {
    "Up": "up", "Down": "down", "Left": "left", "Right": "right",
    "a": "a", "s": "b", "Return": "start", "KP_Enter": "start", "BackSpace": "select",
}


def norm_key(keysym):
    """Letters are case-insensitive (Shift / Caps Lock must not break Z/X or the hotkeys)."""
    return keysym.lower() if len(keysym) == 1 else keysym


# ---------------------------------------------------------------------------------------------
class Coverage:
    """Append-only log of message ids. Ids already in the file are never written twice."""

    def __init__(self, path, revised_path):
        self.path = path
        self.seen = set()
        self.new = set()                       # ids first seen during this run
        self.revised = set()                   # ids already revised
        self.revised_notified = set()          # similar to .new set.
        needs_newline = False
        if os.path.exists(path):
            with open(path, "rb") as f:
                raw = f.read()
            needs_newline = bool(raw) and not raw.endswith(b"\n")
            for line in raw.decode("utf-8", "replace").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    self.seen.add(line)
        self._fh = open(path, "a", buffering=1, encoding="utf-8")   # line buffered: survives a crash
        if needs_newline:
            self._fh.write("\n")
        # revised
        if os.path.exists(revised_path):
            with open(revised_path, "rb") as f:
                raw = f.read()
            for line in raw.decode("utf-8", "replace").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    self.revised.add(line)

    def record(self, stream, msg):
        sid = "S%02dM%03d" % (stream, msg)
        is_revised = sid in self.revised or sid in self.revised_notified
        if sid in self.seen:
            return (None, is_revised)
        self.seen.add(sid)
        self.new.add(sid)
        self.revised_notified.add(sid)
        self._fh.write(sid + "\n")
        return (sid, is_revised)

    def close(self):
        if not self._fh.closed:
            self._fh.close()


class Emu:
    """One PyBoy instance plus its input/audio/coverage state."""

    def __init__(self, name, path):
        self.name = name
        self.path = path
        # window="null": we draw frames ourselves. NOTE the null window never opens an audio
        # device, so audio is played by AudioOut below.
        self.pb = PyBoy(path, window="null", sound_emulated=True, sound_volume=100)
        self.pb.set_emulation_speed(0)         # we do the pacing; PyBoy's own limiter would sleep
        self.attached = True                   # receives user input
        self.audible = False                   # audio is being produced for this emulator
        self.coverage = None
        self.on_message = None

    def attach_coverage(self, coverage, on_message=None):
        self.coverage = coverage
        self.on_message = on_message
        self.pb.hook_register(MSG_HOOK_BANK, MSG_HOOK_ADDR, self._message_hook, None)

    def _message_hook(self, _ctx):
        stream, msg = self.pb.memory[VAR_STREAM], self.pb.memory[VAR_MSG]
        if stream >= N_STREAMS:                # not a script message: ignore garbage
            return
        sid, is_revised = self.coverage.record(stream, msg)
        if self.on_message:
            self.on_message(self.name, "S%02dM%03d" % (stream, msg), sid is not None, is_revised)

    def stop(self):
        self.pb.stop()


class AudioOut:
    """Plays one emulator's sound through SDL (what PyBoy's own window would do)."""

    def __init__(self, sample_rate=48000, volume=100):
        import sdl2
        self.sdl2 = sdl2
        self.volume = max(0, min(100, volume))
        if sdl2.SDL_InitSubSystem(sdl2.SDL_INIT_AUDIO) < 0:
            raise RuntimeError(sdl2.SDL_GetError().decode())
        self._want = sdl2.SDL_AudioSpec(sample_rate, sdl2.AUDIO_S8, 2, 512)   # keep alive
        self._have = sdl2.SDL_AudioSpec(0, 0, 0, 0)
        self.dev = sdl2.SDL_OpenAudioDevice(None, 0, self._want, self._have, 0)
        if self.dev < 2:
            raise RuntimeError(sdl2.SDL_GetError().decode())
        sdl2.SDL_PauseAudioDevice(self.dev, 0)

    def push(self, pb):
        sound = pb.sound
        if not sound.raw_buffer_head:
            return
        samples = sound.ndarray
        if self.volume != 100:
            samples = (samples.astype("int16") * self.volume // 100).astype("int8")
        data = samples.tobytes()
        queued = self.sdl2.SDL_GetQueuedAudioSize(self.dev)
        if queued > len(data) * 6:             # drifted ahead (turbo, slow UI): drop the backlog
            self.sdl2.SDL_ClearQueuedAudio(self.dev)
        self.sdl2.SDL_QueueAudio(self.dev, data, len(data))

    def clear(self):
        self.sdl2.SDL_ClearQueuedAudio(self.dev)

    def close(self):
        self.sdl2.SDL_CloseAudioDevice(self.dev)


# ---------------------------------------------------------------------------------------------
class DualRunner:
    """Everything except the GUI: two emulators, shared input, audio selection, coverage."""

    def __init__(self, left_rom, right_rom, coverage_path, revised_path, coverage_from="right",
                 audio=True, volume=100):
        self.emus = []
        try:
            self.emus.append(Emu("left", left_rom))
            self.emus.append(Emu("right", right_rom))
        except Exception:
            self.close()
            raise
        self.held = set()                      # buttons the user is holding right now
        self.last_message = None               # (emulator name, id)
        self.coverage = Coverage(coverage_path, revised_path)
        for emu in self.emus:
            if coverage_from in (emu.name, "both"):
                emu.attach_coverage(self.coverage, self._on_message)
        self.audio = None
        if audio:
            try:
                self.audio = AudioOut(self.emus[0].pb.sound.sample_rate, volume)
            except Exception as ex:            # no SDL / no audio device: run silently
                print("[AUDIO] disabled: %s" % ex)
        self.audio_state = 1 if self.audio else 0     # 0 muted, 1 left, 2 right
        self._apply_audio_state()

    # -- coverage -------------------------------------------------------------------------
    def _on_message(self, who, sid, is_new, is_revised=False):
        self.last_message = (who, sid)
        if is_new:
            print("\033[32m[COVERAGE] new %s (%s ROM) -> %d total\033[0m" % (sid, who, len(self.coverage.seen)))
        if not is_revised:
            print("\033[36m[COVERAGE] revise %s (%s ROM)\033[0m" % (sid, who))

    # -- audio ----------------------------------------------------------------------------
    def _apply_audio_state(self):
        for i, emu in enumerate(self.emus):
            emu.audible = self.audio is not None and self.audio_state == i + 1
        if self.audio:
            self.audio.clear()

    def cycle_audio(self):
        if not self.audio:
            print("[AUDIO] not available")
            return
        self.audio_state = (self.audio_state + 1) % 3
        self._apply_audio_state()
        print("[AUDIO] %s" % ("muted", "left ROM", "right ROM")[self.audio_state])

    # -- input ----------------------------------------------------------------------------
    def press(self, button):
        self.held.add(button)
        for emu in self.emus:
            if emu.attached:
                emu.pb.button_press(button)

    def release(self, button):
        self.held.discard(button)
        for emu in self.emus:
            if emu.attached:
                emu.pb.button_release(button)

    def release_all(self):
        for button in list(self.held):
            self.release(button)

    def set_attached(self, index, attached):
        """Detach/re-attach input. Held buttons are released on detach and re-pressed on attach,
        so a button can never get stuck on the emulator that was detached while it was held."""
        emu = self.emus[index]
        if emu.attached == attached:
            return
        emu.attached = attached
        for button in self.held:
            (emu.pb.button_press if attached else emu.pb.button_release)(button)

    # -- emulation ------------------------------------------------------------------------
    def step(self, frames=1):
        """Advance both emulators; only the last frame is rendered. False if a ROM stopped."""
        for n in range(frames):
            last = n == frames - 1
            for emu in self.emus:
                if not emu.pb.tick(1, last, emu.audible):
                    return False
                if emu.audible and frames == 1:
                    self.audio.push(emu.pb)
        return True

    def frames(self):
        return [emu.pb.screen.image for emu in self.emus]

    # -- save states (one name -> NAME.left.state + NAME.right.state) ----------------------
    @staticmethod
    def _state_paths(base):
        for suffix in (".left.state", ".right.state", ".state"):
            if base.endswith(suffix):
                base = base[: -len(suffix)]
        return base + ".left.state", base + ".right.state"

    def save_states(self, base):
        paths = self._state_paths(base)
        for emu, path in zip(self.emus, paths):
            with open(path, "wb") as f:
                emu.pb.save_state(f)
        return paths

    def load_states(self, base):
        paths = self._state_paths(base)
        for emu, path in zip(self.emus, paths):
            with open(path, "rb") as f:
                emu.pb.load_state(f)
        self.release_all()
        return paths

    def close(self):
        for emu in self.emus:
            try:
                emu.stop()
            except Exception:
                pass
        if getattr(self, "audio", None):
            self.audio.close()
            self.audio = None
        if getattr(self, "coverage", None):
            self.coverage.close()


# ---------------------------------------------------------------------------------------------
class App:
    HELP = ("Arrows = D-pad, A = A, S = B, Enter = Start, Backspace = Select\n"
            "[M] audio: muted/left/right   [1] left input   [2] right input   [T] turbo\n"
            "[Z] save states   [L] load states   (yellow = audio, green = input attached, red = detached)")

    def __init__(self, runner, scale=3):
        import tkinter as tk
        from PIL import ImageTk
        self.tk, self.ImageTk = tk, ImageTk
        self.runner = runner
        self.scale = scale
        self.turbo = False
        self.paused = False                    # True while a file dialog is open
        self.closing = False
        self.pending_release = {}              # keysym -> after() id (autorepeat debounce)
        self.dirty_title = True

        self.root = tk.Tk()
        self.root.title("PyBoy Dual-ROM Comparison Tool")
        w, h = 160 * scale, 144 * scale
        frame = tk.Frame(self.root, bg="black")
        frame.pack(padx=10, pady=10)
        self.audio_frames, self.input_frames, self.canvases, self.items, self.photos = [], [], [], [], [None, None]
        for col in range(2):
            outer = tk.Frame(frame, bg="grey", bd=4)
            outer.grid(row=0, column=col, padx=10)
            inner = tk.Frame(outer, bg="green", bd=4)
            inner.pack()
            canvas = tk.Canvas(inner, width=w, height=h, bg="black", highlightthickness=0)
            canvas.pack()
            self.items.append(canvas.create_image(0, 0, anchor=tk.NW))    # created once, updated per frame
            self.audio_frames.append(outer)
            self.input_frames.append(inner)
            self.canvases.append(canvas)
        self.status = tk.Label(self.root, text="", font=("Courier", 10))
        self.status.pack()
        tk.Label(self.root, text=self.HELP, justify=tk.CENTER, font=("Arial", 9)).pack(pady=5)

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("<FocusOut>", lambda e: runner.release_all())
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh_borders()
        self.next_time = time.perf_counter()
        self.loop()

    # -- helpers --------------------------------------------------------------------------
    def refresh_borders(self):
        r = self.runner
        for i in range(2):
            self.audio_frames[i].config(bg="yellow" if r.emus[i].audible else "grey")
            self.input_frames[i].config(bg="green" if r.emus[i].attached else "red")

    def update_status(self):
        cov = self.runner.coverage
        last = self.runner.last_message
        self.status.config(text="coverage: %d new this run / %d total in %s   last: %s%s" % (
            len(cov.new), len(cov.seen), os.path.basename(cov.path),
            last[1] if last else "-", "   [TURBO]" if self.turbo else ""))

    # -- input ----------------------------------------------------------------------------
    def on_key_press(self, event):
        key = norm_key(event.keysym)
        # X11 autorepeat sends KeyRelease+KeyPress pairs: cancel the pending release instead.
        if key in self.pending_release:
            self.root.after_cancel(self.pending_release.pop(key))
            return
        r = self.runner
        if key == "m":
            r.cycle_audio(); self.refresh_borders()
        elif key in ("1", "2"):
            i = int(key) - 1
            r.set_attached(i, not r.emus[i].attached)
            self.refresh_borders()
            print("[INPUT] %s ROM input attached: %s" % (r.emus[i].name, r.emus[i].attached))
        elif key == "t":
            self.turbo = not self.turbo
            r.audio and r.audio.clear()
        elif key == "z":
            self.with_dialog(self.save_states)
        elif key == "l":
            self.with_dialog(self.load_states)
        elif key in KEY_TO_BUTTON:
            r.press(KEY_TO_BUTTON[key])
        self.update_status()

    def on_key_release(self, event):
        key = norm_key(event.keysym)
        if key in KEY_TO_BUTTON:
            self.pending_release[key] = self.root.after(15, self._do_release, key)

    def _do_release(self, key):
        self.pending_release.pop(key, None)
        self.runner.release(KEY_TO_BUTTON[key])

    # -- states ---------------------------------------------------------------------------
    def with_dialog(self, fn):
        self.paused = True
        self.runner.release_all()
        try:
            fn()
        except Exception as ex:
            print("[ERROR] %s" % ex)
        finally:
            self.paused = False
            self.next_time = time.perf_counter()

    def save_states(self):
        from tkinter import filedialog
        base = filedialog.asksaveasfilename(
            defaultextension=".state", title="Save state (writes NAME.left.state and NAME.right.state)",
            filetypes=[("PyBoy state", "*.state"), ("All files", "*.*")])
        if base:
            print("[SAVE] %s" % ", ".join(self.runner.save_states(base)))

    def load_states(self):
        from tkinter import filedialog
        base = filedialog.askopenfilename(
            title="Load state (pick NAME.left.state or NAME.right.state; both are loaded)",
            filetypes=[("PyBoy state", "*.state"), ("All files", "*.*")])
        if base:
            print("[LOAD] %s" % ", ".join(self.runner.load_states(base)))

    # -- main loop ------------------------------------------------------------------------
    def loop(self):
        if self.closing:
            return
        if not self.paused:
            n = TURBO_FRAMES if self.turbo else 1
            if not self.runner.step(n):
                print("[INFO] emulation stopped by ROM")
                self.close()
                return
            for i, img in enumerate(self.runner.frames()):
                if self.scale != 1:
                    img = img.resize((160 * self.scale, 144 * self.scale), 0)   # 0 = NEAREST
                self.photos[i] = self.ImageTk.PhotoImage(img)                     # keep a reference
                self.canvases[i].itemconfig(self.items[i], image=self.photos[i])
            if self.runner.last_message != getattr(self, "_shown", None):
                self._shown = self.runner.last_message
                self.update_status()
        now = time.perf_counter()
        if self.turbo:
            delay = 1
            self.next_time = now
        else:
            self.next_time += FRAME_TIME
            if self.next_time < now - 0.25:    # fell far behind: do not try to catch up
                self.next_time = now
            delay = max(1, int((self.next_time - now) * 1000))
        self.root.after(delay, self.loop)

    def close(self):
        if self.closing:
            return
        self.closing = True
        self.runner.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Dual-ROM PyBoy comparison tool with translation coverage")
    ap.add_argument("left_rom", help="original ROM")
    ap.add_argument("right_rom", help="translated ROM")
    ap.add_argument("--coverage", default="translation-coverage.txt",
                    help="file the SnnMnnn ids are appended to (default: %(default)s)")
    ap.add_argument("--revised", default="translation-revised.txt",
                    help="file the revised SnnMnnn ids are read from (default: %(default)s)")
    ap.add_argument("--coverage-from", choices=("right", "left", "both"), default="right",
                    help="which ROM's message requests are logged (default: right = translated)")
    ap.add_argument("--scale", type=int, default=3, help="window zoom factor (default 3)")
    ap.add_argument("--no-audio", action="store_true", help="do not open an audio device")
    ap.add_argument("--volume", type=int, default=100, help="audio volume 0-100")
    args = ap.parse_args()
    runner = DualRunner(args.left_rom, args.right_rom, args.coverage, args.revised, args.coverage_from,
                        audio=not args.no_audio, volume=args.volume)
    try:
        App(runner, max(1, args.scale)).run()
    finally:
        runner.close()


if __name__ == "__main__":
    main()
