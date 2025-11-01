import pygame
import sys
import random
from boid import Boid
from behaviours import PredatorBehaviour, PreyBehaviour


pygame.init()
clock = pygame.time.Clock()
# set up window
WIDTH, HEIGHT = 900, 500
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Boid Simulation")


prey_count = 30
boids = [
    Boid(
        [random.randint(0, WIDTH), random.randint(0, HEIGHT)], behaviour=PreyBehaviour()
    )
    for _ in range(prey_count)
]
predator_count = 1
boids.extend(
    [
        Boid([WIDTH // 2, HEIGHT // 2], behaviour=PredatorBehaviour())
        for _ in range(predator_count)
    ]
)

running = True
while running:
    # must handle window closing
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    WINDOW.fill((30, 30, 30))

    for boid in boids:
        boid.update(boids)
        boid.move(WIDTH, HEIGHT)
        boid.draw(WINDOW)

    # update display every tick
    pygame.display.flip()

    # cap frame rate
    clock.tick(60)

# safely quite pygame
pygame.quit()
sys.exit()
