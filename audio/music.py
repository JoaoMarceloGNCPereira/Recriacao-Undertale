"""Música de fundo em streaming, independente dos efeitos curtos dos botões."""

import pygame

from app_paths import resource_path


class MusicPlayer:
    """Um stream em loop; pedir o mesmo tema não reinicia sua reprodução."""

    VOLUME = 0.25
    TRACK_NUMBERS = {"menu": "01", "frog": "06", "knight": "59", "skeleton": "46"}

    def __init__(self, folder=None):
        folder = resource_path("soundtrack") if folder is None else folder
        self.tracks = {}
        for theme, number in self.TRACK_NUMBERS.items():
            # Busca pelo número para aceitar os nomes originais, inclusive acentos.
            matches = sorted(folder.glob(f"* - {number} *.mp3"))
            if matches:
                self.tracks[theme] = matches[0]
        self.current_theme = None
        self.failed_theme = None
        self.last_error = ""
        self.volume = self.VOLUME

    def set_volume(self, volume):
        """Limita o volume a 0–1 e o aplica aos recursos de áudio carregados."""
        self.volume = max(0, min(1, volume))
        if pygame.mixer.get_init() is not None:
            pygame.mixer.music.set_volume(self.volume)

    def play(self, theme):
        """Troca a faixa só quando o tema muda e mantém loop entre ações."""
        if pygame.mixer.get_init() is None:
            return False
        if theme not in self.tracks:
            theme = "menu"
        if theme == self.current_theme:
            return True  # Não recarrega nem reinicia a mesma faixa.
        if theme == self.failed_theme:
            return False
        path = self.tracks.get(theme)
        if path is None:
            self.failed_theme = theme
            self.last_error = "Faixa nao encontrada na pasta soundtrack."
            return False
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play(loops=-1, fade_ms=250)
        except (pygame.error, OSError) as error:
            self.current_theme = None
            self.failed_theme = theme
            self.last_error = str(error)
            return False
        self.current_theme = theme
        self.failed_theme = None
        self.last_error = ""
        return True

    def stop(self):
        """Interrompe a faixa atual ao fechar o jogo."""
        if pygame.mixer.get_init() is not None:
            pygame.mixer.music.stop()
        self.current_theme = None
