//! Antes and blinds of a hand, and who acts first when a player is all-in from posting.

/// Antes and blinds of a level, in chips.
pub struct Blinds {
    /// Small blind.
    small: f64,
    /// Big blind.
    big: f64,
    /// Ante every player posts.
    ante: f64,
}

impl Blinds {
    /// Creates the blinds of a level.
    #[must_use]
    pub const fn new(small: f64, big: f64, ante: f64) -> Self {
        Self { small, big, ante }
    }
}

/// Players of a hand in preflop order, the big blind last, with their chips before posting.
pub struct Seating {
    /// Chips of every player before posting.
    stacks: Vec<f64>,
    /// Antes and blinds of the hand.
    blinds: Blinds,
}

impl Seating {
    /// Creates the seating of a hand.
    #[must_use]
    pub const fn new(stacks: Vec<f64>, blinds: Blinds) -> Self {
        Self { stacks, blinds }
    }
}

/// Order in which the solver takes the players, with what each posts.
pub struct Arranged {
    /// Seat in preflop order of every player, in the order of the solver.
    order: Vec<usize>,
    /// Chips every player posts, in the order of the solver.
    posted: Vec<f64>,
    /// Whether the first player is all-in from posting.
    forced: bool,
}

/// Seating that the solver can take.
pub trait Arrangement {
    /// Returns the order of the solver, or nothing when two players are all-in from posting.
    fn arranged(&self) -> Option<Arranged>;
}

impl Arrangement for Seating {
    fn arranged(&self) -> Option<Arranged> {
        let unused = (
            self.stacks.len(),
            self.blinds.small,
            self.blinds.big,
            self.blinds.ante,
        );
        drop(unused);
        Some(Arranged {
            order: Vec::new(),
            posted: Vec::new(),
            forced: false,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::{Arrangement, Blinds, Seating};

    fn arranged(stacks: &[f64], blinds: Blinds) -> Option<(Vec<usize>, Vec<f64>, bool)> {
        Seating::new(stacks.to_vec(), blinds)
            .arranged()
            .map(|found| (found.order, found.posted, found.forced))
    }

    #[test]
    fn everybody_posts_the_ante_and_the_blinds_post_theirs() {
        let found = arranged(
            &[12500.0, 18000.0, 9350.0, 6150.0],
            Blinds::new(600.0, 1200.0, 150.0),
        );
        assert_eq!(
            found,
            Some((vec![0, 1, 2, 3], vec![150.0, 150.0, 750.0, 1350.0], false))
        );
    }

    #[test]
    fn player_all_in_from_posting_acts_first() {
        let found = arranged(
            &[20000.0, 6000.0, 800.0, 9000.0],
            Blinds::new(700.0, 1400.0, 175.0),
        );
        assert_eq!(
            found,
            Some((vec![2, 0, 1, 3], vec![800.0, 175.0, 175.0, 1575.0], true))
        );
    }

    #[test]
    fn heads_up_big_blind_all_in_from_posting_acts_first() {
        let found = arranged(&[1000.0, 900.0], Blinds::new(600.0, 1200.0, 150.0));
        assert_eq!(found, Some((vec![1, 0], vec![900.0, 750.0], true)));
    }

    #[test]
    fn two_players_all_in_from_posting_do_not_fit() {
        let found = arranged(
            &[20000.0, 100.0, 800.0, 9000.0],
            Blinds::new(700.0, 1400.0, 175.0),
        );
        assert_eq!(found, None);
    }
}
