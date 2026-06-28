import pygame
import random


class Enemy:

    def __init__(self, x, y):

        self.rect = pygame.Rect(
            x, y,
            20, 20
        )

        self.color = (255, 50, 100)  # NEON_RED
        self.glow_color = (255, 120, 120)

        # Velocity-based smooth movement
        self.vel_x = 0
        self.vel_y = 0
        self.normal_acceleration = 0.6
        self.chase_acceleration = 1.2
        self.normal_max_speed = 2.5   # Increased from 2
        self.chase_max_speed = 5.0    # Increased from 3.5
        self.friction = 0.85

        self.direction = random.choice(
            ["up", "down", "left", "right"]
        )

        self.move_timer = 0
        self.stuck_timer = 0
        self.last_position = self.rect.copy()
        
        # AI Learning attributes
        self.player_history = []
        self.max_history = 15  # Increased history for better learning
        self.prediction_strength = 1.5  # How much to weight predictions

    def move(self, walls, player):

        old_enemy = self.rect.copy()

        # ==========================
        # SMART AI - Learn player patterns
        # ==========================
        self.player_history.append((player.rect.x, player.rect.y))
        if len(self.player_history) > self.max_history:
            self.player_history.pop(0)

        # ==========================
        # DISTANCE TO PLAYER
        # ==========================
        distance_x = player.rect.x - self.rect.x
        distance_y = player.rect.y - self.rect.y

        distance = (
            abs(distance_x)
            + abs(distance_y)
        )

        # ==========================
        # INTELLIGENT CHASE (Smooth & Clever)
        # ==========================
        if distance < 420:  # Increased detection range
            
            # Determine if we should chase
            acceleration = self.chase_acceleration
            max_speed = self.chase_max_speed

            # Predict player movement based on history
            pred_x = player.rect.x
            pred_y = player.rect.y
            
            if len(self.player_history) > 5:
                # Calculate player velocity from history
                history_index = min(5, len(self.player_history) - 1)
                prev_x = self.player_history[-history_index - 1][0] if len(self.player_history) > history_index else player.rect.x
                prev_y = self.player_history[-history_index - 1][1] if len(self.player_history) > history_index else player.rect.y
                
                vel_x = (player.rect.x - prev_x) / max(1, history_index)
                vel_y = (player.rect.y - prev_y) / max(1, history_index)
                
                # Predict future position with weighted calculation
                pred_x = player.rect.x + (vel_x * self.prediction_strength * 3)
                pred_y = player.rect.y + (vel_y * self.prediction_strength * 3)

            distance_x = pred_x - self.rect.x
            distance_y = pred_y - self.rect.y

            # Smooth acceleration-based chase
            if abs(distance_x) > 5:
                target_vel = max_speed if distance_x > 0 else -max_speed
                self.vel_x += (target_vel - self.vel_x) * acceleration * 0.3
                self.vel_x = max(-max_speed, min(max_speed, self.vel_x))
            else:
                self.vel_x *= self.friction

            if abs(distance_y) > 5:
                target_vel = max_speed if distance_y > 0 else -max_speed
                self.vel_y += (target_vel - self.vel_y) * acceleration * 0.3
                self.vel_y = max(-max_speed, min(max_speed, self.vel_y))
            else:
                self.vel_y *= self.friction

        # ==========================
        # INTELLIGENT PATROL (Smooth)
        # ==========================
        else:

            acceleration = self.normal_acceleration
            max_speed = self.normal_max_speed

            self.move_timer += 1

            # Change direction intelligently with smoother transitions
            if self.move_timer > 120:
                self.direction = random.choice([
                    "up", "down", "left", "right"
                ])
                self.move_timer = 0

            # Apply smooth velocity-based movement
            if self.direction == "up":
                self.vel_y = max(self.vel_y - acceleration, -max_speed)
                self.vel_x *= self.friction
            elif self.direction == "down":
                self.vel_y = min(self.vel_y + acceleration, max_speed)
                self.vel_x *= self.friction
            elif self.direction == "left":
                self.vel_x = max(self.vel_x - acceleration, -max_speed)
                self.vel_y *= self.friction
            elif self.direction == "right":
                self.vel_x = min(self.vel_x + acceleration, max_speed)
                self.vel_y *= self.friction

        # ==========================
        # APPLY VELOCITY & COLLISION
        # ==========================
        # Move on X axis
        self.rect.x += self.vel_x
        collision_x = False
        for wall in walls:
            if self.rect.colliderect(wall):
                collision_x = True
                self.rect.x = old_enemy.x
                self.vel_x = 0
                break

        # Move on Y axis
        self.rect.y += self.vel_y
        collision_y = False
        for wall in walls:
            if self.rect.colliderect(wall):
                collision_y = True
                self.rect.y = old_enemy.y
                self.vel_y = 0
                break

        # Change direction if hit wall
        if collision_x or collision_y:
            self.direction = random.choice([
                "up", "down", "left", "right"
            ])
            self.move_timer = 0

        # Detect if stuck and force direction change
        self.stuck_timer += 1
        if self.stuck_timer > 150:
            if self.rect.x == self.last_position[0] and self.rect.y == self.last_position[1]:
                self.direction = random.choice([
                    "up", "down", "left", "right"
                ])
                self.vel_x = 0
                self.vel_y = 0
            self.stuck_timer = 0
            self.last_position = (self.rect.x, self.rect.y)

    def draw(self, screen):
        # Draw glow effect
        for radius in [14, 10, 6]:
            glow_surface = pygame.Surface((self.rect.width + radius * 2, self.rect.height + radius * 2))
            glow_surface.fill((0, 0, 0))
            glow_surface.set_colorkey((0, 0, 0))
            glow_color = tuple(int(c * 0.3) for c in self.glow_color)
            pygame.draw.circle(glow_surface, glow_color, (self.rect.width // 2 + radius, self.rect.height // 2 + radius), radius)
            screen.blit(glow_surface, (self.rect.x - radius, self.rect.y - radius))
        
        # Draw main enemy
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
        
        # Draw AI indicator
        center_x = self.rect.x + self.rect.width // 2
        center_y = self.rect.y + self.rect.height // 2
        pygame.draw.circle(screen, (255, 100, 150), (center_x, center_y), 4)