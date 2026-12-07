//! Python extension module `solver`: push/fold at a final table for core.

use std::num::{NonZeroU32, NonZeroUsize};
use std::sync::Arc;

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

use crate::domain::card::{Card, Numbered};
use crate::domain::cards::CLASSES;
use crate::domain::cards::{Classes, Grid};
use crate::domain::game::{Choice, Decision, Deck, Equilibrium, Spot};
use crate::domain::hrc::{Hrc, Model};
use crate::domain::icm::Prizes;
use crate::domain::outcomes::{DeadTables, Tables, Tabulated};
use crate::domain::overcalls::{Overcalls, ThreeWay as Triples};
use crate::domain::play::{Game, Overcalling, PushFold};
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
        let spot = self.spot();
        Answers::new(py.detach(|| spot.solve())).tuples()
    }
}

impl FinalTable {
    /// Returns the spot of the table, the first player forced to play when all-in from posting.
    fn spot(&self) -> Spot {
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
        Spot::new(table, deck, forced)
    }
}

/// Decisions of a solution, as Python sees them.
struct Answers {
    /// Decisions in the order of the solution.
    decisions: Vec<Decision>,
}

impl Answers {
    /// Keeps the decisions.
    const fn new(decisions: Vec<Decision>) -> Self {
        Self { decisions }
    }

    /// Returns every decision as its key, plays, gains and the value of folding.
    fn tuples(self) -> Vec<Answer> {
        self.decisions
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

/// Adapter: a final table where the players behind a call may overcall, by the outcome tables.
#[pyclass(frozen)]
struct OvercallTable {
    /// Spot of the table.
    table: Py<FinalTable>,
    /// Outcome tables of 3-way all-ins.
    tables: Py<ThreeWay>,
}

#[pymethods]
impl OvercallTable {
    /// Keeps the table and the outcome tables.
    #[new]
    const fn new(table: Py<FinalTable>, tables: Py<ThreeWay>) -> Self {
        Self { table, tables }
    }

    /// Returns the shoves, the calls, then the overcalls, each with its values.
    fn __call__(&self, py: Python<'_>) -> Vec<Answer> {
        let spot = self.table.get().spot();
        let tables = self.tables.get().tables.as_ref();
        Answers::new(py.detach(|| Overcalls::new(spot, tables).solve())).tuples()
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
        self.solved(py, |deck| Arc::new(PushFold::new(deck)))
    }
}

impl HrcTable {
    /// Returns the seats and the decisions of the hand played in the game made from the cards.
    fn solved(
        &self,
        py: Python<'_>,
        game: impl FnOnce(Deck) -> Arc<dyn Game>,
    ) -> PyResult<(Vec<usize>, Vec<Answer>)> {
        let model = Hrc::new(
            self.stacks.clone(),
            Blinds::new(self.blinds.0, self.blinds.1, self.blinds.2),
            Prized::new(
                Prizes::new(self.payouts.clone()),
                Bounties::new(self.bounty.0, self.bounty.1),
            ),
            game(Deck::new(
                Grid.pairs(),
                Embedded.wins(),
                Embedded.ties(),
                Grid.combos(),
            )),
        );
        let (spot, seats) = model
            .spot()
            .ok_or_else(|| PyValueError::new_err("two players are all-in from posting"))?;
        let decisions = py.detach(|| spot.solve());
        Ok((seats, Answers::new(decisions).tuples()))
    }
}

/// Adapter: a table of the HRC model where players may overcall, in the hand and in the next ones.
#[pyclass(frozen)]
struct OvercallHrcTable {
    /// Stacks, blinds, prizes and bounty of the table.
    table: Py<HrcTable>,
    /// Outcome tables of 3-way all-ins.
    tables: Py<ThreeWay>,
}

#[pymethods]
impl OvercallHrcTable {
    /// Keeps the table and the outcome tables.
    #[new]
    const fn new(table: Py<HrcTable>, tables: Py<ThreeWay>) -> Self {
        Self { table, tables }
    }

    /// Returns the preflop seat of every player in the order of the solver, and the decisions.
    fn __call__(&self, py: Python<'_>) -> PyResult<(Vec<usize>, Vec<Answer>)> {
        let tables = Arc::clone(&self.tables.get().tables);
        self.table
            .get()
            .solved(py, |deck| Arc::new(Overcalling::new(deck, tables)))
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

/// Adapter: the outcome tables of 3-way all-ins that Python reads from their files.
#[pyclass(frozen)]
struct ThreeWay {
    /// Tables of the orders and of the ties, shared by the games that play with them.
    tables: Arc<Triples>,
}

#[pymethods]
impl ThreeWay {
    /// Reads the orders and the ties, float32 numbers in bytes, the first class slowest.
    #[new]
    fn new(orders: &[u8], ties: &[u8]) -> PyResult<Self> {
        Bytes { orders, ties }.tables().map(|tables| Self {
            tables: Arc::new(tables),
        })
    }
}

/// Outcome tables as float32 numbers in bytes: the orders, then the three ties one after another.
struct Bytes<'bytes> {
    /// Orders of the three hands.
    orders: &'bytes [u8],
    /// Ties for best, for last and of all three.
    ties: &'bytes [u8],
}

impl Bytes<'_> {
    /// Returns the tables read from the bytes, or an error if they do not hold every three classes.
    fn tables(&self) -> PyResult<Triples> {
        let floats = |bytes: &[u8]| -> Vec<f32> {
            let (fours, _) = bytes.as_chunks::<4>();
            fours.iter().map(|four| f32::from_le_bytes(*four)).collect()
        };
        let cells = CLASSES * CLASSES * CLASSES;
        let (orders, ties) = (floats(self.orders), floats(self.ties));
        if orders.len() != cells || ties.len() != 3 * cells {
            return Err(PyValueError::new_err(
                "the tables do not have every three classes",
            ));
        }
        let blocks: Vec<Vec<f32>> = ties.chunks(cells).map(<[f32]>::to_vec).collect();
        let [best, last, all] = <[Vec<f32>; 3]>::try_from(blocks)
            .map_err(|_| PyValueError::new_err("the ties are not three tables"))?;
        Ok(Triples::new([orders, best, last, all]))
    }
}

/// Adapter: the outcome tables of 3-way all-ins that Python writes down.
#[pyclass(frozen)]
struct Outcomes {
    /// Run-outs of every three classes.
    samples: u32,
    /// Seed of the run-outs.
    seed: u64,
    /// Threads that build the tables.
    threads: usize,
}

#[pymethods]
impl Outcomes {
    /// Keeps the run-outs, the seed and the threads.
    #[new]
    const fn new(samples: u32, seed: u64, threads: usize) -> Self {
        Self {
            samples,
            seed,
            threads,
        }
    }

    /// Returns the orders and the ties as float64 numbers in bytes, the first class slowest.
    fn __call__<'py>(&self, py: Python<'py>) -> PyResult<Laid<'py>> {
        self.laid(py, |samples, seed, threads| {
            Tables::new(CLASSES, samples, seed, threads)
        })
    }

    /// Returns what a dead card of every rank changes in heads-up equities and ties, as bytes.
    fn dead<'py>(&self, py: Python<'py>) -> PyResult<Laid<'py>> {
        self.laid(py, |samples, seed, threads| {
            DeadTables::new(Tables::new(CLASSES, samples, seed, threads))
        })
    }
}

/// Two tables as float64 numbers in bytes.
type Laid<'py> = (Bound<'py, PyBytes>, Bound<'py, PyBytes>);

impl Outcomes {
    /// Returns the two halves of tables built from the run-outs, the seed and the threads.
    fn laid<'py, T: Tabulated + Sync>(
        &self,
        py: Python<'py>,
        built: impl FnOnce(NonZeroU32, u64, NonZeroUsize) -> T,
    ) -> PyResult<Laid<'py>> {
        let samples = NonZeroU32::new(self.samples)
            .ok_or_else(|| PyValueError::new_err("samples must be positive"))?;
        let threads = NonZeroUsize::new(self.threads)
            .ok_or_else(|| PyValueError::new_err("threads must be positive"))?;
        let tables = built(samples, self.seed, threads);
        let (first, second) = py.detach(|| tables.tables());
        let bytes = |numbers: &[f64]| -> Vec<u8> {
            numbers
                .iter()
                .flat_map(|number| number.to_le_bytes())
                .collect()
        };
        Ok((
            PyBytes::new(py, &bytes(&first)),
            PyBytes::new(py, &bytes(&second)),
        ))
    }
}

/// Python module `solver` that exports the final tables, the showdowns and the outcome tables.
#[pymodule]
mod solver {
    #[pymodule_export]
    use super::{
        FinalTable, HrcTable, Outcomes, OvercallHrcTable, OvercallTable, Showdown, ThreeWay,
    };
}
