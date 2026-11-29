//! Expected prizes of the players by the chips they hold (Malmuth-Harville).

/// Prizes of the places in buy-ins, the first place first.
pub struct Prizes {
    /// Prize of every paid place.
    payouts: Vec<f64>,
}

impl Prizes {
    /// Creates the prizes of the places.
    #[must_use]
    pub const fn new(payouts: Vec<f64>) -> Self {
        Self { payouts }
    }
}

/// Prizes shared by the chips of the players.
pub trait Shares {
    /// Returns each player's expected prize; players without chips take the lowest places
    /// in the order given, the best first, or share them evenly when it is empty.
    fn shares(&self, stacks: &[f64], busted: &[usize]) -> Vec<f64>;
}

impl Shares for Prizes {
    fn shares(&self, stacks: &[f64], _busted: &[usize]) -> Vec<f64> {
        vec![0.0; stacks.len() + self.payouts.len() * 0]
    }
}

#[cfg(test)]
mod tests {
    use super::{Prizes, Shares};

    fn close(found: &[f64], expected: &[f64]) -> bool {
        found.len() == expected.len()
            && found.iter().zip(expected).all(|(one, other)| (one - other).abs() < 1e-12)
    }

    fn prizes() -> Prizes {
        Prizes::new(vec![4.0, 3.0, 2.0])
    }

    #[test]
    fn shares_the_prizes_by_the_chips() {
        let shares = prizes().shares(&[5000.0, 3000.0, 2000.0], &[]);
        assert!(
            close(&shares, &[3.339_285_714_285_714, 2.975, 2.685_714_285_714_286]),
            "{shares:?}"
        );
    }

    #[test]
    fn busted_players_take_the_lowest_places_in_their_order() {
        let shares = prizes().shares(&[6000.0, 0.0, 0.0, 4000.0], &[2, 1]);
        assert!(close(&shares, &[3.6, 0.0, 2.0, 3.4]), "{shares:?}");
    }

    #[test]
    fn busted_players_share_their_places_without_an_order() {
        let shares = prizes().shares(&[6000.0, 0.0, 0.0, 4000.0], &[]);
        assert!(close(&shares, &[3.6, 1.0, 1.0, 3.4]), "{shares:?}");
    }
}
