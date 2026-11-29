//! Values for every two classes of starting hands.

use crate::domain::cards::CLASSES;

/// Square table of a value for every class against every class.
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
}

impl Matrix for Square {
    fn at(&self, row: usize, column: usize) -> f64 {
        self.cells[row * CLASSES + column]
    }
}
