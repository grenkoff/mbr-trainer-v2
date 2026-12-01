//! The 169 classes of starting hands on the grid of 13 by 13.

use std::cmp::Ordering;

use crate::domain::square::Square;

/// Number of classes of starting hands.
pub const CLASSES: usize = 169;
/// Ranks from the ace down, in the order of the grid.
const RANKS: &[u8; 13] = b"AKQJT98765432";
/// Number of ranks along one side of the grid.
const SIDE: usize = 13;
/// Number of suits.
const SUITS: usize = 4;

/// Grid of the classes: pairs on the diagonal, suited hands above it, offsuit below.
pub struct Grid;

/// Classes of starting hands and the cards that make them.
pub trait Classes {
    /// Returns the label of a class, such as `AKs`.
    fn label(&self, class: usize) -> String;
    /// Returns the class of a label such as `AKs`, or nothing for another text.
    fn class(&self, label: &str) -> Option<usize>;
    /// Returns the number of combos of every class.
    fn combos(&self) -> Vec<f64>;
    /// Returns, for every two classes, how many pairs of their combos share no card.
    fn pairs(&self) -> Square;
}

impl Classes for Grid {
    fn label(&self, class: usize) -> String {
        let (row, column) = (class / SIDE, class % SIDE);
        let rank = |index: usize| char::from(RANKS[index]);
        match row.cmp(&column) {
            Ordering::Equal => format!("{0}{0}", rank(row)),
            Ordering::Less => format!("{}{}s", rank(row), rank(column)),
            Ordering::Greater => format!("{}{}o", rank(column), rank(row)),
        }
    }

    fn class(&self, label: &str) -> Option<usize> {
        let bytes = label.as_bytes();
        let rank = |at: usize| {
            bytes
                .get(at)
                .and_then(|letter| RANKS.iter().position(|known| known == letter))
        };
        let (first, second) = (rank(0)?, rank(1)?);
        let (high, low) = (first.min(second), first.max(second));
        match (first == second, bytes.get(2..)) {
            (true, Some([])) => Some(first * SIDE + first),
            (false, Some(b"s")) => Some(high * SIDE + low),
            (false, Some(b"o")) => Some(low * SIDE + high),
            _ => None,
        }
    }

    fn combos(&self) -> Vec<f64> {
        (0..CLASSES)
            .map(|class| f64::from(u32::try_from(Class::new(class).cards().len()).unwrap_or(0)))
            .collect()
    }

    fn pairs(&self) -> Square {
        let hands: Vec<Vec<[usize; 2]>> = (0..CLASSES)
            .map(|class| Class::new(class).cards())
            .collect();
        Square::new(
            hands
                .iter()
                .flat_map(|left| {
                    hands
                        .iter()
                        .map(move |right| Disjoint::new(left, right).count())
                })
                .collect(),
        )
    }
}

/// One class of the grid by its index.
pub(crate) struct Class {
    /// Index of the class: row times 13 plus column.
    index: usize,
}

impl Class {
    /// Creates the class of an index.
    pub(crate) const fn new(index: usize) -> Self {
        Self { index }
    }

    /// Returns the two cards of every combo, a card being its rank times 4 plus its suit.
    pub(crate) fn cards(&self) -> Vec<[usize; 2]> {
        let (row, column) = (self.index / SIDE, self.index % SIDE);
        let (high, low) = (row.min(column), row.max(column));
        (0..SUITS)
            .flat_map(|first| (0..SUITS).map(move |second| (first, second)))
            .filter(|&(first, second)| match row.cmp(&column) {
                Ordering::Equal => first < second,
                Ordering::Less => first == second,
                Ordering::Greater => first != second,
            })
            .map(|(first, second)| [high * SUITS + first, low * SUITS + second])
            .collect()
    }
}

/// Combos of two classes, paired with each other.
struct Disjoint<'hands> {
    /// Combos of the first class.
    left: &'hands [[usize; 2]],
    /// Combos of the second class.
    right: &'hands [[usize; 2]],
}

impl<'hands> Disjoint<'hands> {
    /// Creates the pairs of the combos of two classes.
    const fn new(left: &'hands [[usize; 2]], right: &'hands [[usize; 2]]) -> Self {
        Self { left, right }
    }

    /// Returns how many pairs share no card.
    fn count(&self) -> f64 {
        let apart =
            |one: &[usize; 2], other: &[usize; 2]| !other.iter().any(|card| one.contains(card));
        let found = self
            .left
            .iter()
            .map(|one| self.right.iter().filter(|other| apart(one, other)).count())
            .sum::<usize>();
        f64::from(u32::try_from(found).unwrap_or(0))
    }
}

#[cfg(test)]
mod tests {
    use super::{CLASSES, Class, Classes, Grid};
    use crate::domain::square::Matrix;

    #[test]
    fn labels_pairs_suited_and_offsuit_hands() {
        let labels: Vec<String> = [0, 1, 13, 168].map(|class| Grid.label(class)).into();
        assert_eq!(labels, ["AA", "AKs", "AKo", "22"]);
    }

    #[test]
    fn finds_the_class_of_a_label() {
        assert_eq!(
            ["AA", "AKs", "AKo", "72o", "Q7s", "XYz", "A", "AK", "AAs"]
                .map(|label| Grid.class(label)),
            [
                Some(0),
                Some(1),
                Some(13),
                Some(163),
                Some(33),
                None,
                None,
                None,
                None
            ]
        );
    }

    #[test]
    fn deals_the_cards_of_pairs_and_suited_hands() {
        assert_eq!(
            Class::new(0).cards(),
            [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]
        );
        assert_eq!(Class::new(1).cards(), [[0, 4], [1, 5], [2, 6], [3, 7]]);
    }

    #[test]
    fn counts_six_pairs_four_suited_and_twelve_offsuit_combos() {
        let combos = Grid.combos();
        assert_eq!((combos[0], combos[1], combos[13]), (6.0, 4.0, 12.0));
        assert!((combos.iter().sum::<f64>() - 1326.0).abs() < 1e-9);
        assert_eq!(combos.len(), CLASSES);
    }

    #[test]
    fn counts_pairs_of_combos_without_a_shared_card() {
        let pairs = Grid.pairs();
        let at = |left: &str, right: &str| {
            pairs.at(
                Grid.class(left).unwrap_or(0),
                Grid.class(right).unwrap_or(0),
            )
        };
        assert_eq!(
            [
                at("AA", "AA"),
                at("AA", "KK"),
                at("AKs", "AKo"),
                at("72o", "AA"),
                at("AKs", "AKs")
            ],
            [6.0, 36.0, 24.0, 72.0, 12.0]
        );
    }
}
