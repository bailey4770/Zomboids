import math
import random
from abc import ABC, abstractmethod

import pygame

SEPARATION_DISTANCE = 50
PREDATOR_AVOID_RADIUS = 150
PREDATOR_CHASE_RADIUS = 200

COLOURS = {
    "prey": (79, 110, 224),  # nice blue
    "predator": (255, 0, 0),  # aggressive red
    "error": (255, 255, 0),
}


class Behaviour(ABC):
    """
    Abstract behaviour for boids. Defines flocking logic shared between
    prey and predators.
    """

    required_attrs = ["weight_separation", "colour", "speed", "length", "size"]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for attr in cls.required_attrs:
            if not hasattr(cls, attr):
                raise TypeError(f"{cls.__name__} must define attribute {attr}")

    """abstract method for update defines a method that MUST be redefined by children of this class.
    Otherwise, the python interpreter will throw an error. The LSP should probably throw an error too?"""

    @abstractmethod
    def update(self, boid, boids) -> list[pygame.Vector2]:
        pass

    def _vector_to(self, boid, target: pygame.Vector2):
        """
        Returns the vector difference between the target and boid pos.
        Must be normalised. Contains both direction and magnitude information.
        """
        return target - boid.pos

    def _calc_force(self, boid, force, weight) -> pygame.Vector2:
        if force.length_squared() == 0:
            return pygame.Vector2(0, 0)

        # our normalised vector only contains direction information, we then multiply it by current speed
        velocity_desired = force.normalize() * boid.speed
        return (velocity_desired - boid.velocity) * weight

    def flock(self, boid, neighbours):
        """
        Handles cohesion, alignment, and separation flocking behaviours.
        """
        forces = []
        avg_pos = pygame.Vector2(0, 0)
        avg_vel = pygame.Vector2(0, 0)
        vector_separation = pygame.Vector2(0, 0)

        for neighbour in neighbours:
            # Cohesion - steer towards average pos
            avg_pos += neighbour.pos

            # Alignment - match neighbours velocities
            avg_vel += neighbour.velocity

            # Separation - steer away from neighbours
            offset = boid.pos - neighbour.pos
            distance = offset.length()  # vector2 method instead of math.hypot
            if 0 < distance < SEPARATION_DISTANCE:
                vector_separation += offset / (distance**2)

        length = len(neighbours)
        if length > 0:
            # Cohesion application
            avg_pos /= length
            forces.append(
                self._calc_force(
                    boid, self._vector_to(boid, avg_pos), weight=boid.weight_cohesion
                )
            )
            # Alignment application
            avg_vel /= length
            forces.append(self._calc_force(boid, avg_vel, weight=boid.weight_alignment))
            # Separation application
            forces.append(
                self._calc_force(boid, vector_separation, weight=boid.weight_separation)
            )

        return forces


class PreyBehaviour(Behaviour):
    """
    Abstract behaviour for Prey boids. Defines the update loop for an individual
    and logic to avoid predators.
    """

    weight_separation: float = random.uniform(0.05, 0.1)
    colour: tuple[int, int, int] = COLOURS["prey"]
    speed: int = 5
    length: int = 15
    size: int = 20

    def update(self, boid, boids):
        forces = []
        neighbours = [b for b in boids if b is not boid]
        friends = [n for n in neighbours if isinstance(n.behaviour, PreyBehaviour)]

        if friends:
            forces.extend(self.flock(boid, friends))
        if neighbours:
            forces.append(self._avoid_predators(boid, neighbours))

        return forces

    def _avoid_predators(self, boid, neighbours):
        vector_escape = pygame.Vector2(0, 0)

        for neighbour in neighbours:
            if isinstance(neighbour.behaviour, PreyBehaviour):
                continue

            offset = boid.pos - neighbour.pos
            distance = offset.length()

            if 0 <= distance < PREDATOR_AVOID_RADIUS:
                vector_escape += offset

        return self._calc_force(boid, vector_escape, weight=0.5)


class PredatorBehaviour(Behaviour):
    """Abstract behaviour for predator boids. Defines the update loop for an
    individual and logic to hunt prey.
    """

    weight_separation = 0.1
    colour = COLOURS["predator"]
    speed = 12
    length = 20
    size = 25

    def update(self, boid, boids):
        forces = []
        prey, distance = self._find_prey(boid, boids)
        neighbours = [
            b
            for b in boids
            if b is not boid and isinstance(b.behaviour, PredatorBehaviour)
        ]

        if prey:
            if distance < 10:
                prey.convert_to_predator()
            elif distance < PREDATOR_CHASE_RADIUS:
                offset = prey.pos - boid.pos
                forces.append(self._calc_force(boid, offset, weight=0.7))
        if neighbours:
            forces.extend(self.flock(boid, neighbours))

        return forces

    def _find_prey(self, boid, boids):
        closest = None
        closest_distance = math.inf

        for other in boids:
            if isinstance(other.behaviour, PredatorBehaviour):
                continue

            offset = boid.pos - other.pos
            distance = offset.length()

            if distance < closest_distance:
                closest = other
                closest_distance = distance

        return closest, closest_distance
