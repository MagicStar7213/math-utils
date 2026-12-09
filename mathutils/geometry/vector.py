from sympy import Mul, acos
from mathutils.matrices.utils import Matrix

class Vector(Matrix):
    """Representation of a vector without reference system. It can be 2D or 3D
    Parameters:
    - x: X coordinate
    - y: Y coordinate
    - z (optional): Z coordinate"""

    def __new__(cls, *coords):
        return super().__new__(cls, len(coords), 1, list(coords))

    def _pretty(self, printer):
        return printer._print_MatrixBase(self.T, lparens='(', rparens=')')

    @property
    def components(self):
        """Returns the vector's coordinates as a tuple"""
        return tuple(self.flat())

    def __mul__(self, other):
        if isinstance(other, Matrix):
            if isinstance(other, Vector):
                return self.to_matrix().dot(other)
            else:
                return self.to_matrix() * other
        else:
            return self.__rmul__(other)

    def __rmul__(self, other):
        if isinstance(other, Matrix):
            if isinstance(other, Vector):
                return self.to_matrix().dot(other)
            else:
                return other * self.to_matrix()
        else:
            return super().__rmul__(other)

    def __pow__(self, other):
        if isinstance(other, Vector):
            return self.cross(other)
        elif other == 2:
            return self.to_matrix().dot(self.to_matrix())
        else:
            raise ValueError('That is not a valid exponent for a vector')

    def __str__(self) -> str:
        return str(self.components)

    def angle_between(self, v: 'Vector'):
        """Returns the angle between the vector and another one, v"""
        return acos((self.dot(v))/Mul(self.norm(),v.norm()))

    def to_matrix(self):
        return Matrix(len(self.components), 1, list(self.components))
