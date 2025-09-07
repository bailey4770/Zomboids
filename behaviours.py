import math, random, pygame


class Behaviour:
    def _vector_to(self, boid, target: pygame.Vector2):
        """
        Returns the vector difference between the target and boid pos.
        Must be normalised. Contains both direction and magnitude information.
        """
        return target - boid.pos
    

    def flock(self, boid, neighbours, separation_weight=random.uniform(0.05, 0.1)):
        """
        Handles cohesion, alignment, and separation flocking behaviours.
        Included in base class to allow inheritance to both Predator and Prey
        """
        avg_pos = pygame.Vector2(0,0)
        avg_vel = pygame.Vector2(0,0)
        vector_separation = pygame.Vector2(0,0)
        separation_distance = 50

        for neighbour in neighbours:
            # Cohesion - steer towards average pos
            avg_pos += neighbour.pos

            # Alignment - match neighbours velocities
            avg_vel += neighbour.velocity

            # Separation - steer away from neighbours
            offset = boid.pos - neighbour.pos
            distance = offset.length()  # vector2 method instead of math.hypot
            if 0 < distance < separation_distance:
                vector_separation += offset / (distance**2)

        length = len(neighbours)
        # Cohesion application
        avg_pos /= length
        boid._apply_force(self._vector_to(boid, avg_pos), \
                          weight=random.uniform(0.01, 0.05))
        # Alignment application
        avg_vel /= length
        boid._apply_force(avg_vel, weight=random.uniform(0.01, 0.05))
        # Separation application
        boid._apply_force(vector_separation, \
                          separation_weight)


class PreyBehaviour(Behaviour):
    def update(self, boid, boids):
        neighbours = [b for b in boids if b is not boid]
        friends = [n for n in neighbours if isinstance(n.behaviour, PreyBehaviour)]

        if friends:
            self.flock(boid, friends)
        if neighbours:
            self._avoid_predators(boid, neighbours)
    
    
    def _avoid_predators(self, boid, neighbours):
        vector_escape = pygame.Vector2(0,0)

        for neighbour in neighbours:
            if isinstance(neighbour.behaviour, PreyBehaviour): continue

            offset = boid.pos - neighbour.pos
            distance = offset.length()

            if 0 <= distance < 150:
                vector_escape += offset
        
        boid._apply_force(vector_escape, weight=0.5)


class PredatorBehaviour(Behaviour):
    def update(self, boid, boids):
        prey, distance = self._find_prey(boid, boids)
        neighbours = [b for b in boids if b is not boid and isinstance(b.behaviour, PredatorBehaviour)]

        if prey:
            if distance < 10:
                prey.convert_to_predator()
            elif distance < 200:
                offset = prey.pos - boid.pos
                boid._apply_force(offset, weight=0.7)
        if neighbours:
            self.flock(boid, neighbours, separation_weight=0.1)

    
    def _find_prey(self, boid, boids):
        closest = None
        closest_distance = math.inf

        for other in boids:
            if isinstance(other.behaviour, PredatorBehaviour): continue
            offset = boid.pos - other.pos
            distance = offset.length()

            if distance < closest_distance:
                closest = other
                closest_distance = distance

        return closest, closest_distance