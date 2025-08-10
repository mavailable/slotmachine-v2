"""
Gestion du ruban LED WS2815 avec rpi_ws281x.
Support du mode simulation.
"""
import asyncio
import logging
import time
from typing import List, Tuple, Optional
from config import get_settings

# Import conditionnel pour simulation
try:
    from rpi_ws281x import PixelStrip, Color, ws
    HAS_WS281X = True
except ImportError:
    HAS_WS281X = False
    print("rpi_ws281x non disponible - mode simulation activé")

logger = logging.getLogger(__name__)


class LEDStripManager:
    """Gestionnaire du ruban LED WS2815 asynchrone"""
    
    def __init__(self):
        self.settings = get_settings()
        self.simulation_mode = self.settings.is_simulation_mode() or not HAS_WS281X
        
        # Configuration du ruban
        self.num_leds = self.settings.ledstrip.num_leds
        self.brightness = self.settings.ledstrip.brightness
        self.pin = self.settings.gpio.ledstrip
        
        # Ruban LED (None en simulation)
        self.strip: Optional[PixelStrip] = None
        
        # État actuel des LEDs (pour simulation et debugging)
        self.led_colors = [(0, 0, 0)] * self.num_leds
        
        # Tâche d'animation en cours
        self.animation_task: Optional[asyncio.Task] = None
        self.animation_running = False
        
        logger.info(f"LEDStripManager initialisé - Mode simulation: {self.simulation_mode}")
    
    async def initialize(self):
        """Initialise le ruban LED"""
        if not self.simulation_mode:
            try:
                # Configuration du ruban WS2815 (fréquence 800kHz)
                self.strip = PixelStrip(
                    self.num_leds,
                    self.pin,
                    800000,  # Fréquence
                    10,      # DMA channel
                    False,   # Invert
                    self.brightness,
                    0,       # Channel
                    ws.WS2811_STRIP_RGB  # Type de LED
                )
                self.strip.begin()
                logger.info(f"Ruban LED initialisé: {self.num_leds} LEDs sur GPIO {self.pin}")
            except Exception as e:
                logger.error(f"Erreur initialisation ruban LED: {e}")
                self.simulation_mode = True
        
        # Éteindre toutes les LEDs
        await self.clear()
        await self.show()
        logger.info("LEDStripManager initialisé")
    
    async def cleanup(self):
        """Nettoie les ressources"""
        # Arrêter l'animation
        await self.stop_animation()
        
        # Éteindre le ruban
        await self.clear()
        await self.show()
        
        logger.info("LEDStripManager nettoyé")
    
    async def set_pixel(self, index: int, r: int, g: int, b: int):
        """
        Définit la couleur d'une LED.
        
        Args:
            index: Index de la LED (0 à num_leds-1)
            r, g, b: Composantes couleur (0-255)
        """
        if not (0 <= index < self.num_leds):
            return
        
        self.led_colors[index] = (r, g, b)
        
        if not self.simulation_mode and self.strip:
            self.strip.setPixelColor(index, Color(r, g, b))
    
    async def get_pixel(self, index: int) -> Tuple[int, int, int]:
        """
        Récupère la couleur d'une LED.
        
        Args:
            index: Index de la LED
            
        Returns:
            Tuple (r, g, b)
        """
        if 0 <= index < self.num_leds:
            return self.led_colors[index]
        return (0, 0, 0)
    
    async def fill(self, r: int, g: int, b: int):
        """Remplit tout le ruban avec une couleur"""
        for i in range(self.num_leds):
            await self.set_pixel(i, r, g, b)
    
    async def clear(self):
        """Éteint toutes les LEDs"""
        await self.fill(0, 0, 0)
    
    async def show(self):
        """Affiche les changements sur le ruban"""
        if not self.simulation_mode and self.strip:
            self.strip.show()
        else:
            # En mode simulation, log les couleurs principales
            non_black = [(i, c) for i, c in enumerate(self.led_colors) if c != (0, 0, 0)]
            if non_black:
                logger.debug(f"LEDs allumées: {non_black[:5]}...")  # Afficher les 5 premières
    
    async def set_color_range(self, start: int, end: int, r: int, g: int, b: int):
        """
        Définit une couleur pour une plage de LEDs.
        
        Args:
            start: Index de début
            end: Index de fin (exclus)
            r, g, b: Composantes couleur
        """
        for i in range(start, min(end, self.num_leds)):
            await self.set_pixel(i, r, g, b)
    
    async def set_state_color(self, state: str):
        """
        Applique la couleur correspondant à un état.
        
        Args:
            state: Nom de l'état ('idle', 'wait_start', 'rolling', 'win', 'lose', 'locked')
        """
        colors = self.settings.colors
        if state in colors:
            r, g, b = colors[state]
            await self.fill(r, g, b)
            await self.show()
            logger.debug(f"Couleur d'état '{state}': RGB({r}, {g}, {b})")
    
    async def start_animation(self, animation_type: str, **kwargs):
        """
        Démarre une animation.
        
        Args:
            animation_type: Type d'animation ('rainbow', 'chase', 'pulse', 'sparkle')
            **kwargs: Paramètres spécifiques à l'animation
        """
        await self.stop_animation()
        
        self.animation_running = True
        
        if animation_type == 'rainbow':
            self.animation_task = asyncio.create_task(
                self._rainbow_animation(kwargs.get('speed', 0.1))
            )
        elif animation_type == 'chase':
            self.animation_task = asyncio.create_task(
                self._chase_animation(
                    kwargs.get('color', (255, 0, 0)),
                    kwargs.get('speed', 0.1)
                )
            )
        elif animation_type == 'pulse':
            self.animation_task = asyncio.create_task(
                self._pulse_animation(
                    kwargs.get('color', (0, 255, 0)),
                    kwargs.get('speed', 1.0)
                )
            )
        elif animation_type == 'sparkle':
            self.animation_task = asyncio.create_task(
                self._sparkle_animation(
                    kwargs.get('color', (255, 255, 255)),
                    kwargs.get('density', 0.1)
                )
            )
        
        logger.info(f"Animation '{animation_type}' démarrée")
    
    async def stop_animation(self):
        """Arrête l'animation en cours"""
        self.animation_running = False
        if self.animation_task:
            self.animation_task.cancel()
            try:
                await self.animation_task
            except asyncio.CancelledError:
                pass
            self.animation_task = None
            logger.info("Animation arrêtée")
    
    async def _rainbow_animation(self, speed: float):
        """Animation arc-en-ciel"""
        try:
            hue = 0
            while self.animation_running:
                for i in range(self.num_leds):
                    # Conversion HSV vers RGB simplifiée
                    h = (hue + i * 360 // self.num_leds) % 360
                    r, g, b = self._hsv_to_rgb(h, 255, 255)
                    await self.set_pixel(i, r, g, b)
                
                await self.show()
                hue = (hue + 10) % 360
                await asyncio.sleep(speed)
                
        except asyncio.CancelledError:
            raise
    
    async def _chase_animation(self, color: Tuple[int, int, int], speed: float):
        """Animation de poursuite"""
        try:
            r, g, b = color
            pos = 0
            
            while self.animation_running:
                await self.clear()
                
                # 3 LEDs qui se suivent
                for i in range(3):
                    led_pos = (pos + i) % self.num_leds
                    intensity = 255 - (i * 80)  # Diminuer l'intensité
                    await self.set_pixel(led_pos, 
                                       r * intensity // 255,
                                       g * intensity // 255,
                                       b * intensity // 255)
                
                await self.show()
                pos = (pos + 1) % self.num_leds
                await asyncio.sleep(speed)
                
        except asyncio.CancelledError:
            raise
    
    async def _pulse_animation(self, color: Tuple[int, int, int], speed: float):
        """Animation de pulsation"""
        try:
            r, g, b = color
            brightness = 0
            direction = 1
            
            while self.animation_running:
                intensity = int(brightness)
                await self.fill(r * intensity // 255,
                              g * intensity // 255,
                              b * intensity // 255)
                await self.show()
                
                brightness += direction * 5
                if brightness >= 255:
                    brightness = 255
                    direction = -1
                elif brightness <= 0:
                    brightness = 0
                    direction = 1
                
                await asyncio.sleep(speed / 50)
                
        except asyncio.CancelledError:
            raise
    
    async def _sparkle_animation(self, color: Tuple[int, int, int], density: float):
        """Animation d'étincelles"""
        try:
            import random
            r, g, b = color
            
            while self.animation_running:
                await self.clear()
                
                # Allumer des LEDs aléatoires
                num_sparkles = int(self.num_leds * density)
                for _ in range(num_sparkles):
                    led = random.randint(0, self.num_leds - 1)
                    await self.set_pixel(led, r, g, b)
                
                await self.show()
                await asyncio.sleep(0.1)
                
        except asyncio.CancelledError:
            raise
    
    def _hsv_to_rgb(self, h: int, s: int, v: int) -> Tuple[int, int, int]:
        """Conversion HSV vers RGB (simplifié)"""
        h = h % 360
        s = s / 255.0
        v = v / 255.0
        
        c = v * s
        x = c * (1 - abs(((h / 60) % 2) - 1))
        m = v - c
        
        if 0 <= h < 60:
            r, g, b = c, x, 0
        elif 60 <= h < 120:
            r, g, b = x, c, 0
        elif 120 <= h < 180:
            r, g, b = 0, c, x
        elif 180 <= h < 240:
            r, g, b = 0, x, c
        elif 240 <= h < 300:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
        
        return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
