# Boids Evolution

A playful Python simulation of boids with predator-prey dynamics. Start with some prey and 1 predator. The predator chases prey, turning them into predators. Eventually, all boids are predators! I call this "Zomboids".

## What I learned

- Composition over inheritance for flexible behavior.
- Polymorphism for shared interfaces between prey and predator.

## How to run

- Install pygame in a venv
`pip install pygame`
- Run the main.py file
`python3 mian.py`

## To do

- Add a reset option
- Add user configurable options, eg. speed of Predators to Prey; Turn Predators on/off

![The beginning of the simulation](images/screenshot1.png)

![The end of the simulation, where all boids are predators](images/screenshot2.png)
