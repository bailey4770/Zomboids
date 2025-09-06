import pygame, sys, random
from boid import Boid


pygame.init()
clock = pygame.time.Clock()
# set up window
WIDTH, HEIGHT = 800, 600
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Boid Simulation")


boid_count = 20
boids = [Boid([random.randint(0, WIDTH), random.randint(0, HEIGHT)]) for _ in range(boid_count)]

running = True
while running:
    # must handle window closing
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    WINDOW.fill((30, 30, 30))
    
    # mouse_pos = pygame.mouse.get_pos()
    for boid in boids:
        boid.flock(boids)
        boid.move(WIDTH, HEIGHT)
        boid.draw(WINDOW)

    # update display every tick
    pygame.display.flip()

    # cap frame rate
    clock.tick(60)

# safely quite pygame
pygame.quit()
sys.exit()