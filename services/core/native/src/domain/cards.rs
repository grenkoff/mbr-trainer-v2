//! The 169 classes of starting hands on the grid of 13 by 13.

use crate::domain::square::Square;

/// Number of classes of starting hands.
pub const CLASSES: usize = 169;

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
    fn label(&self, _class: usize) -> String {
        String::new()
    }

    fn class(&self, _label: &str) -> Option<usize> {
        None
    }

    fn combos(&self) -> Vec<f64> {
        vec![0.0; CLASSES]
    }

    fn pairs(&self) -> Square {
        Square::new(vec![0.0; CLASSES * CLASSES])
    }
}

#[cfg(test)]
mod tests {
    use super::{CLASSES, Classes, Grid};
    use crate::domain::square::Matrix;

    #[test]
    fn labels_pairs_suited_and_offsuit_hands() {
        let labels: Vec<String> = [0, 1, 13, 168].map(|class| Grid.label(class)).into();
        assert_eq!(labels, ["AA", "AKs", "AKo", "22"]);
    }

    #[test]
    fn finds_the_class_of_a_label() {
        assert_eq!(
            ["AA", "AKs", "AKo", "72o", "Q7s", "XYz", "A"].map(|label| Grid.class(label)),
            [Some(0), Some(1), Some(13), Some(163), Some(33), None, None]
        );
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
