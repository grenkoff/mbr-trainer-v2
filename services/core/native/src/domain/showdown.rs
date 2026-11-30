//! Showdowns between shown hands, run out over every board still to come.

/// Outcome of a run-out: how many players beat each one, and its probability.
pub type Outcome = (Vec<usize>, f64);

/// Hole cards of the players in the showdown and the board dealt so far.
pub struct Showdown {
    /// Two cards of every player, as numbers of the deck.
    holes: Vec<[u8; 2]>,
    /// Cards of the board dealt so far.
    board: Vec<u8>,
}

impl Showdown {
    /// Creates the showdown.
    #[must_use]
    pub const fn new(holes: Vec<[u8; 2]>, board: Vec<u8>) -> Self {
        Self { holes, board }
    }
}

/// Outcomes of a showdown over the boards to come.
pub trait Runouts {
    /// Returns every outcome with its probability in order, or nothing for a deal that cannot be.
    fn outcomes(&self) -> Option<Vec<Outcome>>;
}

impl Runouts for Showdown {
    fn outcomes(&self) -> Option<Vec<Outcome>> {
        Some(vec![
            (Vec::with_capacity(self.holes.len()), 0.0);
            self.board.len()
        ])
    }
}

#[cfg(test)]
mod tests {
    use super::{Outcome, Runouts, Showdown};
    use crate::domain::card::{Card, Numbered};

    const PREFLOP_BOARDS: f64 = 1_712_304.0;

    fn cards(text: &str) -> Vec<u8> {
        text.split_whitespace()
            .map(|card| Card::new(card).number().unwrap())
            .collect()
    }

    fn outcomes(holes: &[&str], board: &str) -> Option<Vec<Outcome>> {
        let holes = holes
            .iter()
            .map(|hole| cards(hole).try_into().unwrap())
            .collect();
        Showdown::new(holes, cards(board)).outcomes()
    }

    #[test]
    fn river_leaves_one_outcome() {
        let found = outcomes(&["Ah Ad", "Ks Kc"], "2c 7d 9h Js 3s");
        assert_eq!(found, Some(vec![(vec![0, 1], 1.0)]));
    }

    #[test]
    fn equal_hands_tie() {
        let found = outcomes(&["Ah Kh", "Ad Kd", "2c 3c"], "As Ks 7d 8c Jh");
        assert_eq!(found, Some(vec![(vec![0, 0, 2], 1.0)]));
    }

    #[test]
    fn turn_runs_out_over_every_river() {
        let found = outcomes(&["Ah Ad", "Ks Kc"], "2c 7d 9h Js");
        let expected = vec![(vec![0, 1], 42.0 / 44.0), (vec![1, 0], 2.0 / 44.0)];
        assert_eq!(found, Some(expected));
    }

    #[test]
    fn preflop_runs_out_every_board() {
        let found = outcomes(&["Ah Ad", "Ks Kc"], "").unwrap();
        let boards: Vec<f64> = found
            .iter()
            .map(|(_, chance)| chance * PREFLOP_BOARDS)
            .collect();
        assert!(
            boards
                .iter()
                .all(|count| (count - count.round()).abs() < 1e-6),
            "{boards:?}"
        );
        assert!((boards.iter().sum::<f64>() - PREFLOP_BOARDS).abs() < 1e-6);
        assert_eq!(found.len(), 3, "{found:?}");
    }

    #[test]
    fn impossible_deal_is_refused() {
        assert_eq!(outcomes(&["Ah Ad", "Ah Kc"], ""), None);
        assert_eq!(outcomes(&["Ah Ad", "Ks Kc"], "2c 2c"), None);
        assert_eq!(outcomes(&["Ah Ad", "Ks Kc"], "2c 3c 4c 5c 6c 7c"), None);
    }
}
