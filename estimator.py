import mmh3
import math


class HyperLogLog:

    _ALPHA = {16: 0.673, 32: 0.697, 64: 0.709}

    def __init__(self, b=10):
        self.b = b
        self.m = 1 << b
        self.registers = bytearray(self.m)
        self.alpha = self._ALPHA.get(self.m, 0.7213 / (1.0 + 1.079 / self.m))

    def _rho(self, value, bits):
        if value == 0:
            return bits + 1
        return bits - value.bit_length() + 1

    def add(self, item):
        h = mmh3.hash(str(item), signed=False)
        bucket = h >> (32 - self.b)
        w = h & ((1 << (32 - self.b)) - 1)
        rank = self._rho(w, 32 - self.b)
        if rank > self.registers[bucket]:
            self.registers[bucket] = rank

    def cardinality(self):
        m = self.m
        raw = self.alpha * m * m / sum(2.0 ** -r for r in self.registers)

        if raw <= 2.5 * m:
            zeros = self.registers.count(0)
            if zeros:
                return round(m * math.log(m / zeros))

        if raw <= (1 << 32) / 30:
            return round(raw)

        return round(-(1 << 32) * math.log(1.0 - raw / (1 << 32)))

    def memory_bytes(self):
        return self.m