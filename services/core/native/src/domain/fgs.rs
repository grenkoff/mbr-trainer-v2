//! FGS of depth 1, as HRC values the end of a hand: by what the players hold at the start of the next one.

use std::sync::Arc;

use crate::domain::play::Game;
use crate::domain::seating::{Arrangement, Blinds, Placed, Seating};
use crate::domain::table::{Ending, Prized, Table, Worth};

/// Strategy: the end of a hand valued by the next hand, played in the game of the model with ICM after it.
pub struct Next {
    /// Prizes and bounties of the table.
    prized: Prized,
    /// Seat in preflop order of every player of the table.
    seats: Vec<usize>,
    /// Antes and blinds, the same in the next hand.
    blinds: Blinds,
    /// Game of the next hand.
    game: Arc<dyn Game>,
}

impl Next {
    /// Creates the worth of the next hand.
    #[must_use]
    pub const fn new(
        prized: Prized,
        seats: Vec<usize>,
        blinds: Blinds,
        game: Arc<dyn Game>,
    ) -> Self {
        Self {
            prized,
            seats,
            blinds,
            game,
        }
    }
}

impl Worth for Next {
    fn worth(&self, ending: &Ending<'_>) -> Vec<f64> {
        let after = ending.after();
        let alive = after.iter().filter(|&&chips| chips > 0.0).count();
        let next = if ending.split() || alive < 2 {
            None
        } else {
            self.next(after)
        };
        let Some(next) = next else {
            return self.prized.worth(ending);
        };
        let mut values = self.prized.places(after, ending.busted());
        for (player, value) in values.iter_mut().enumerate() {
            if after[player] > 0.0 {
                *value = next[player];
            }
        }
        for &(winner, share) in ending.knockouts() {
            values[winner] = share.mul_add(self.prized.bounty(), values[winner]);
        }
        values
    }
}

impl Next {
    /// Returns what every player holds at the start of the next hand, or nothing when it does not fit.
    fn next(&self, after: &[f64]) -> Option<Vec<f64>> {
        let preflop = self.rotated(after);
        let arranged = Seating::new(
            preflop.iter().map(|&player| after[player]).collect(),
            self.blinds,
        )
        .arranged()?;
        let order: Vec<usize> = arranged.order().iter().map(|&seat| preflop[seat]).collect();
        let table = Table::new(
            order.iter().map(|&player| after[player]).collect(),
            arranged.posted().to_vec(),
            Box::new(self.prized.fewer(order.len())),
        );
        let start = self.game.equilibrium(table, arranged.forced()).start();
        let mut values = vec![0.0; self.seats.len()];
        for (&player, value) in order.iter().zip(start) {
            values[player] = value;
        }
        Some(values)
    }

    /// Returns the players still in, in the preflop order of the next hand: the button moves on.
    fn rotated(&self, after: &[f64]) -> Vec<usize> {
        let players = self.seats.len();
        let mut by_seat = vec![0; players];
        for (player, &seat) in self.seats.iter().enumerate() {
            by_seat[seat] = player;
        }
        let button = players.saturating_sub(3);
        let mut around: Vec<usize> = (1..=players)
            .map(|step| by_seat[(button + step) % players])
            .filter(|&player| after[player] > 0.0)
            .collect();
        let blinds = 3.min(around.len()) % around.len();
        around.rotate_left(blinds);
        around
    }
}

#[cfg(test)]
mod tests {
    use std::sync::Arc;

    use super::Next;
    use crate::domain::cards::{CLASSES, Classes, Grid};
    use crate::domain::game::Deck;
    use crate::domain::icm::Prizes;
    use crate::domain::overcalls::ThreeWay;
    use crate::domain::play::{Overcalling, PushFold};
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
            Arc::new(PushFold::new(deck)),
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

    #[test]
    fn next_hand_is_played_in_the_game_of_the_model() {
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        let cells = CLASSES * CLASSES * CLASSES;
        let tables = ThreeWay::new(std::array::from_fn(|block| {
            vec![if block == 0 { 1.0 } else { 0.0 }; cells]
        }));
        let blinds = Blinds::new(600.0, 1200.0, 150.0);
        let plain = Next::new(
            prized(),
            vec![0, 1, 2],
            blinds,
            Arc::new(PushFold::new(deck.clone())),
        );
        let overcalling = Next::new(
            prized(),
            vec![0, 1, 2],
            blinds,
            Arc::new(Overcalling::new(deck, Arc::new(tables))),
        );
        let after = [12000.0, 8000.0, 7000.0];
        let ending = Ending::new(&after, &[], &[], false);
        let values = overcalling.worth(&ending);
        assert!(!close(&values, &plain.worth(&ending)), "{values:?}");
        assert!(
            close(&values, &[4.060_267, 3.550_579, 3.279_153]),
            "{values:?}"
        );
    }

    #[test]
    fn next_hand_of_two_players_is_heads_up() {
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        let three = Next::new(
            prized(),
            vec![0, 1, 2],
            Blinds::new(600.0, 1200.0, 150.0),
            Arc::new(PushFold::new(deck)),
        );
        let after = [20000.0, 0.0, 7000.0];
        let values = three.worth(&Ending::new(&after, &[], &[], false));
        assert!(close(&values, &[4.437_068, 2.0, 3.507_932]), "{values:?}");
    }
}
