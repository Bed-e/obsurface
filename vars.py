import pygame

WIDTH = 800
HEIGHT = 600

CAMERA_HEIGHT = 2
NEAR_PLANE = 0.1  # geometry closer than this (camera space z) gets cut off

ROTATION_SPEED = 0.05
MOVE_SPEED = 0.01

FLOOR_SIZE = 100  # how far into the distance the floor lines stretch
FLOOR_DENSITY = 2  # how large the gaps are between floor lines

RESET_KEY= pygame.K_r
RESET_LOCAITON=(0,CAMERA_HEIGHT,0)