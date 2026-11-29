//! A final table: what every player is worth after each way the hand can end.

use crate::domain::icm::{Prizes, Shares};

/// Mystery bounties of a table in buy-ins.
pub struct Bounties {
    /// Mean bounty paid for a knockout.
    mean: f64,
    /// Whether the bounties still to be won count, split by chips.
    future: bool,
}

impl Bounties {
    /// Creates the bounties of a table.
    #[must_use]
    pub const fn new(mean: f64, future: bool) -> Self {
        Self { mean, future }
    }
}

/// Players of a final table in preflop order, the big blind last.
pub struct Table {
    /// Chips of every player before posting.
    stacks: Vec<f64>,
    /// Antes and blinds every player posts.
    posted: Vec<f64>,
    /// Prizes of the places.
    prizes: Prizes,
    /// Bounties of the knockouts.
    bounties: Bounties,
}

impl Table {
    /// Creates a table.
    #[must_use]
    pub const fn new(
        stacks: Vec<f64>,
        posted: Vec<f64>,
        prizes: Prizes,
        bounties: Bounties,
    ) -> Self {
        Self {
            stacks,
            posted,
            prizes,
            bounties,
        }
    }
}

/// Values of the players in buy-ins after the ways a hand ends.
pub trait Outcomes {
    /// Returns the values when everybody folds to a player, who takes what was posted.
    fn steal(&self, taker: usize) -> Vec<f64>;
    /// Returns the values after an all-in of players ranked best first, ties in one group.
    fn allin(&self, ranking: &[Vec<usize>]) -> Vec<f64>;
}

impl Outcomes for Table {
    fn steal(&self, _taker: usize) -> Vec<f64> {
        self.prizes.shares(&vec![0.0; self.posted.len()], &[])
    }

    fn allin(&self, _ranking: &[Vec<usize>]) -> Vec<f64> {
        let unused = if self.bounties.future { 0.0 } else { self.bounties.mean };
        vec![unused; self.stacks.len()]
    }
}

#[cfg(test)]
mod tests {
    use super::{Bounties, Outcomes, Table};
    use crate::domain::icm::Prizes;

    fn table(stacks: &[f64], posted: &[f64], bounty: f64, future: bool) -> Table {
        Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Prizes::new(vec![4.0, 3.0, 2.0]),
            Bounties::new(bounty, future),
        )
    }

    fn three() -> Table {
        table(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.945,
            true,
        )
    }

    fn close(found: &[f64], expected: &[f64]) -> bool {
        found.len() == expected.len()
            && found
                .iter()
                .zip(expected)
                .all(|(one, other)| (one - other).abs() < 1e-9)
    }

    #[test]
    fn steal_takes_what_everybody_posted() {
        let values = three().steal(1);
        assert!(
            close(
                &values,
                &[
                    4.061_677_985_948_478,
                    3.737_027_577_465_006,
                    3.091_294_436_586_516
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn heads_up_winner_takes_the_bounty_of_the_loser() {
        let values =
            table(&[9000.0, 6000.0], &[750.0, 1350.0], 0.945, true).allin(&[vec![0], vec![1]]);
        assert!(close(&values, &[4.945, 3.0]), "{values:?}");
    }

    #[test]
    fn showdown_leaves_the_others_their_chips_behind() {
        let values = three().allin(&[vec![0], vec![2]]);
        assert!(
            close(
                &values,
                &[5.367_731_481_481_482, 3.522_268_518_518_519, 2.0]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn tied_hands_split_the_pot() {
        let values = three().allin(&[vec![0, 2]]);
        assert!(
            close(
                &values,
                &[
                    4.123_405_526_888_655,
                    3.372_653_247_318_852,
                    3.393_941_225_792_492
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn without_bounties_values_are_the_prizes_alone() {
        let values = table(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.0,
            false,
        )
        .steal(2);
        assert!(
            close(
                &values,
                &[
                    3.220_418_848_167_539,
                    2.858_129_006_617_939,
                    2.921_452_145_214_522
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn player_busted_out_of_the_money_wins_nothing() {
        let values = table(
            &[12500.0, 18000.0, 9350.0, 6150.0],
            &[150.0, 150.0, 750.0, 1350.0],
            0.945,
            true,
        )
        .allin(&[vec![0], vec![3]]);
        assert!(
            close(
                &values,
                &[
                    4.965_471_056_031_004,
                    3.885_533_124_248_152,
                    2.983_995_819_720_845,
                    0.0
                ]
            ),
            "{values:?}"
        );
    }
}
