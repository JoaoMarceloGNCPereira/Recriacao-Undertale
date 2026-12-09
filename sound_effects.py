"""Efeitos 8-bit locais, com bipes gerados como reserva se os arquivos faltarem."""
from array import array
import math

import pygame
from AppPaths import resource_path


class SoundEffects:
    VOLUME = 0.45

    def __init__(self):
        self.sounds = {}
        self.volume = self.VOLUME
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            rate, sample_format, channels = pygame.mixer.get_init()
            if sample_format != -16:
                return
            for name, frequency, duration in (
                ("confirm", 660, 0.06), ("success", 880, 0.10), ("error", 220, 0.14)
            ):
                samples = array("h")  # Amostras de 16 bits com sinal.
                count = int(rate * duration)
                for index in range(count):
                    # Entrada/saída suaves para evitar estalos nas extremidades.
                    fade = min(1, index / max(1, rate * 0.005), (count - index) / max(1, rate * 0.01))
                    value = int(12000 * fade * math.sin(2 * math.pi * frequency * index / rate))
                    for _ in range(channels):
                        samples.append(value)
                sound = pygame.mixer.Sound(buffer=samples.tobytes())
                sound.set_volume(self.VOLUME)
                self.sounds[name] = sound
            for name, filename in (("confirm", "ui_click.wav"), ("success", "ui_select.wav")):
                path = resource_path("assets/audio") / filename
                if path.is_file():
                    try:
                        sound = pygame.mixer.Sound(str(path))
                        sound.set_volume(self.VOLUME)
                        self.sounds[name] = sound
                    except pygame.error:
                        pass  # Mantém o bip de reserva caso o arquivo esteja inválido.
        except pygame.error:
            self.sounds.clear()  # Sem dispositivo de áudio, o jogo continua silencioso.

    def set_volume(self, volume):
        self.volume = max(0, min(1, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.volume)

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is not None and pygame.mixer.get_init() is not None:
            try:
                sound.play()  # O mixer toca em background; não precisa esperar.
            except pygame.error:
                pass
