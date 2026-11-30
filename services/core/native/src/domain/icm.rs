//! Expected prizes of the players by the chips they hold (Malmuth-Harville).

/// Prizes of the places in buy-ins, the first place first.
#[derive(Clone)]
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

    /// Returns the prizes of the first places, at most so many.
    pub(crate) fn first(&self, places: usize) -> Self {
        Self::new(self.payouts.iter().take(places).copied().collect())
    }
}

/// Prizes shared by the chips of the players.
pub trait Shares {
    /// Returns every expected prize; players without chips take the last places in order or share them.
    fn shares(&self, stacks: &[f64], busted: &[usize]) -> Vec<f64>;
}

impl Shares for Prizes {
    fn shares(&self, stacks: &[f64], busted: &[usize]) -> Vec<f64> {
        let alive: Vec<usize> = (0..stacks.len())
            .filter(|&player| stacks[player] > 0.0)
            .collect();
        let total = alive.iter().map(|&player| stacks[player]).sum();
        let harville = Harville::new(stacks, &self.payouts, alive.len());
        let dead = Dead::new(stacks, &self.payouts, alive.len());
        harville
            .spread(&alive, total, 1.0)
            .iter()
            .zip(dead.places(busted))
            .map(|(won, left)| won + left)
            .collect()
    }
}

/// Places that players with chips win one after another, by their chips.
struct Harville<'table> {
    /// Chips of every player.
    stacks: &'table [f64],
    /// Prizes of the places.
    payouts: &'table [f64],
    /// Number of players with chips.
    alive: usize,
}

impl<'table> Harville<'table> {
    /// Creates the places of the players with chips.
    const fn new(stacks: &'table [f64], payouts: &'table [f64], alive: usize) -> Self {
        Self {
            stacks,
            payouts,
            alive,
        }
    }

    /// Returns what the remaining players win from the next place on, reached with a chance.
    fn spread(&self, remaining: &[usize], total: f64, chance: f64) -> Vec<f64> {
        let place = self.alive - remaining.len();
        let mut shares = vec![0.0; self.stacks.len()];
        let Some(&prize) = self.payouts.get(place) else {
            return shares;
        };
        for &player in remaining {
            let reach = chance * self.stacks[player] / total;
            shares[player] = reach.mul_add(prize, shares[player]);
            let rest: Vec<usize> = remaining
                .iter()
                .copied()
                .filter(|&other| other != player)
                .collect();
            let deeper = self.spread(&rest, total - self.stacks[player], reach);
            shares
                .iter_mut()
                .zip(deeper)
                .for_each(|(share, more)| *share += more);
        }
        shares
    }
}

/// Lowest places, taken by the players without chips.
struct Dead<'table> {
    /// Chips of every player.
    stacks: &'table [f64],
    /// Prizes of the places.
    payouts: &'table [f64],
    /// Number of players with chips, so the first place of the dead.
    alive: usize,
}

impl<'table> Dead<'table> {
    /// Creates the places of the players without chips.
    const fn new(stacks: &'table [f64], payouts: &'table [f64], alive: usize) -> Self {
        Self {
            stacks,
            payouts,
            alive,
        }
    }

    /// Returns the prize of every dead player, in the order given or shared evenly.
    fn places(&self, busted: &[usize]) -> Vec<f64> {
        let prize = |place: usize| self.payouts.get(place).copied().unwrap_or(0.0);
        let mut shares = vec![0.0; self.stacks.len()];
        if busted.is_empty() {
            let dead: Vec<usize> = (0..self.stacks.len())
                .filter(|&player| self.stacks[player] <= 0.0)
                .collect();
            let pool: f64 = (self.alive..self.stacks.len()).map(prize).sum();
            let count = f64::from(u32::try_from(dead.len()).unwrap_or(1));
            for player in dead {
                shares[player] = pool / count;
            }
        } else {
            busted
                .iter()
                .enumerate()
                .for_each(|(offset, &player)| shares[player] = prize(self.alive + offset));
        }
        shares
    }
}

#[cfg(test)]
mod tests {
    use super::{Prizes, Shares};

    fn close(found: &[f64], expected: &[f64]) -> bool {
        found.len() == expected.len()
            && found
                .iter()
                .zip(expected)
                .all(|(one, other)| (one - other).abs() < 1e-12)
    }

    fn prizes() -> Prizes {
        Prizes::new(vec![4.0, 3.0, 2.0])
    }

    #[test]
    fn shares_the_prizes_by_the_chips() {
        let shares = prizes().shares(&[5000.0, 3000.0, 2000.0], &[]);
        assert!(
            close(
                &shares,
                &[3.339_285_714_285_714, 2.975, 2.685_714_285_714_286]
            ),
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
