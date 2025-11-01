import random

import pygame

from behaviours import Behaviour, PredatorBehaviour


class Boid:
    def set_attributes_from_behaviour(self):
        # however, the below attributes are behaviour-dependent. New behaviours MUST redefine these attributes
        self.weight_separation = getattr(self.behaviour, "weight_separation")
        self.colour = getattr(self.behaviour, "colour")
        self.speed = getattr(self.behaviour, "speed")
        self.length = getattr(self.behaviour, "length")
        self.size = getattr(self.behaviour, "size")

        # assign new boid with randomised velocity
        # assigned here since velocity depends on speed, and speed depends on behaviour
        theta = random.uniform(0, 360)
        self.velocity: pygame.Vector2 = pygame.Vector2()
        self.velocity.from_polar((self.speed, theta))

    def __init__(self, pos: list[int], behaviour: Behaviour):
        # the below attributes are defined for ALL boids.
        self.pos: pygame.Vector2 = pygame.Vector2(pos)
        self.acceleration: pygame.Vector2 = pygame.Vector2(0, 0)
        self.behaviour: Behaviour = behaviour
        self.weight_cohesion: float = random.uniform(0.01, 0.05)
        self.weight_alignment: float = random.uniform(0.01, 0.05)
        # below behaviours are behaviour-dependent
        self.set_attributes_from_behaviour()

    def update(self, boids: list["Boid"]):
        forces: list[pygame.Vector2] = self.behaviour.update(self, boids)
        for force in forces:
            self.apply_force(force)

        self.velocity += self.acceleration
        # enforce max speed
        if self.velocity.length() > self.speed:
            self.velocity.scale_to_length(self.speed)

    def apply_force(self, force: pygame.Vector2):
        if force.length_squared() > 0:
            self.acceleration += force

    def move(self, WIDTH, HEIGHT):
        """Changes boid's position by its current velcoity. It is therefore recommended to call after update()method.
        Takes width and height of the window for screen wrapping purposes"""
        self.pos += self.velocity
        # wrap boids around the screen
        self.pos.x %= WIDTH
        self.pos.y %= HEIGHT
        self.acceleration.update(0, 0)

    def draw(self, surface):
        # if the vector has no direction, it cannot be normalised. it is just a point. handle this for safety
        if self.velocity.length_squared() == 0:
            return

        # now we create our unit vectors ux, uy
        ux, uy = self.velocity.normalize()
        # this allows us to draw our arrows the same length, regardless of the vector given. we only care about direction

        # draw arrow
        tip = (self.pos.x + ux * self.length, self.pos.y + uy * self.length)
        verticy1 = (
            tip[0] - ux * self.size - uy * self.size / 2,
            tip[1] - uy * self.size + ux * self.size / 2,
        )
        verticy2 = (
            tip[0] - ux * self.size + uy * self.size / 2,
            tip[1] - uy * self.size - ux * self.size / 2,
        )

        pygame.draw.polygon(surface, self.colour, [tip, verticy1, self.pos, verticy2])

    def convert_to_predator(self):
        self.behaviour = PredatorBehaviour()
        self.set_attributes_from_behaviour()
