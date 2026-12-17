import numpy as np
import sounddevice as sd
import globals
import sys
from PySide6.QtCore import QRunnable, QThreadPool, QTimer, Slot
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from view.Buttons import PowerButton
import time
import traceback
from audio.source import AudioSource

# Decorator for audio callbacks so that they raise sd.CallbackStop when an error is caught
def gracefulExit(audioCallback):
    def gracefulCallback(outdata: np.ndarray, frames: int, time: CData, status: sd.CallbackFlags):
        try:
            audioCallback(outdata, frames, time, status)
        except Exception as e:
            traceback.print_exc()
            raise sd.CallbackStop()
    return gracefulCallback

class Playable(object):
    def __init__(self):
        self.isRunning = False

    def genAudio(self, nSamp: int, nCh: int) -> np.ndarray:
        return np.zeros((nSamp, nCh))

    def start(self):
        self.isRunning = True
    def stop(self):
        self.isRunning = False

    @gracefulExit
    def genAudioCallback(self):
        def audioCallback(outdata: np.ndarray, frames: int, time: CData, status: sd.CallbackFlags) -> None:
            if status:
                print(status, file = sys.stderr)

            outdata[:] = self.genAudio(frames, outdata.shape[1])

        return audioCallback

class Mixer(Playable):
    def __init__(self, inputs = [], name = "Mixer"):
        self.device = MixerDevice(inputs, name)
        self.name = name

    def updateDeviceList(self):
        pass
class MixerDevice(object):
    def __init__(self, inputs = [], name = "Mixer"):
        self.inputs = inputs
        self.buffer = np.empty(0)
        self.name = name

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
        print(self.inputs)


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
        @gracefulExit
        def audioCallback(outdata: np.ndarray, frames: int, time: CData, status: sd.CallbackFlags) -> None:
            if status:
                print(status, file = sys.stderr)

            for d in self.app.allDevices:
                if isinstance(d.device, AudioSource) and d.device.freq_source == 'device':
                    d.device.f = d.device.device_source.f
                d.device.genAudio(frames, outdata.shape[1])
            
            outdata[:] = self.input.buffer

        return audioCallback

class SpeakerWidget(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.speaker = Speaker(None, self.app)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Speaker"))
        self.powerButton = PowerButton(self.speaker)
        layout.addWidget(self.powerButton)
        self.setLayout(layout)