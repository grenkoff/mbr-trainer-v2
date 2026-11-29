//! Values for every two classes of starting hands.

use crate::domain::cards::CLASSES;

/// Square table of a value for every class against every class.
#[derive(Clone)]
pub struct Square {
    /// Values row by row: the row is the first class.
    cells: Vec<f64>,
}

impl Square {
    /// Creates a table from its values row by row.
    #[must_use]
    pub const fn new(cells: Vec<f64>) -> Self {
        Self { cells }
    }
}

/// Square table read and combined with ranges.
pub trait Matrix {
    /// Returns the value of a class in the row against a class in the column.
    fn at(&self, row: usize, column: usize) -> f64;
    /// Returns, for every row, the sum of its values weighted by the vector.
    fn times(&self, vector: &[f64]) -> Vec<f64>;
    /// Returns the table of the products of this table and another, cell by cell.
    #[must_use]
    fn masked(&self, other: &Self) -> Self;
}

impl Matrix for Square {
    fn at(&self, row: usize, column: usize) -> f64 {
        self.cells[row * CLASSES + column]
    }

    fn times(&self, vector: &[f64]) -> Vec<f64> {
        self.cells
            .chunks(CLASSES)
            .map(|row| {
                row.iter()
                    .zip(vector)
                    .map(|(cell, weight)| cell * weight)
                    .sum()
            })
            .collect()
    }

    fn masked(&self, other: &Self) -> Self {
        Self::new(
            self.cells
                .iter()
                .zip(&other.cells)
                .map(|(left, right)| left * right)
                .collect(),
        )
    }
}
