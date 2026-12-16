# All calculations "behind the scene"

import numpy as np
import parameters as par
import experimental_data as exp
from parameters import GRAVITY

# Calculating rolling deceleration
def rolling_deceleration(crr):
    return crr * GRAVITY

# Calculating average velocity
def average_velocity(velocities):
    return np.mean(velocities)

# Velocity at first sensor
def first_sensor_velocity(v_avg, a_r, measurement_interval):
    return v_avg + (a_r * measurement_interval) / (2 * v_avg)

# Initial velocity calulcation
def initial_velocity(v1, a_r, first_sensor_position):
    return np.sqrt(v1 ** 2 + 2 * a_r * first_sensor_position)

# Determining calibration coefficient
def calibration_coefficient(v_ref, reference_angle_deg):
    reference_angle_rad = np.deg2rad(reference_angle_deg)
    return v_ref ** 2 / (1 - np.cos(reference_angle_rad))

# Calculating initial cart velocity
def velocity_from_angle(angle_deg, k):
    angle_rad = np.deg2rad(angle_deg)
    return np.sqrt(k * (1 - np.cos(angle_rad)))

# Stopping distance without breaking
def free_stopping_distance(v0, a_r):
    return v0 ** 2 / (2 * a_r)

# Braking deceleration for different configurations
def braking_deceleration(configuration, mu_k, crr, front_load_fraction):
    rear_load_fraction = 1 - front_load_fraction

    # Checking for different configuration
    if configuration == 'front':
        return GRAVITY * (front_load_fraction * mu_k + rear_load_fraction * crr)
    elif configuration == 'rear':
        return GRAVITY * (rear_load_fraction * mu_k + front_load_fraction * crr)
    elif configuration == 'both':
        return GRAVITY * mu_k
    else:
        raise ValueError("Bro that breaking mechanism doesn't exist???")

# Calculating braking activation position
def braking_position(target_distance, v0, a_b, a_r):
    return (2 * a_b * target_distance - v0 ** 2) / (2 * (a_b - a_r) )

# Wing nut rotations required
def wheel_rotations(x_b, wheel_diameter):
    return x_b / (np.pi * wheel_diameter)

# Wing nut gap required
def wing_nut_gap(rotations, thread_pitch):
    return rotations * thread_pitch

# Maximum braking position in meters
def maximum_braking_position(max_nut_travel, thread_pitch, wheel_diameter):
    max_rotations = max_nut_travel / thread_pitch
    return max_rotations * np.pi * wheel_diameter

# Rotation angle in degrees needed after completing N rotations
def remaining_rotation_angle(rotations):
    full_rotations = np.floor(rotations)
    return (rotations - full_rotations) * 360

# Minimum stopping distance
def minimum_stopping_distance(v0, a_b):
    return v0 ** 2 / (2 * a_b)

# Check if the configuration provided is actually feasible and can provide needed results
def check_feasibility(target_distance, free_distance, minimum_distance, nut_gap, max_nut_travel):
    if target_distance > free_distance:
        return False, 'Insufficient launch velocity'
    elif target_distance < minimum_distance:
        return False, 'Insufficient braking capability'
    elif nut_gap < 0:
        return False, 'Negative wing nut gap required'
    elif nut_gap > max_nut_travel:
        return False, 'Insufficient wing nut travel'
    else:
        return True, 'Configuration is feasible'

# Check if the inputs are valid
def validate_inputs(target_distance, angle_deg, crr, mu_k, front_load_fraction,
                    wheel_diameter, thread_pitch, max_nut_travel):
    if target_distance <= 0:
        raise ValueError('Target distance must be greater than zero.')
    
    if angle_deg <= 0 or angle_deg > 180:
        raise ValueError('Bro that is not an available angle (0 - 180)')

    if crr <= 0:
        raise ValueError('Not good rolling friction')
    
    if mu_k <= crr:
        raise ValueError('Kinetic friction has to be greater than rolling coefficient')

    if front_load_fraction <= 0 or front_load_fraction >= 1:
        raise ValueError('Load fraction is not valid')

    if wheel_diameter <= 0:
        raise ValueError('Where the wheels at??')

    if thread_pitch <= 0:
        raise ValueError('Where the thread pitch at??')

    if max_nut_travel <= 0:
        raise ValueError('Nut travel is below 0')

# Calculating results
def calculate_results(target_distance, angle_deg, configuration, crr, mu_k):
    validate_inputs(target_distance, angle_deg, crr, mu_k, par.FRONT_LOAD_FRACTION, par.WHEEL_DIAMETER, par.THREAD_PITCH, par.MAX_NUT_TRAVEL)

    a_r = rolling_deceleration(crr)
    v_avg = average_velocity(exp.MEASURED_VELOCITIES)
    v1 = first_sensor_velocity(v_avg, a_r, par.MEASUREMENT_INTERVAL)
    v_ref = initial_velocity(v1, a_r, par.FIRST_SENSOR_POSITION)
    k = calibration_coefficient(v_ref, par.REFERENCE_ANGLE_DEG)
    v0 = velocity_from_angle(angle_deg, k)
    d_free = free_stopping_distance(v0, a_r)
    a_b = braking_deceleration(configuration, mu_k, crr, par.FRONT_LOAD_FRACTION)
    d_min = minimum_stopping_distance(v0, a_b)
    x_b = braking_position(target_distance, v0, a_b, a_r)
    rotations = wheel_rotations(x_b, par.WHEEL_DIAMETER)
    nut_gap = wing_nut_gap(rotations, par.THREAD_PITCH)
    max_position = maximum_braking_position(par.MAX_NUT_TRAVEL, par.THREAD_PITCH, par.WHEEL_DIAMETER)

    feasible, message = check_feasibility(target_distance, d_free, d_min, nut_gap, par.MAX_NUT_TRAVEL)

    if feasible:
        full_rotations = np.floor(rotations)
        remaining_angle = remaining_rotation_angle(rotations)
        remaining_travel = par.MAX_NUT_TRAVEL - nut_gap
    else:
        full_rotations = None
        remaining_angle = None
        remaining_travel = None

    return {
        "rolling_deceleration": a_r,
        "average_velocity": v_avg,
        "first_sensor_velocity": v1,
        "reference_velocity": v_ref,
        "calibration_coefficient": k,
        "initial_velocity": v0,
        "free_stopping_distance": d_free,
        "braking_deceleration": a_b,
        "minimum_stopping_distance": d_min,
        "braking_position": x_b,
        "rotations": rotations,
        "wing_nut_gap": nut_gap,
        "maximum_braking_position": max_position,
        "full_rotations": full_rotations,
        "remaining_angle": remaining_angle,
        "remaining_travel": remaining_travel,
        "feasible": feasible,
        "message": message
    }