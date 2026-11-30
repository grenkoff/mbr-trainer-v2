//! Strength of the best five of the seven cards of a player at the showdown.

/// Number of ranks.
const RANKS: usize = 13;
/// Number of ranks, as a rank.
const RANKS_U8: u8 = 13;
/// Number of suits.
const SUITS: u8 = 4;
/// Number of cards of a straight, a flush and any hand that counts.
const STRAIGHT: usize = 5;
/// Number of cards of a flush.
const FIVE: u32 = 5;
/// Rank on top of the lowest straight but the wheel, the six.
const STRAIGHT_LOW: u8 = 4;
/// Bits of five ranks in a row.
const RUN: u16 = 0b1_1111;
/// Bits of the ace and the deuce up to the five.
const WHEEL: u16 = 0b1_0000_0000_1111;
/// Bits a rank takes in a strength.
const NIBBLE: u32 = 4;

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

impl Hand {
    /// Returns the cards counted by rank and gathered by suit.
    fn ranks(&self) -> Ranks {
        let counts = self.cards.iter().fold([0; RANKS], |mut counts, &card| {
            counts[usize::from(card / SUITS)] += 1;
            counts
        });
        let suits = self.cards.iter().fold([0; 4], |mut suits, &card| {
            suits[usize::from(card % SUITS)] |= 1 << (card / SUITS);
            suits
        });
        Ranks::new(counts, suits)
    }
}

impl Strength for Hand {
    fn strength(&self) -> u32 {
        let ranks = self.ranks();
        ranks
            .straight_flush()
            .or_else(|| ranks.quads())
            .or_else(|| ranks.full_house())
            .or_else(|| ranks.flush())
            .or_else(|| ranks.straight())
            .or_else(|| ranks.trips())
            .or_else(|| ranks.two_pair())
            .or_else(|| ranks.pair())
            .unwrap_or_else(|| ranks.high())
    }
}

/// Cards of a hand counted by rank and gathered by suit.
struct Ranks {
    /// How many cards of every rank, the deuce first.
    counts: [u8; RANKS],
    /// Ranks of every suit as bits.
    suits: [u16; 4],
}

impl Ranks {
    /// Creates the ranks of a hand.
    const fn new(counts: [u8; RANKS], suits: [u16; 4]) -> Self {
        Self { counts, suits }
    }

    /// Returns the ranks of every card as bits.
    fn all(&self) -> Mask {
        Mask::new(self.suits.iter().fold(0, |all, suit| all | suit))
    }

    /// Returns the ranks of the suit with five cards or more, if any.
    fn suited(&self) -> Option<Mask> {
        self.suits
            .iter()
            .find(|suit| suit.count_ones() >= FIVE)
            .map(|&suit| Mask::new(suit))
    }

    /// Returns the ranks held so many times, the highest first.
    fn of(&self, count: u8) -> Vec<u8> {
        (0..RANKS)
            .rev()
            .filter(|&rank| self.counts[rank] == count)
            .filter_map(|rank| u8::try_from(rank).ok())
            .collect()
    }

    /// Returns the ranks held with the highest of the others as kickers.
    fn kicked(&self, held: &[u8], kickers: usize) -> Vec<u8> {
        [held, &self.all().without(held).highest(kickers)].concat()
    }

    /// Returns the strength of a straight flush, if any.
    fn straight_flush(&self) -> Option<u32> {
        let top = self.suited()?.straight()?;
        Some(Category::new(8).with(&[top]))
    }

    /// Returns the strength of four of a kind, if any.
    fn quads(&self) -> Option<u32> {
        let rank = *self.of(4).first()?;
        Some(Category::new(7).with(&self.kicked(&[rank], 1)))
    }

    /// Returns the strength of a full house, if any.
    fn full_house(&self) -> Option<u32> {
        let trips = self.of(3);
        let pairs = self.of(2);
        let (top, rest) = trips.split_first()?;
        let pair = rest.iter().chain(&pairs).max()?;
        Some(Category::new(6).with(&[*top, *pair]))
    }

    /// Returns the strength of a flush, if any.
    fn flush(&self) -> Option<u32> {
        let suit = self.suited()?;
        Some(Category::new(5).with(&suit.highest(STRAIGHT)))
    }

    /// Returns the strength of a straight, if any.
    fn straight(&self) -> Option<u32> {
        let top = self.all().straight()?;
        Some(Category::new(4).with(&[top]))
    }

    /// Returns the strength of three of a kind, if any.
    fn trips(&self) -> Option<u32> {
        let rank = *self.of(3).first()?;
        Some(Category::new(3).with(&self.kicked(&[rank], 2)))
    }

    /// Returns the strength of two pairs, the best two, if any.
    fn two_pair(&self) -> Option<u32> {
        let pairs = self.of(2);
        let [high, low, ..] = pairs.as_slice() else {
            return None;
        };
        Some(Category::new(2).with(&self.kicked(&[*high, *low], 1)))
    }

    /// Returns the strength of a pair, if any.
    fn pair(&self) -> Option<u32> {
        let rank = *self.of(2).first()?;
        Some(Category::new(1).with(&self.kicked(&[rank], 3)))
    }

    /// Returns the strength of the five highest cards.
    fn high(&self) -> u32 {
        Category::new(0).with(&self.all().highest(STRAIGHT))
    }
}

/// Ranks as bits, the deuce lowest.
struct Mask {
    /// Bit of every rank held.
    bits: u16,
}

impl Mask {
    /// Creates the ranks of some bits.
    const fn new(bits: u16) -> Self {
        Self { bits }
    }

    /// Returns the highest ranks, at most so many.
    fn highest(&self, count: usize) -> Vec<u8> {
        (0..RANKS)
            .rev()
            .filter(|&rank| self.bits >> rank & 1 == 1)
            .filter_map(|rank| u8::try_from(rank).ok())
            .take(count)
            .collect()
    }

    /// Returns the ranks without some of them.
    fn without(&self, ranks: &[u8]) -> Self {
        Self::new(
            ranks
                .iter()
                .fold(self.bits, |bits, &rank| bits & !(1 << rank)),
        )
    }

    /// Returns the top rank of the highest straight, the wheel topped by the five.
    fn straight(&self) -> Option<u8> {
        (STRAIGHT_LOW..RANKS_U8)
            .rev()
            .find(|&top| self.bits >> (top - STRAIGHT_LOW) & RUN == RUN)
            .or_else(|| (self.bits & WHEEL == WHEEL).then_some(STRAIGHT_LOW - 1))
    }
}

/// Category of a poker hand, high card lowest.
struct Category {
    /// Order of the category.
    order: u32,
}

impl Category {
    /// Creates a category.
    const fn new(order: u32) -> Self {
        Self { order }
    }

    /// Returns the strength of the category with its ranks, the first deciding first.
    fn with(&self, ranks: &[u8]) -> u32 {
        ranks
            .iter()
            .copied()
            .chain(std::iter::repeat(0))
            .take(STRAIGHT)
            .fold(self.order, |strength, rank| {
                (strength << NIBBLE) + u32::from(rank)
            })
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
