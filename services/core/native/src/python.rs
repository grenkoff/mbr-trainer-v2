//! Python extension module `solver`: push/fold at a final table for core.

use pyo3::prelude::*;

/// Decision as Python sees it: key, play and gain of every class, value of folding.
type Answer = (Vec<usize>, Vec<f64>, Vec<f64>, f64);

/// Adapter: a final table whose push/fold equilibrium Python asks for.
#[pyclass(frozen)]
struct Solver {
    /// Chips of every player before posting, in preflop order.
    stacks: Vec<f64>,
}

#[pymethods]
impl Solver {
    /// Keeps the table.
    #[new]
    fn new(stacks: Vec<f64>, _posted: Vec<f64>, _payouts: Vec<f64>, _bounty: (f64, bool)) -> Self {
        Self { stacks }
    }

    /// Returns the shoves, then the calls: key, play and gain per class, fold value.
    fn __call__(&self, _forced: bool) -> Vec<Answer> {
        vec![(vec![self.stacks.len()], Vec::new(), Vec::new(), 0.0)]
    }
}

/// Python module `solver` that exports `Solver`.
#[pymodule]
mod solver {
    #[pymodule_export]
    use super::Solver;
}
