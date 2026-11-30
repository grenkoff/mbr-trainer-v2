//! Decisions of the old solver that the tests compare the solutions with.

use crate::domain::cards::{Classes, Grid};
use crate::domain::game::{Choice, Decision};

/// Decision of the old solver: key, range in percent, value of a fold, and some classes.
pub type Expected = (
    &'static [usize],
    f64,
    f64,
    &'static [(&'static str, f64, f64)],
);

/// Decisions of the old solver at one spot.
pub struct Golden {
    /// Every decision expected.
    expected: &'static [Expected],
}

impl Golden {
    /// Creates the decisions expected at a spot.
    pub const fn new(expected: &'static [Expected]) -> Self {
        Self { expected }
    }

    /// Fails unless the decisions found are those of the old solver, within its precision.
    pub(crate) fn check(&self, decisions: &[Decision]) {
        let combos = Grid.combos();
        for (key, range, fold, hands) in self.expected {
            let found = decisions.iter().find(|decision| decision.key() == *key);
            assert!(found.is_some(), "no decision {key:?}");
            let Some(decision) = found else { continue };
            let played = decision.play().iter().zip(&combos);
            let share = played.map(|(play, count)| play * count).sum::<f64>() / 13.26;
            assert!((share - range).abs() < 0.5, "{key:?} {share}");
            assert!((decision.fold() - fold).abs() < 1e-3, "{key:?}");
            for (label, play, gain) in *hands {
                let class = Grid.class(label).unwrap_or(0);
                let (played, gained) = (decision.play()[class], decision.gain()[class]);
                assert!((played - play).abs() < 0.05, "{key:?} {label} {played}");
                assert!((gained - gain).abs() < 1e-3, "{key:?} {label} {gained}");
            }
        }
    }
}
