Documentation coverage {#coverage}
======================

@htmlonly
<div id="coverage-summary">Run <code>python3 tools/build.py</code> to measure documentation coverage.</div>
@endhtmlonly

## What the numbers mean

The build compares the Python declarations in `main.py` and `pbl4_g2/` with Doxygen's XML and HTML output. It checks files, classes, methods, module-level functions, parameters and documented return values. It also checks class and instance attributes and module constants. Methods include constructors and private helpers. Parameters exclude the implicit receiver (`self` or `cls`).

A return description is required for a function that explicitly returns a value. Nested functions such as `add_side` belong to the enclosing function and appear in the source browser. Coverage measures the presence of documentation. Reviewing the accuracy of each description and testing the physical projectors are separate tasks.
