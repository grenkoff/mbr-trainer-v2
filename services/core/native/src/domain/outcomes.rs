//! Outcomes of 3-way all-ins of three classes of starting hands, run out at random.

use std::num::NonZeroU32;

/// Orders of the three hands, the best first.
pub const ORDERS: [[usize; 3]; 6] = [
    [0, 1, 2],
    [0, 2, 1],
    [1, 0, 2],
    [1, 2, 0],
    [2, 0, 1],
    [2, 1, 0],
];

/// Per order: its weight, two hands tied for best, two tied for last, all three tied.
pub type Weights = [[f64; 6]; 4];

/// Source of random numbers that steps to its next state.
pub trait Random: Copy {
    /// Returns a random number and the source after it.
    fn step(self) -> (u64, Self);
}

/// Xorshift generator of 64 bits, from a seed other than zero.
#[derive(Clone, Copy)]
pub struct Xorshift {
    /// State of the generator.
    state: u64,
}

impl Xorshift {
    /// Creates the generator of a seed.
    #[must_use]
    pub const fn new(seed: u64) -> Self {
        Self { state: seed }
    }
}

impl Random for Xorshift {
    fn step(self) -> (u64, Self) {
        (self.state, self)
    }
}

/// Three classes of starting hands all-in against each other.
pub struct Triple {
    /// Classes of the three hands, by their index on the grid.
    classes: [usize; 3],
}

impl Triple {
    /// Creates the all-in of three classes.
    #[must_use]
    pub const fn new(classes: [usize; 3]) -> Self {
        Self { classes }
    }
}

/// Outcomes of an all-in over boards dealt at random.
pub trait Runs {
    /// Returns the weights of the outcomes over the samples, and the source after them.
    fn weights<R: Random>(&self, samples: NonZeroU32, random: R) -> (Weights, R);
}

impl Runs for Triple {
    fn weights<R: Random>(&self, _samples: NonZeroU32, random: R) -> (Weights, R) {
        let values = [u32::try_from(self.classes[0]).unwrap_or(0); 3];
        (Strengths { values }.tally(), random)
    }
}

/// Strengths of the three hands at the showdown.
struct Strengths {
    /// Strength of every hand: a higher one wins.
    values: [u32; 3],
}

impl Strengths {
    /// Returns the outcome of one showdown as weights.
    fn tally(&self) -> Weights {
        [[f64::from(self.values[0]) * 0.0; 6]; 4]
    }
}

#[cfg(test)]
mod tests {
    use std::num::NonZeroU32;

    use super::{Random, Runs, Strengths, Triple, Weights, Xorshift};
    use crate::domain::cards::{Classes, Grid};

    /// Source that gives zero every time.
    #[derive(Clone, Copy)]
    struct Zeros;

    impl Random for Zeros {
        fn step(self) -> (u64, Self) {
            (0, self)
        }
    }

    fn class(label: &str) -> usize {
        Grid.class(label).unwrap_or(0)
    }

    fn samples(count: u32) -> NonZeroU32 {
        NonZeroU32::new(count).unwrap_or(NonZeroU32::MIN)
    }

    fn tally(values: [u32; 3]) -> Weights {
        Strengths { values }.tally()
    }

    #[test]
    fn xorshift_steps_from_its_seed() {
        let (first, next) = Xorshift::new(1).step();
        assert_eq!(first, 1_082_269_761);
        assert_eq!(next.step().0, 1_152_992_998_833_853_505);
    }

    #[test]
    fn strict_order_weighs_one_for_its_order_only() {
        assert_eq!(tally([3, 2, 1])[0], [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(tally([1, 2, 3])[0], [0.0, 0.0, 0.0, 0.0, 0.0, 1.0]);
        assert_eq!(tally([3, 2, 1])[1..], [[0.0; 6]; 3]);
    }

    #[test]
    fn tie_for_best_is_split_and_counted() {
        let weights = tally([3, 3, 1]);
        assert_eq!(weights[0], [0.5, 0.0, 0.5, 0.0, 0.0, 0.0]);
        assert_eq!(weights[1], [1.0, 0.0, 1.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[2], [0.0; 6]);
    }

    #[test]
    fn tie_for_last_is_split_and_counted() {
        let weights = tally([3, 1, 1]);
        assert_eq!(weights[0], [0.5, 0.5, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[2], [1.0, 1.0, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[1], [0.0; 6]);
    }

    #[test]
    fn tie_of_all_three_fits_every_order() {
        let sixth = 1.0 / 6.0;
        let weights = tally([2, 2, 2]);
        assert_eq!(weights[0], [sixth; 6]);
        assert_eq!(weights[3], [1.0; 6]);
        assert_eq!(weights[1], [0.0; 6]);
    }

    #[test]
    fn classes_that_cannot_be_dealt_together_weigh_nothing() {
        let aces = class("AA");
        let (weights, _) = Triple::new([aces; 3]).weights(samples(10), Xorshift::new(7));
        assert_eq!(weights, [[0.0; 6]; 4]);
    }

    #[test]
    fn orders_sum_to_the_combo_triples_apart() {
        let classes = [class("AA"), class("KK"), class("QQ")];
        let (weights, _) = Triple::new(classes).weights(samples(50), Xorshift::new(7));
        assert!((weights[0].iter().sum::<f64>() - 216.0).abs() < 1e-9);
    }

    #[test]
    fn board_of_the_lowest_cards_ties_three_aces_with_kings() {
        let classes = [class("AKo"); 3];
        let (weights, _) = Triple::new(classes).weights(samples(1), Zeros);
        assert_eq!(weights[3], [264.0; 6]);
        assert!(weights[0].iter().all(|weight| (weight - 44.0).abs() < 1e-9));
    }

    #[test]
    fn run_outs_follow_the_seed() {
        let classes = [class("AKs"), class("QQ"), class("72o")];
        let triple = Triple::new(classes);
        let (first, _) = triple.weights(samples(200), Xorshift::new(11));
        let (again, _) = triple.weights(samples(200), Xorshift::new(11));
        let (other, _) = triple.weights(samples(200), Xorshift::new(12));
        assert_eq!(first, again);
        assert_ne!(first, other);
    }
}
