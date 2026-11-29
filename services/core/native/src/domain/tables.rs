//! Heads-up all-in tables of the 169 classes, measured once and embedded.

use crate::domain::square::Square;

/// Tables measured by the old project with 50000 boards per pair of classes.
pub struct Embedded;

/// Chances of every class against every class when two hands are all-in.
pub trait Showdowns {
    /// Returns the equity of the row against the column, a tie counted as half a win.
    fn wins(&self) -> Square;
    /// Returns the chance that the row and the column tie.
    fn ties(&self) -> Square;
}

impl Showdowns for Embedded {
    fn wins(&self) -> Square {
        Text::new(include_str!("../../data/equity_169.txt")).square()
    }

    fn ties(&self) -> Square {
        Text::new(include_str!("../../data/ties_169.txt")).square()
    }
}

/// Text of a table: rows of numbers separated by spaces.
struct Text {
    /// Body of the text.
    body: &'static str,
}

impl Text {
    /// Creates the text of a table.
    const fn new(body: &'static str) -> Self {
        Self { body }
    }

    /// Returns the table the text holds.
    fn square(&self) -> Square {
        Square::new(
            self.body
                .split_whitespace()
                .filter_map(|number| number.parse().ok())
                .collect(),
        )
    }
}

#[cfg(test)]
mod tests {
    use super::{Embedded, Showdowns};
    use crate::domain::cards::{CLASSES, Classes, Grid};
    use crate::domain::square::Matrix;

    fn class(label: &str) -> usize {
        Grid.class(label).unwrap_or(0)
    }

    #[test]
    fn aces_win_four_times_in_five_against_kings() {
        let wins = Embedded.wins();
        assert!((wins.at(class("AA"), class("KK")) - 0.82).abs() < 0.01);
    }

    #[test]
    fn equities_of_two_classes_add_up_to_one() {
        let wins = Embedded.wins();
        let worst = (0..CLASSES * CLASSES)
            .map(|cell| {
                let (row, column) = (cell / CLASSES, cell % CLASSES);
                (wins.at(row, column) + wins.at(column, row) - 1.0).abs()
            })
            .fold(0.0, f64::max);
        assert!(worst < 0.01, "{worst}");
    }

    #[test]
    fn suited_and_offsuit_ace_king_often_tie() {
        let ties = Embedded.ties();
        let tie = ties.at(class("AKs"), class("AKo"));
        assert!(tie > 0.3 && (tie - ties.at(class("AKo"), class("AKs"))).abs() < 0.01);
    }
}
