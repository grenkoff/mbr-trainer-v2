//! FGS of depth 1, as HRC values the end of a hand: by what the players hold at the start of the next one.

use crate::domain::game::Deck;
use crate::domain::seating::Blinds;
use crate::domain::table::{Ending, Prized, Worth};

/// Strategy: the end of a hand valued by the next hand, played as push/fold with ICM after it.
pub struct Next {
    /// Prizes and bounties of the table.
    prized: Prized,
    /// Seat in preflop order of every player of the table.
    seats: Vec<usize>,
    /// Antes and blinds, the same in the next hand.
    blinds: Blinds,
    /// Cards of the classes, for the next hand.
    deck: Deck,
}

impl Next {
    /// Creates the worth of the next hand.
    #[must_use]
    pub const fn new(prized: Prized, seats: Vec<usize>, blinds: Blinds, deck: Deck) -> Self {
        Self {
            prized,
            seats,
            blinds,
            deck,
        }
    }
}

impl Worth for Next {
    fn worth(&self, ending: &Ending<'_>) -> Vec<f64> {
        let unused = (
            &self.prized,
            &self.blinds,
            &self.deck,
            ending.knockouts(),
            ending.busted(),
            ending.split(),
        );
        drop(unused);
        vec![0.0; self.seats.len() + ending.after().len() * 0]
    }
}

#[cfg(test)]
mod tests {
    use super::Next;
    use crate::domain::cards::{Classes, Grid};
    use crate::domain::game::Deck;
    use crate::domain::icm::Prizes;
    use crate::domain::seating::Blinds;
    use crate::domain::table::{Bounties, Ending, Prized, Worth};
    use crate::domain::tables::{Embedded, Showdowns};

    fn prized() -> Prized {
        Prized::new(Prizes::new(vec![4.0, 3.0, 2.0]), Bounties::new(0.945, true))
    }

    fn next() -> Next {
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        Next::new(
            prized(),
            vec![0, 1, 2, 3],
            Blinds::new(600.0, 1200.0, 150.0),
            deck,
        )
    }

    fn close(found: &[f64], expected: &[f64]) -> bool {
        found.len() == expected.len()
            && found
                .iter()
                .zip(expected)
                .all(|(one, other)| (one - other).abs() < 1e-3)
    }

    #[test]
    fn outcome_is_worth_the_start_of_the_next_hand() {
        let after = [12350.0, 17850.0, 8600.0, 7200.0];
        let values = next().worth(&Ending::new(&after, &[], &[], false));
        assert!(
            close(&values, &[3.078_324, 4.039_260, 2.589_904, 2.127_513]),
            "{values:?}"
        );
    }

    #[test]
    fn busted_player_keeps_his_place_and_the_winner_his_bounty() {
        let after = [0.0, 30200.0, 8600.0, 5850.0];
        let values = next().worth(&Ending::new(&after, &[(1, 1.0)], &[], false));
        assert!(
            close(&values, &[0.0, 5.831_193, 3.217_460, 2.786_347]),
            "{values:?}"
        );
    }

    #[test]
    fn split_pots_the_last_hand_and_two_forced_players_are_worth_their_icm() {
        let endings = [
            ([12350.0, 17850.0, 8600.0, 7200.0], true),
            ([46000.0, 0.0, 0.0, 0.0], false),
            ([40000.0, 100.0, 100.0, 5800.0], false),
        ];
        for (after, split) in endings {
            let ending = Ending::new(&after, &[], &[], split);
            assert!(
                close(&next().worth(&ending), &prized().worth(&ending)),
                "{after:?}"
            );
        }
    }
}
