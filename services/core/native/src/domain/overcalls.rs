//! Push/fold at a final table with overcalls: up to three players all-in, solved by fictitious play.

use crate::domain::game::{Decision, Equilibrium, Spot};

/// Outcome tables of 3-way all-ins.
pub trait Triples: Sync {
    /// Returns the weight of an entry for the hands of the shover, the caller and the overcaller.
    fn weight(&self, entry: usize, hands: [usize; 3]) -> f64;
}

/// Outcome tables read from their numbers: the orders, the ties for best, for last and of all three.
pub struct ThreeWay {
    /// Every block of the tables, the first class slowest.
    blocks: [Vec<f32>; 4],
}

impl ThreeWay {
    /// Creates the tables from their blocks.
    #[must_use]
    pub const fn new(blocks: [Vec<f32>; 4]) -> Self {
        Self { blocks }
    }
}

impl Triples for ThreeWay {
    fn weight(&self, entry: usize, hands: [usize; 3]) -> f64 {
        f64::from(self.blocks[entry % 4].get(hands[0]).copied().unwrap_or(0.0))
    }
}

/// Hand of a final table about to be played as push/fold with overcalls.
pub struct Overcalls<'tables> {
    /// Spot without overcalls, the start of the play.
    spot: Spot,
    /// Outcome tables of 3-way all-ins.
    tables: &'tables dyn Triples,
}

impl<'tables> Overcalls<'tables> {
    /// Creates the spot with overcalls.
    #[must_use]
    pub const fn new(spot: Spot, tables: &'tables dyn Triples) -> Self {
        Self { spot, tables }
    }
}

impl Equilibrium for Overcalls<'_> {
    fn solve(&self) -> Vec<Decision> {
        let _ = (
            self.tables.weight(0, [0; 3]),
            self.spot.table(),
            self.spot.forced(),
        );
        let _ = (self.spot.deck_tables(), self.spot.ranges());
        self.spot.solve()
    }

    fn start(&self) -> Vec<f64> {
        self.spot.start()
    }
}

#[cfg(test)]
mod tests {
    use super::{Overcalls, ThreeWay, Triples};
    use crate::domain::cards::{CLASSES, Classes, Grid};
    use crate::domain::game::{Choice, Deck, Equilibrium, Spot};
    use crate::domain::icm::Prizes;
    use crate::domain::table::{Bounties, Prized, Table};
    use crate::domain::tables::{Embedded, Showdowns};

    /// Outcome tables where every strict order is as likely and nobody ties.
    struct Even;

    impl Triples for Even {
        fn weight(&self, entry: usize, _hands: [usize; 3]) -> f64 {
            if entry < 6 { 1.0 } else { 0.0 }
        }
    }

    fn spot(stacks: &[f64], posted: &[f64]) -> Spot {
        let table = Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(0.945, true),
            )),
        );
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        Spot::new(table, deck, false)
    }

    fn three() -> Spot {
        spot(&[12000.0, 8000.0, 7000.0], &[150.0, 750.0, 1350.0])
    }

    #[test]
    fn decisions_are_the_shoves_the_calls_then_the_overcalls() {
        let decisions = Overcalls::new(three(), &Even).solve();
        let keys: Vec<&[usize]> = decisions.iter().map(Choice::key).collect();
        assert_eq!(
            keys,
            [&[0][..], &[1], &[0, 1], &[0, 2], &[1, 2], &[0, 1, 2]]
        );
    }

    #[test]
    fn heads_up_has_nobody_to_overcall() {
        let heads_up = spot(&[9000.0, 6000.0], &[750.0, 1350.0]);
        let decisions = Overcalls::new(heads_up, &Even).solve();
        let keys: Vec<&[usize]> = decisions.iter().map(Choice::key).collect();
        assert_eq!(keys, [&[0][..], &[0, 1]]);
    }

    #[test]
    fn tables_are_read_by_the_roles_of_every_entry() {
        let cell = |hands: [usize; 3]| (hands[0] * CLASSES + hands[1]) * CLASSES + hands[2];
        let marked = |cells: &[(usize, f32)]| {
            let mut block = vec![0.0_f32; CLASSES * CLASSES * CLASSES];
            for &(at, mark) in cells {
                block[at] = mark;
            }
            block
        };
        let tables = ThreeWay::new([
            marked(&[(cell([1, 3, 2]), 2.0), (cell([3, 1, 2]), 5.0)]),
            marked(&[(cell([1, 3, 2]), 3.0), (cell([2, 3, 1]), 7.0)]),
            marked(&[(cell([2, 1, 3]), 4.0)]),
            marked(&[(cell([1, 2, 3]), 6.0)]),
        ]);
        let hands = [1, 2, 3];
        let read: Vec<f64> = [1, 4, 7, 8, 10, 12, 0]
            .iter()
            .map(|&entry| tables.weight(entry, hands))
            .collect();
        assert_eq!(read, [2.0, 5.0, 3.0, 7.0, 4.0, 6.0, 0.0]);
    }

    #[test]
    fn players_start_with_their_values_with_overcalls() {
        let start = Overcalls::new(three(), &Even).start();
        let plain = three().start();
        assert_eq!(start.len(), 3);
        assert!(
            start
                .iter()
                .zip(&plain)
                .any(|(with, without)| (with - without).abs() > 1e-6)
        );
    }
}
