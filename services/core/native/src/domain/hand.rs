//! Strength of the best five of the seven cards of a player at the showdown.

/// Seven cards of a player at the showdown: the hole cards and the board.
pub struct Hand {
    /// Numbers of the cards in the deck.
    cards: [u8; 7],
}

impl Hand {
    /// Creates the hand of seven cards.
    #[must_use]
    pub const fn new(cards: [u8; 7]) -> Self {
        Self { cards }
    }
}

/// Poker strength of cards.
pub trait Strength {
    /// Returns the strength of the best five cards: a higher one wins, an equal one ties.
    fn strength(&self) -> u32;
}

impl Strength for Hand {
    fn strength(&self) -> u32 {
        u32::from(self.cards[0])
    }
}

#[cfg(test)]
mod tests {
    use super::{Hand, Strength};
    use crate::domain::card::{Card, Numbered};

    fn strength(text: &str) -> u32 {
        let numbers: Vec<u8> = text
            .split_whitespace()
            .map(|card| Card::new(card).number().unwrap())
            .collect();
        Hand::new(numbers.try_into().unwrap()).strength()
    }

    fn stronger(better: &str, worse: &str) -> bool {
        strength(better) > strength(worse)
    }

    #[test]
    fn every_category_beats_the_one_below() {
        let ladder = [
            "Ah Kd 9c 7s 5h 3d 2c",
            "2h 2d 9c 7s 5h 3d Kc",
            "2h 2d 3c 3s 5h 9d Kc",
            "2h 2d 2c 9s 5h 3d Kc",
            "Ah 5d 4c 3s 2h Kd Qc",
            "Kh 9h 7h 4h 2h 3d 5c",
            "2h 2d 2c 3s 3h Kd Qc",
            "2h 2d 2c 2s 5h 3d 4c",
            "Ah 5h 4h 3h 2h Kd Qc",
        ];
        let strengths: Vec<u32> = ladder.iter().map(|hand| strength(hand)).collect();
        assert!(
            strengths.windows(2).all(|pair| pair[0] < pair[1]),
            "{strengths:?}"
        );
    }

    #[test]
    fn top_of_every_category_stays_below_the_next() {
        assert!(stronger("2h 2d 9c 7s 5h 3d 4c", "Ah Kd Qc Js 9h 3d 2c"));
        assert!(stronger("2h 2d 3c 3s 5h 9d 4c", "Ah Ad Kc Qs Jh 3d 2c"));
        assert!(stronger("2h 2d 2c 9s 5h 3d 4c", "Ah Ad Kc Ks Qh 3d 2c"));
        assert!(stronger("Ah 5d 4c 3s 2h Kd Qc", "Ah Ad Ac Ks Qh 3d 2c"));
        assert!(stronger("7h 5h 4h 3h 2h Kd Qc", "Ah Kd Qc Js Th 3d 2c"));
        assert!(stronger("2h 2d 2c 3s 3h Kd Qc", "Ah Kh Qh Jh 9h 3d 2c"));
        assert!(stronger("2h 2d 2c 2s 5h 3d 4c", "Ah Ad Ac Ks Kh 3d 2c"));
        assert!(stronger("Ah 5h 4h 3h 2h Kd Qc", "Ah Ad Ac As Kh 3d 2c"));
    }

    #[test]
    fn kickers_decide_equal_categories() {
        assert!(stronger("Ah Kd 9c 7s 5h 3d 2c", "Ah Kd 9c 7s 4h 3d 2c"));
        assert!(stronger("Ah Ad Kc 7s 5h 3d 2c", "Ah Ad Qc 7s 5h 3d 2c"));
        assert!(stronger("Ah Ad Kc Ks 5h 3d 2c", "Ah Ad Qc Qs Jh 3d 2c"));
        assert!(stronger("Kh Kd 9c 9s Ah 3d 2c", "Kh Kd 9c 9s Qh 3d 2c"));
        assert!(stronger("Ah Ad Ac Ks 9h 3d 2c", "Ah Ad Ac Ks 8h 3d 2c"));
        assert!(stronger("Kh Kd Kc 2s 2h 9d 8c", "Qh Qd Qc As Ah 9d 8c"));
        assert!(stronger("Ah Ad Ac Ks Kh 3d 2c", "Ah Ad Ac Qs Qh 3d 2c"));
        assert!(stronger("Ah Kh 9h 7h 3h 3d 2c", "Ah Kh 9h 7h 2h 3d 4c"));
        assert!(stronger("2h 2d 2c 2s Ah 3d 4c", "2h 2d 2c 2s Kh 3d 4c"));
    }

    #[test]
    fn straights_rank_by_their_top() {
        assert!(stronger("Ah Kd Qc Js Th 3d 2c", "Kh Qd Jc Ts 9h 3d 2c"));
        assert!(stronger("6h 5d 4c 3s 2h Kd Qc", "Ah 5d 4c 3s 2h Kd Qc"));
        assert!(stronger("7h 6h 5h 4h 3h Kd Kc", "6h 5h 4h 3h 2h Kd Kc"));
        assert_eq!(
            strength("8h 7d 6c 5s 4h 3d 2c"),
            strength("8h 7d 6c 5s 4h Kd Kc")
        );
    }

    #[test]
    fn best_five_are_taken() {
        assert!(stronger("Ah Ad Ac Ks Kh Kd 2c", "Ah Ad Ac Qs Qh 3d 2c"));
        assert!(stronger("Ah Ad Kc Ks Qh Qd 2c", "Ah Ad Kc Ks Jh 3d 2c"));
        assert_eq!(
            strength("Ah Ad Ac Ks Kh Qd Qc"),
            strength("Ah Ad Ac Ks Kh 3d 2c")
        );
        assert_eq!(
            strength("Ah Kh 9h 7h 5h 3h 2c"),
            strength("Ah Kh 9h 7h 5h 4d 2c")
        );
        assert_eq!(
            strength("Ah Kd Qc Js 9h 3d 2c"),
            strength("Ah Kd Qc Js 9h 4d 2c")
        );
    }
}
