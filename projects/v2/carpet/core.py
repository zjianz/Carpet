
from __future__ import annotations
from typing import List, Generator, Iterable
import numpy as np
from numpy.typing import NDArray

class Cellular:
    def __init__(self, init_state: Iterable[np.bool_], offset: int = 0):
        self.state : NDArray[np.bool_] = np.asarray(init_state, dtype=np.bool_, copy=True)
        self.offset: int = offset
        self.len   : int = self.state.shape[0]

        assert offset in [0,1], f"offset {offset} should be 0 or 1"

    def evolve(self):
        left   = self.state[self.offset:-1:2]
        right  = self.state[self.offset+1::2]
        tmp    = left.copy()

        left[:]  = ~right
        right[:] = ~tmp

        if self.offset == 1:
            self.state[0] ^= True
        if (self.len & 1) != self.offset:
            self.state[-1] ^= True
        self.offset ^= 1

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
    cell = Cellular(init_state)
    def parse_char(indicator, sign):
        if not indicator:
            return " "
        else:
            if sign % 2 == 1:
                return "/"
            else:
                return "\\"
            
    for i in range(2 * ny):
        print("".join([parse_char(cell.state[k], i + k) for k in range(cell.len)]))
        cell.evolve()