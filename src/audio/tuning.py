import numpy as np

A4 = 440.0 # A4 is 440 Hz, Standard reference note
scale = ['A', 'A#', 'B', 'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#']

def equalTemperament(noteName):
    return A4 * 2**(scale.index(noteName[:-1])/12.0 + int(noteName[-1])-4)