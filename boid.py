import math, pygame
from behaviours import *


class Boid():
    def set_attributes_from_behaviour(self):
        if isinstance(self.behaviour, PreyBehaviour):
            self.colour = (79, 110, 224)   # nice blue
            self.speed = 5
            self.length = 15
            self.size = 20
        else:
            self.colour = (255,0,0)     # aggressive red
            self.speed = 12
            self.length = 20
            self.size = 25

        # assign new boid with randomised velocity
        theta = random.uniform(0, 2 * math.pi)
        self.velocity = [math.cos(theta)*self.speed, math.sin(theta)*self.speed]


    def __init__(self, pos, behaviour):
        self.pos = pos
        self.behaviour = behaviour
        self.set_attributes_from_behaviour()
        

    def update(self, boids):
        self.behaviour.update(self, boids)


    def _apply_force(self, vector_desired, weight):
        dx, dy = vector_desired
        magnitude = math.hypot(dx, dy)
        if magnitude == 0: return

        # our normalised vector only contains direction information, we then multiply it by current speed
        velocity_desired = (dx / magnitude * self.speed, dy / magnitude * self.speed)
        steer_x = (velocity_desired[0] - self.velocity[0]) * weight
        steer_y = (velocity_desired[1] - self.velocity[1]) * weight
        self.velocity[0] += steer_x
        self.velocity[1] += steer_y

        # enforce max speed
        speed = math.hypot(self.velocity[0], self.velocity[1])
        if speed > self.speed:
            self.velocity[0] = (self.velocity[0]/speed) * self.speed
            self.velocity[1] = (self.velocity[1]/speed) * self.speed


    def move(self, WIDTH, HEIGHT):
        self.pos[0] += self.velocity[0]
        self.pos[1] += self.velocity[1]
        # wrap boids around the screen
        self.pos[0] %= WIDTH
        self.pos[1] %= HEIGHT


    def draw(self, surface):
        # unpack direction vector and compute its length with Pythagorean Theorem
        dx, dy = self.velocity
        magnitude = math.hypot(dx, dy)
        # if the vector has no direction, it cannot be normalised. it is just a point. handle this for safety
        if magnitude == 0: return

        # now we create our unit vectors ux, uy
        ux, uy = dx / magnitude, dy / magnitude
        # this allows us to draw our arrows the same length, regardless of the vector given. we only care about direction

        # draw arrow
        tip = (self.pos[0] + ux * self.length, self.pos[1] + uy * self.length)
        verticy1 = (tip[0] - ux * self.size - uy * self.size / 2,
                    tip[1] - uy * self.size + ux * self.size / 2)
        verticy2 = (tip[0] - ux * self.size + uy * self.size / 2,
                    tip[1] - uy * self.size - ux * self.size / 2)
        
        pygame.draw.polygon(surface, self.colour, [tip, verticy1, self.pos, verticy2])

    
    def convert_to_predator(self):
        self.behaviour = PredatorBehaviour()
        self.set_attributes_from_behaviour()