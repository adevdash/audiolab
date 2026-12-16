import numpy as np
import sounddevice as sd
import globals
import sys
from PySide6.QtCore import QRunnable, QThreadPool, QTimer, Slot
import time
import traceback


class Playable(object):
    def __init__(self):
        self.isRunning = False

    def genAudio(self, nSamp: int, nCh: int) -> np.ndarray:
        return np.zeros((nSamp, nCh))

    def start(self):
        self.isRunning = True
    def stop(self):
        self.isRunning = False

    def genAudioCallback(self):
        def audioCallback(outdata: np.ndarray, frames: int, time: CData, status: sd.CallbackFlags) -> None:
            if status:
                print(status, file = sys.stderr)

            outdata[:] = self.genAudio(frames, outdata.shape[1])

        return audioCallback

class Mixer(Playable):
    def __init__(self, inputs = []):
        self.inputs = inputs
        self.buffer = np.empty(0)

    def genAudio(self, nSamp: int, nCh: int) -> np.ndarray:
        x = np.zeros((nSamp, nCh))
        for input in self.inputs:
            if input.isRunning:
                x_input = input.buffer
                x += x_input
        self.buffer = x
        return x

    def addInput(self, input):
        self.inputs.append(input)


class AudioProcess(QRunnable):
    """Worker thread."""

    def __init__(self, parent, latency, app):
        super().__init__()
        self.parent = parent
        self.latency = latency
        self.app = app

    @Slot()
    def run(self):
        """Your long-running job goes in this method."""
        print("Thread start")
        with sd.OutputStream(
                #device=args.device,
                channels=1,
                callback=self.parent.genAudioCallback(),
                samplerate=globals.Fs) as ss:
            while self.parent.isRunning and ss.active:
                time.sleep(self.latency)
        print("Thread complete")

class Speaker(Playable):
    def __init__(self, input, app, latency = 0.1):
        super().__init__()
        self.threadpool = QThreadPool()
        self.latency = latency
        self.input = input
        self.app = app

    def start(self):
        self.isRunning = True
        self.threadpool.start(AudioProcess(self, self.latency, self.app))

    def connect(self, device):
        self.mixer.addInput(device)

    def genAudioCallback(self):
        def audioCallback(outdata: np.ndarray, frames: int, time: CData, status: sd.CallbackFlags) -> None:
            if status:
                print(status, file = sys.stderr)

            for d in self.app.allDevices:
                d.device.genAudio(frames, outdata.shape[1])
            
            outdata[:] = self.input.buffer

        return audioCallback