//! Showdowns between shown hands, run out over every board still to come.

use std::collections::BTreeMap;

use crate::domain::hand::{Hand, Strength};

/// Number of cards in the deck.
const DECK: u8 = 52;
/// Number of cards of a full board.
const BOARD: usize = 5;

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

impl Showdown {
    /// Tells whether no card is dealt twice and the board has five cards at most.
    fn possible(&self) -> bool {
        let dealt: Vec<u8> = self.dealt().collect();
        let distinct = (0..DECK).filter(|card| dealt.contains(card)).count();
        self.board.len() <= BOARD && distinct == dealt.len()
    }

    /// Returns every card dealt: the hole cards and the board.
    fn dealt(&self) -> impl Iterator<Item = u8> + '_ {
        self.holes.iter().flatten().chain(&self.board).copied()
    }

    /// Returns how many players beat each one on a full board.
    fn beaten(&self, board: &[u8]) -> Vec<usize> {
        let strengths: Vec<u32> = self
            .holes
            .iter()
            .map(|hole| {
                let mut seven = [0; 7];
                seven[..2].copy_from_slice(hole);
                seven[2..].copy_from_slice(board);
                Hand::new(seven).strength()
            })
            .collect();
        strengths
            .iter()
            .map(|mine| strengths.iter().filter(|other| *other > mine).count())
            .collect()
    }
}

impl Runouts for Showdown {
    fn outcomes(&self) -> Option<Vec<Outcome>> {
        if !self.possible() {
            return None;
        }
        let dealt: Vec<u8> = self.dealt().collect();
        let deck: Vec<u8> = (0..DECK).filter(|card| !dealt.contains(card)).collect();
        let mut tally: BTreeMap<Vec<usize>, u32> = BTreeMap::new();
        let missing = BOARD.saturating_sub(self.board.len());
        Boards::new(&deck, missing).visit(0, &mut self.board.clone(), &mut |board| {
            *tally.entry(self.beaten(board)).or_insert(0) += 1;
        });
        let total = f64::from(tally.values().sum::<u32>());
        Some(
            tally
                .into_iter()
                .map(|(beaten, count)| (beaten, f64::from(count) / total))
                .collect(),
        )
    }
}

/// Boards still to come: so many more cards out of the cards left in the deck.
struct Boards<'deck> {
    /// Cards left in the deck.
    deck: &'deck [u8],
    /// Number of cards still to add to a board.
    missing: usize,
}

impl<'deck> Boards<'deck> {
    /// Creates the boards out of the cards left.
    const fn new(deck: &'deck [u8], missing: usize) -> Self {
        Self { deck, missing }
    }

    /// Shows every board that adds the missing cards from a place of the deck on.
    fn visit(&self, from: usize, board: &mut Vec<u8>, seen: &mut dyn FnMut(&[u8])) {
        let Some(fewer) = self.missing.checked_sub(1) else {
            seen(board);
            return;
        };
        let next = Self::new(self.deck, fewer);
        for (place, &card) in self.deck.iter().enumerate().skip(from) {
            board.push(card);
            next.visit(place + 1, board, seen);
            board.pop();
        }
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
