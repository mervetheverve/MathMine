"""Feedback UI - short celebration popups. Coaching lives in the crafting tray."""
import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_UI_SUCCESS,
)


class FeedbackUI:
    """Displays a popup that fades on its own."""

    def __init__(self):
        self.font = pygame.font.SysFont('arial', 20)
        self.font_big = pygame.font.SysFont('arial', 28, bold=True)
        self.font_small = pygame.font.SysFont('arial', 16)
        self.active = False
        self.feedback = None
        self.timer = 0
        self.duration = 120  # frames (2 seconds at 60fps)

    def show(self, feedback_data):
        """Show feedback popup."""
        self.feedback = feedback_data
        self.active = True
        self.duration = 150 if feedback_data.detail else 90
        self.timer = self.duration

    def update(self):
        """Update timer. Returns True while active."""
        if self.active:
            self.timer -= 1
            if self.timer <= 0:
                self.active = False
                self.feedback = None
        return self.active

    def handle_event(self, event):
        """Handle clicks to dismiss feedback early."""
        if not self.active:
            return
        if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
            self.timer = min(self.timer, 15)  # quick fade

    def draw(self, surface):
        """Draw the feedback popup."""
        if not self.active or not self.feedback:
            return

        # Fade alpha
        alpha = min(255, self.timer * 8)

        panel_w, panel_h = 460, 150
        panel_x = (SCREEN_WIDTH - panel_w) // 2
        panel_y = (SCREEN_HEIGHT - panel_h) // 2 - 40

        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel_surf.fill((*COLOR_UI_SUCCESS, min(230, alpha)))
        pygame.draw.rect(panel_surf, COLOR_UI_SUCCESS,
                         pygame.Rect(0, 0, panel_w, panel_h), 3,
                         border_radius=12)

        msg = self.font_big.render(self.feedback.message, True, (255, 255, 255))
        panel_surf.blit(msg, ((panel_w - msg.get_width()) // 2, 26))
        detail = self.font.render(self.feedback.detail, True, (255, 255, 255))
        panel_surf.blit(detail, ((panel_w - detail.get_width()) // 2, 70))

        # Dismiss hint
        dismiss = self.font_small.render('Click or press any key to continue',
                                         True, (235, 255, 240))
        panel_surf.blit(dismiss,
                        ((panel_w - dismiss.get_width()) // 2, panel_h - 30))

        surface.blit(panel_surf, (panel_x, panel_y))
