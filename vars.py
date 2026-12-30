import pygame

#camera width/height?
#TODO: understand why this is the same for window and camera plane..?
WIDTH = 800
HEIGHT = 600

CAMERA_HEIGHT = 2 # "head height" of player
NEAR_PLANE = 0.1  # geometry closer than this (camera space z) gets cut off

#how fast movable objects rotate..? not very well defined
ROTATION_SPEED = 0.5
#how fast movable objects translate.. also not very well defined
MOVE_SPEED = 0.2

FLOOR_SIZE = 100  # how far into the distance the floor lines stretch
FLOOR_DENSITY = 2  # how large the gaps are between floor lines

#reset position key and location
RESET_KEY= pygame.K_r
RESET_LOCAITON=(0,CAMERA_HEIGHT,0)

#tick/fps (set higher for smoother gameplay, lower for better performance)
FRAMES_PS=120
#the amount of ms between physics changes
#1000/fps e.g. 1000/60 for 60 updates per second
FIXED_DT=1000/60.0

GRAVITY_ACCEL = 0.01