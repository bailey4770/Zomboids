import math, random


class Behaviour:
    def _vector_to(self, boid, target):
        """
        Returns the vector difference between the target and boid pos.
        Must be normalised. Contains both direction and magnitude information.
        """
        dx = target[0] - boid.pos[0]
        dy = target[1] - boid.pos[1]
        return dx, dy
    

    def flock(self, boid, neighbours, separation_weight=random.uniform(0.05, 0.1)):
        """
        Handles cohesion, alignment, and separation flocking behaviours.
        Included in base class to allow inheritance to both Predator and Prey
        """
        avg_x, avg_y = 0, 0
        avg_vx, avg_vy = 0, 0
        vector_separation = [0.0, 0.0]
        separation_distance = 50

        for neighbour in neighbours:
            # Cohesion - steer towards average pos
            avg_x += neighbour.pos[0]
            avg_y += neighbour.pos[1]

            # Alignment - match neighbours velocities
            avg_vx += neighbour.velocity[0]
            avg_vy += neighbour.velocity[1]

            # Separation - steer away from neighbours
            dx = boid.pos[0] - neighbour.pos[0]
            dy = boid.pos[1] - neighbour.pos[1]
            distance = math.hypot(dx, dy)
            if 0 < distance < separation_distance:
                vector_separation[0] += dx / distance**2
                vector_separation[1] += dy / distance**2

        length = len(neighbours)
        # Cohesion application
        avg_x /= length
        avg_y /= length
        boid._apply_force(self._vector_to(boid, (avg_x, avg_y)), \
                          weight=random.uniform(0.01, 0.05))
        # Alignment application
        avg_vx /= length
        avg_vy /= length
        boid._apply_force((avg_vx, avg_vy), weight=random.uniform(0.01, 0.05))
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
        vector_escape = [0.0, 0.0]

        for neighbour in neighbours:
            if isinstance(neighbour.behaviour, PreyBehaviour): continue
            dx = boid.pos[0] - neighbour.pos[0]
            dy = boid.pos[1] - neighbour.pos[1]

            distance = math.hypot(dx, dy)
            if 0 <= distance < 150:
                vector_escape[0] += dx
                vector_escape[1] += dy
        
        boid._apply_force(vector_escape, weight=0.5)


class PredatorBehaviour(Behaviour):
    def update(self, boid, boids):
        prey, distance = self._find_prey(boid, boids)
        neighbours = [b for b in boids if b is not boid and isinstance(b.behaviour, PredatorBehaviour)]

        if prey:
            if distance < 10:
                prey.convert_to_predator()
            elif distance < 200:
                dx, dy = prey.pos[0] - boid.pos[0], prey.pos[1] - boid.pos[1]
                boid._apply_force((dx, dy), weight=0.7)
        if neighbours:
            self.flock(boid, neighbours, separation_weight=0.1)

    
    def _find_prey(self, boid, boids):
        closest = None
        closest_distance = math.inf

        for other in boids:
            if isinstance(other.behaviour, PredatorBehaviour): continue
            dx = boid.pos[0] - other.pos[0]
            dy = boid.pos[1] - other.pos[1]
            distance = math.hypot(dx, dy)

            if distance < closest_distance:
                closest = other
                closest_distance = distance

        return closest, closest_distance