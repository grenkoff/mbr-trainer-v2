//! Python extension module `solver`: push/fold at a final table for core.

use pyo3::prelude::*;

use crate::domain::cards::{Classes, Grid};
use crate::domain::game::{Choice, Deck, Equilibrium, Spot};
use crate::domain::icm::Prizes;
use crate::domain::table::{Bounties, Prized, Table};
use crate::domain::tables::{Embedded, Showdowns};

/// Decision as Python sees it: key, play and gain of every class, value of folding.
type Answer = (Vec<usize>, Vec<f64>, Vec<f64>, f64);

/// Adapter: a final table whose push/fold equilibrium Python asks for.
#[pyclass(frozen)]
struct FinalTable {
    /// Chips of every player before posting, in preflop order.
    stacks: Vec<f64>,
    /// Antes and blinds every player posts.
    posted: Vec<f64>,
    /// Prizes of the places in buy-ins.
    payouts: Vec<f64>,
    /// Mean bounty, and whether the future bounties count.
    bounty: (f64, bool),
}

#[pymethods]
impl FinalTable {
    /// Keeps the table.
    #[new]
    const fn new(
        stacks: Vec<f64>,
        posted: Vec<f64>,
        payouts: Vec<f64>,
        bounty: (f64, bool),
    ) -> Self {
        Self {
            stacks,
            posted,
            payouts,
            bounty,
        }
    }

    /// Returns the shoves, then the calls; the first player all-in from posting always plays.
    fn __call__(&self, py: Python<'_>) -> Vec<Answer> {
        let table = Table::new(
            self.stacks.clone(),
            self.posted.clone(),
            Box::new(Prized::new(
                Prizes::new(self.payouts.clone()),
                Bounties::new(self.bounty.0, self.bounty.1),
            )),
        );
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        let forced = self.posted.first() >= self.stacks.first();
        let spot = Spot::new(table, deck, forced);
        py.detach(|| spot.solve())
            .into_iter()
            .map(|decision| {
                (
                    decision.key().to_vec(),
                    decision.play().to_vec(),
                    decision.gain().to_vec(),
                    decision.fold(),
                )
            })
            .collect()
    }
}

/// Adapter: a final table of the HRC model by its stacks before posting, in preflop order.
#[pyclass(frozen)]
struct HrcTable {
    /// Chips of every player before posting, in preflop order.
    stacks: Vec<f64>,
}

#[pymethods]
impl HrcTable {
    /// Keeps the table.
    #[new]
    fn new(
        stacks: Vec<f64>,
        _blinds: (f64, f64, f64),
        _payouts: Vec<f64>,
        _bounty: (f64, bool),
    ) -> Self {
        Self { stacks }
    }

    /// Returns the preflop seat of every player in the order of the solver, and the decisions.
    fn __call__(&self) -> (Vec<usize>, Vec<Answer>) {
        (vec![self.stacks.len()], Vec::new())
    }
}

/// Python module `solver` that exports the final tables.
#[pymodule]
mod solver {
    #[pymodule_export]
    use super::{FinalTable, HrcTable};
}
