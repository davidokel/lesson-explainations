"""A square split into two congruent triangles. No LaTeX required."""

from manim import RIGHT, UP, Create, Line, Polygon, Scene, Square


class Halves(Scene):
    def construct(self):
        square = Square(side_length=4, color="#FFD55E")
        self.play(Create(square))
        a, b, c, _ = square.get_vertices()
        self.play(Create(Line(a, c)))
        half = Polygon(a, b, c, color="#AFF1D5", fill_opacity=0.9)
        self.play(half.animate.shift(0.5 * (UP + RIGHT)), run_time=1)
        self.wait()
