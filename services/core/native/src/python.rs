//! Python extension module `solver`: push/fold at a final table for core.

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

use crate::domain::card::{Card, Numbered};
use crate::domain::cards::{Classes, Grid};
use crate::domain::game::{Choice, Deck, Equilibrium, Spot};
use crate::domain::hrc::{Hrc, Model};
use crate::domain::icm::Prizes;
use crate::domain::seating::Blinds;
use crate::domain::showdown::{Outcome, Runouts, Showdown as Deal};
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
    /// Small blind, big blind and ante.
    blinds: (f64, f64, f64),
    /// Prizes of the places in buy-ins.
    payouts: Vec<f64>,
    /// Mean bounty, and whether the future bounties count.
    bounty: (f64, bool),
}

#[pymethods]
impl HrcTable {
    /// Keeps the table.
    #[new]
    const fn new(
        stacks: Vec<f64>,
        blinds: (f64, f64, f64),
        payouts: Vec<f64>,
        bounty: (f64, bool),
    ) -> Self {
        Self {
            stacks,
            blinds,
            payouts,
            bounty,
        }
    }

    /// Returns the preflop seat of every player in the order of the solver, and the decisions.
    fn __call__(&self, py: Python<'_>) -> PyResult<(Vec<usize>, Vec<Answer>)> {
        let model = Hrc::new(
            self.stacks.clone(),
            Blinds::new(self.blinds.0, self.blinds.1, self.blinds.2),
            Prized::new(
                Prizes::new(self.payouts.clone()),
                Bounties::new(self.bounty.0, self.bounty.1),
            ),
            Deck::new(
                Grid.pairs(),
                Embedded.wins(),
                Embedded.ties(),
                Grid.combos(),
            ),
        );
        let (spot, seats) = model
            .spot()
            .ok_or_else(|| PyValueError::new_err("two players are all-in from posting"))?;
        let decisions = py.detach(|| spot.solve());
        let answers = decisions.iter().map(|decision| {
            (
                decision.key().to_vec(),
                decision.play().to_vec(),
                decision.gain().to_vec(),
                decision.fold(),
            )
        });
        Ok((seats, answers.collect()))
    }
}

/// Adapter: shown hands that Python runs out over the boards still to come.
#[pyclass(frozen)]
struct Showdown {
    /// Two cards of every player, such as `Ah`.
    holes: Vec<(String, String)>,
    /// Cards of the board dealt so far.
    board: Vec<String>,
}

#[pymethods]
impl Showdown {
    /// Keeps the cards.
    #[new]
    const fn new(holes: Vec<(String, String)>, board: Vec<String>) -> Self {
        Self { holes, board }
    }

    /// Returns every outcome: how many players beat each one, with its probability.
    fn __call__(&self, py: Python<'_>) -> PyResult<Vec<Outcome>> {
        let number = |text: &str| {
            Card::new(text)
                .number()
                .ok_or_else(|| PyValueError::new_err(format!("{text} is not a card")))
        };
        let holes = self
            .holes
            .iter()
            .map(|(first, second)| Ok([number(first)?, number(second)?]))
            .collect::<PyResult<Vec<[u8; 2]>>>()?;
        let board = self
            .board
            .iter()
            .map(|card| number(card))
            .collect::<PyResult<Vec<u8>>>()?;
        let deal = Deal::new(holes, board);
        py.detach(|| deal.outcomes()).ok_or_else(|| {
            PyValueError::new_err("a card is dealt twice or the board has more than five")
        })
    }
}

/// Python module `solver` that exports the final tables and the showdowns.
#[pymodule]
mod solver {
    #[pymodule_export]
    use super::{FinalTable, HrcTable, Showdown};
}
