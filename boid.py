import math, pygame, random

class Boid():
    def __init__(self, pos, colour=(79, 110, 224), speed=7, length=15, size=20):
        self.pos = pos
        self.colour = colour    # nice blue
        self.speed = speed
        self.length = length
        self.size = size

        # assign new boid with randomised velocity
        theta = random.uniform(0, 2 * math.pi)
        self.velocity = [math.cos(theta)*self.speed, math.sin(theta)*self.speed]

    
    def _seek(self, target):
        dx = target[0] - self.pos[0]
        dy = target[1] - self.pos[1]
        return dx, dy
    

    def flock(self, boids):
        neighbours = [boid for boid in boids if boid is not self]
        if not neighbours: return

        # Cohesion - steer towards average pos
        xs, ys = zip(*(boid.pos for boid in neighbours))
        avg_x, avg_y = sum(xs) / len(xs), sum(ys) / len(ys)

        self.apply_force(self._seek((avg_x, avg_y)))
    

    def apply_force(self, seek_vector, weight=0.5):
        dx, dy = seek_vector
        magnitude = math.hypot(dx, dy)
        if magnitude == 0: return

        # our normalised vector only contains direction information, we then multiply it by current speed
        velocity_desired = (dx / magnitude * self.speed, dy / magnitude * self.speed)
        steer_x = (velocity_desired[0] - self.velocity[0]) * weight
        steer_y = (velocity_desired[1] - self.velocity[1]) * weight
        self.velocity[0] += steer_x
        self.velocity[1] += steer_y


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