//! Games a hand of a final table is played in.

use std::sync::Arc;

use crate::domain::game::{Deck, Equilibrium, Spot};
use crate::domain::overcalls::{Overcalls, ThreeWay};
use crate::domain::table::{Outcomes, Table};

/// Fewest players of a hand where somebody may overcall.
const OVERCALLED: usize = 3;

/// Factory: the equilibrium of a hand dealt at a table.
pub trait Game: Send + Sync {
    /// Returns the equilibrium of the hand, the first player forced to play when all-in from posting.
    fn equilibrium(&self, table: Table, forced: bool) -> Box<dyn Equilibrium + '_>;
}

/// Push/fold where a shove gets one call at most.
pub struct PushFold {
    /// Cards of the classes.
    deck: Deck,
}

impl PushFold {
    /// Creates the game of the cards.
    #[must_use]
    pub const fn new(deck: Deck) -> Self {
        Self { deck }
    }
}

impl Game for PushFold {
    fn equilibrium(&self, table: Table, forced: bool) -> Box<dyn Equilibrium + '_> {
        Box::new(Spot::new(table, self.deck.clone(), forced))
    }
}

/// Push/fold where the players behind a call may overcall, by the outcome tables of 3-way all-ins.
pub struct Overcalling {
    /// Cards of the classes.
    deck: Deck,
    /// Outcome tables of 3-way all-ins.
    tables: Arc<ThreeWay>,
}

impl Overcalling {
    /// Creates the game of the cards and the outcome tables.
    #[must_use]
    pub const fn new(deck: Deck, tables: Arc<ThreeWay>) -> Self {
        Self { deck, tables }
    }
}

impl Game for Overcalling {
    fn equilibrium(&self, table: Table, forced: bool) -> Box<dyn Equilibrium + '_> {
        let few = table.seats() < OVERCALLED;
        let spot = Spot::new(table, self.deck.clone(), forced);
        if few {
            return Box::new(spot);
        }
        Box::new(Overcalls::new(spot, self.tables.as_ref()))
    }
}

#[cfg(test)]
mod tests {
    use std::sync::Arc;

    use super::{Game, Overcalling, PushFold};
    use crate::domain::cards::{CLASSES, Classes, Grid};
    use crate::domain::game::{Deck, Equilibrium, Spot};
    use crate::domain::icm::Prizes;
    use crate::domain::overcalls::{Overcalls, ThreeWay};
    use crate::domain::table::{Bounties, Prized, Table};
    use crate::domain::tables::{Embedded, Showdowns};

    fn games(tables: Arc<ThreeWay>) -> (PushFold, Overcalling) {
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        (PushFold::new(deck.clone()), Overcalling::new(deck, tables))
    }

    fn table(stacks: &[f64], posted: &[f64]) -> Table {
        let prized = Prized::new(Prizes::new(vec![4.0, 3.0, 2.0]), Bounties::new(0.945, true));
        Table::new(stacks.to_vec(), posted.to_vec(), Box::new(prized))
    }

    fn strict() -> Arc<ThreeWay> {
        let cells = CLASSES * CLASSES * CLASSES;
        Arc::new(ThreeWay::new(std::array::from_fn(|block| {
            vec![if block == 0 { 1.0 } else { 0.0 }; cells]
        })))
    }

    #[test]
    fn three_players_play_with_overcalls() {
        let (stacks, posted) = ([12000.0, 8000.0, 7000.0], [150.0, 750.0, 1350.0]);
        let tables = strict();
        let (plain, overcalling) = games(Arc::clone(&tables));
        let start = overcalling
            .equilibrium(table(&stacks, &posted), false)
            .start();
        let spot = Spot::new(table(&stacks, &posted), plain.deck, false);
        assert_eq!(start, Overcalls::new(spot, tables.as_ref()).start());
    }

    #[test]
    fn heads_up_is_played_as_push_fold() {
        let (stacks, posted) = ([9000.0, 6000.0], [750.0, 1350.0]);
        let (plain, overcalling) = games(strict());
        let start = overcalling
            .equilibrium(table(&stacks, &posted), false)
            .start();
        assert_eq!(
            start,
            plain.equilibrium(table(&stacks, &posted), false).start()
        );
    }
}
