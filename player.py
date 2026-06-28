import pygame


class Player:
    def __init__(self, x, y):
        self.width = 18
        self.height = 18
        self.rect = pygame.Rect(
            x, y,
            self.width,
            self.height
        )

        # Velocity-based movement for smooth motion
        self.vel_x = 0
        self.vel_y = 0
        self.acceleration = 0.8  # How quickly to reach max speed
        self.max_speed = 5.5     # Maximum movement speed (increased from 4)
        self.friction = 0.9      # Deceleration when no input
        
        self.color = (0, 150, 255)  # NEON_BLUE
        self.glow_color = (100, 200, 255)

    def move(self, keys, walls):
        """Smooth velocity-based movement"""
        
        # Apply acceleration based on input
        if keys[pygame.K_LEFT]:
            self.vel_x = max(self.vel_x - self.acceleration, -self.max_speed)
        elif keys[pygame.K_RIGHT]:
            self.vel_x = min(self.vel_x + self.acceleration, self.max_speed)
        else:
            # Apply friction when no input
            self.vel_x *= self.friction

        if keys[pygame.K_UP]:
            self.vel_y = max(self.vel_y - self.acceleration, -self.max_speed)
        elif keys[pygame.K_DOWN]:
            self.vel_y = min(self.vel_y + self.acceleration, self.max_speed)
        else:
            # Apply friction when no input
            self.vel_y *= self.friction

        # Apply velocity with smooth movement
        old_position = self.rect.copy()
        
        # Move on X axis
        self.rect.x += self.vel_x
        if self._check_collision(walls):
            self.rect.x = old_position.x
            self.vel_x = 0  # Stop velocity on wall collision
        
        # Move on Y axis
        self.rect.y += self.vel_y
        if self._check_collision(walls):
            self.rect.y = old_position.y
            self.vel_y = 0  # Stop velocity on wall collision

    def _check_collision(self, walls):
        """Check if current position collides with any wall"""
        for wall in walls:
            if self.rect.colliderect(wall):
                return True
        return False

    def draw(self, screen):
        # Draw glow effect
        for radius in [12, 8, 4]:
            glow_surface = pygame.Surface((self.rect.width + radius * 2, self.rect.height + radius * 2))
            glow_surface.fill((0, 0, 0))
            glow_surface.set_colorkey((0, 0, 0))
            glow_color = tuple(int(c * 0.4) for c in self.glow_color)
            pygame.draw.circle(glow_surface, glow_color, (self.rect.width // 2 + radius, self.rect.height // 2 + radius), radius)
            screen.blit(glow_surface, (self.rect.x - radius, self.rect.y - radius))
        
        # Draw main player
        pygame.draw.rect(
            screen,
            self.color,
            self.rect,
            border_radius=5
        )
        # Draw outline
        pygame.draw.rect(
            screen,
            self.glow_color,
            self.rect,
            2,
            border_radius=5
        )
        
        # Draw center dot
        center_x = self.rect.x + self.rect.width // 2
        center_y = self.rect.y + self.rect.height // 2
        pygame.draw.circle(screen, (255, 255, 255), (center_x, center_y), 3)