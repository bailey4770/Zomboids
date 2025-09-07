import math, random, pygame
from behaviours import *

COLOURS = {
    "prey": (79, 110, 224),   # nice blue
    "predator": (255,0,0),     # aggressive red
}


class Boid():
    def set_attributes_from_behaviour(self):
        if isinstance(self.behaviour, PreyBehaviour):
            self.weight_separation = random.uniform(0.05, 0.1)
            self.colour = COLOURS["prey"]
            self.speed = 5
            self.length = 15
            self.size = 20
        else:
            self.weight_separation = 0.1
            self.colour = COLOURS["predator"]
            self.speed = 12
            self.length = 20
            self.size = 25

        # assign new boid with randomised velocity
        theta = random.uniform(0, 2 * math.pi)
        self.velocity = pygame.Vector2(math.cos(theta)*self.speed, \
                                       math.sin(theta)*self.speed)


    def __init__(self, pos, behaviour):
        self.pos = pygame.Vector2(pos)
        self.acceleration = pygame.Vector2(0, 0)
        self.behaviour = behaviour
        self.weight_cohesion = random.uniform(0.01, 0.05)
        self.weight_alignment = random.uniform(0.01, 0.05)

        self.set_attributes_from_behaviour()
        

    def update(self, boids):
        forces = self.behaviour.update(self, boids)
        for force in forces:
            self.apply_force(force)

        self.velocity += self.acceleration
        # enforce max speed
        if self.velocity.length() > self.speed:
            self.velocity.scale_to_length(self.speed)

        
    def apply_force(self, force):
        if force.length_squared() > 0:
            self.acceleration += force


    def move(self, WIDTH, HEIGHT):
        self.pos += self.velocity
        # wrap boids around the screen
        self.pos.x %= WIDTH
        self.pos.y %= HEIGHT
        self.acceleration.update(0,0)


    def draw(self, surface):
        # if the vector has no direction, it cannot be normalised. it is just a point. handle this for safety
        if self.velocity.length_squared() == 0: return

        # now we create our unit vectors ux, uy
        ux, uy = self.velocity.normalize()
        # this allows us to draw our arrows the same length, regardless of the vector given. we only care about direction

        # draw arrow
        tip = (self.pos.x + ux * self.length, self.pos.y + uy * self.length)
        verticy1 = (tip[0] - ux * self.size - uy * self.size / 2,
                    tip[1] - uy * self.size + ux * self.size / 2)
        verticy2 = (tip[0] - ux * self.size + uy * self.size / 2,
                    tip[1] - uy * self.size - ux * self.size / 2)
        
        pygame.draw.polygon(surface, self.colour, [tip, verticy1, self.pos, verticy2])

    
    def convert_to_predator(self):
        self.behaviour = PredatorBehaviour()
        self.set_attributes_from_behaviour()