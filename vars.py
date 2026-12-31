import pygame

#camera width/height?
#TODO: understand why this is the same for window and camera plane..?
WIDTH = 800
HEIGHT = 600

DEFAULT_FOCAL_LENGTH = 1000

CAMERA_HEIGHT = 2 # "head height" of player
NEAR_PLANE = 0.1  # geometry closer than this (camera space z) gets cut off

#how fast the camera rotates in different directions
CAMERA_YAW_SPEED = 1
CAMERA_PITCH_SPEED = 0.5
#camera doesn't currently roll
#CAMERA_ROLL_SPEED = #

#how fast movable objects translate.. not very well defined
MOVE_SPEED = 0.2
#TODO: redefine above to be camera specific or add another var

FLOOR_SIZE = 100  # how far into the distance the floor lines stretch
FLOOR_DENSITY = 10  # how large the gaps are between floor lines
FADE_DISTANCE = 200 # how far away the floor turns dark

#reset position key and location
RESET_KEY= pygame.K_r
RESET_LOCAITON=(0,CAMERA_HEIGHT,0)

#tick/fps (set higher for smoother gameplay, lower for better performance)
FRAMES_PS=60

#the amount of ms between physics changes
#1000/fps e.g. 1000/60 for 60 updates per second
FIXED_DT=1000/60

#how much gravity adds to subtracts from vertical velocity each tick
GRAVITY_ACCEL = 0.015
# GLIDING_GRAVITY=0.02

#how much velocity is dampened by the ground after walking ceases
GROUND_FRICITON = 0.183

AIR_FRICTION = 0

# the amount of normal walking speed the user is able to apply to themself while they are in the air
# i.e. player can control their movement in the air, but it is only partially controlled
AIR_CTRL_RATIO= 0.06
# e.g. acr = 1 -> same x,z control in air as ground, 
#      acr = 0 -> player has no affect on x,z motion in air with wasd

GLIDER_ORTHO_RESISTANCE= 0.4
GLIDING_DRAG = 0.001


XHAIR_SIZE = 20
XHAIR_COLOR = (150,255,80)
XHAIR_THICKNESS = 1