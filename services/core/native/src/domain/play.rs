//! Games a hand of a final table is played in.

use crate::domain::game::{Deck, Equilibrium, Spot};
use crate::domain::table::Table;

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
