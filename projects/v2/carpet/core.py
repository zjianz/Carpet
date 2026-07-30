
from __future__ import annotations
from typing import List, Generator
import numpy as np

def sim_grid(init_state: List[int], init_height: int = 1) -> Generator:
    height = init_height
    state  = list(init_state)
    length = len(init_state)
    while True:
        yield list(state)
        for x in range(height % 2, length + 1, 2):
            if x == 0:
                state[x] = 1 - state[x]
            elif x == length:
                state[x-1] = 1 - state[x-1]
            else: 
                flip = state[x-1] + state[x] != 1
                if flip:
                    state[x-1] = 1 - state[x-1]
                    state[x]   = 1 - state[x]
        height += 1


def Lissajous_init(nx: int, ny: int) -> List[int]:

    # valiadation
    if np.gcd(nx, ny) != 1:
        raise ValueError(f"Input values {nx} and {ny} must be coprime integers!")

    # constants
    # dx = pow(nx, -1, ny)
    dy = pow(ny, -1, nx)

    # block is filled only if
    # rx == q (mod 2 * nx)
    # ry == q (mod 2 * ny)
    # where 
    # rx = x or 2 * nx + 1 - x
    # ry = y or 2 * ny + 1 - y
    # 0 < q < 2 * nx * ny and q is odd

    # with CRT we can solve q with x,y and dx, dy
    # 1. get rx and ry depends on parity
    # 2. q = [(ry - 1) * dx * nx + (rx - 1) * dy * ny + 1] % (2 * nx * ny)

    x  = np.arange(1, nx + 1)
    rx = np.where(x & 1, x, 2 * nx + 1 - x)
    q  = ((rx - 1) * dy * ny + 1) % (2 * nx * ny)
    result = np.where(q <= nx * ny, 1, 0)
    return result


if __name__ == "__main__":
    nx = 91
    ny = 96
    print(nx, ny)
    init_state = Lissajous_init(nx, ny)
    gen = sim_grid(init_state)
    def parse_char(indicator, sign):
        if indicator == 0:
            return " "
        if indicator == 1:
            if sign % 2 == 1:
                return "/"
            else:
                return "\\"
            
    for i, state in enumerate(gen):
        print("".join([parse_char(state[k], i + k) for k in range(len(state))]))
        if i >= ny * 2:
            break