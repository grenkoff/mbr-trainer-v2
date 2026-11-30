//! A final table: what every player is worth after each way the hand can end.

use crate::domain::icm::{Prizes, Shares};

/// Mystery bounties of a table in buy-ins.
#[derive(Clone, Copy)]
pub struct Bounties {
    /// Mean bounty paid for a knockout.
    mean: f64,
    /// Whether the bounties still to be won count, split by chips.
    future: bool,
}

impl Bounties {
    /// Creates the bounties of a table.
    #[must_use]
    pub const fn new(mean: f64, future: bool) -> Self {
        Self { mean, future }
    }
}

/// How a hand ended: the chips left, the bounties won, who busted and whether a pot was split.
pub struct Ending<'hand> {
    /// Chips of every player after the hand.
    after: &'hand [f64],
    /// Winners of the bounties of the hand, each with his share of a bounty.
    knockouts: &'hand [(usize, f64)],
    /// Players busted together, the best place first.
    busted: &'hand [usize],
    /// Whether tied hands split a pot.
    split: bool,
}

impl<'hand> Ending<'hand> {
    /// Creates the end of a hand.
    #[must_use]
    pub const fn new(
        after: &'hand [f64],
        knockouts: &'hand [(usize, f64)],
        busted: &'hand [usize],
        split: bool,
    ) -> Self {
        Self {
            after,
            knockouts,
            busted,
            split,
        }
    }

    /// Returns the chips of every player after the hand.
    pub(crate) const fn after(&self) -> &[f64] {
        self.after
    }

    /// Returns the winners of the bounties with their shares.
    pub(crate) const fn knockouts(&self) -> &[(usize, f64)] {
        self.knockouts
    }

    /// Returns the players busted together, the best place first.
    pub(crate) const fn busted(&self) -> &[usize] {
        self.busted
    }

    /// Tells whether tied hands split a pot.
    pub(crate) const fn split(&self) -> bool {
        self.split
    }
}

/// What the end of a hand is worth to every player, in buy-ins.
pub trait Worth: Send + Sync {
    /// Returns the value of every player after the hand.
    fn worth(&self, ending: &Ending<'_>) -> Vec<f64>;
}

/// Strategy: ICM of the prizes plus the bounties won in the hand and those still to come.
#[derive(Clone)]
pub struct Prized {
    /// Prizes of the places.
    prizes: Prizes,
    /// Bounties of the knockouts.
    bounties: Bounties,
}

impl Prized {
    /// Creates the worth of prizes and bounties.
    #[must_use]
    pub const fn new(prizes: Prizes, bounties: Bounties) -> Self {
        Self { prizes, bounties }
    }

    /// Returns the ICM of the chips after a hand, the busted players placed in their order.
    pub(crate) fn places(&self, after: &[f64], busted: &[usize]) -> Vec<f64> {
        self.prizes.shares(after, busted)
    }

    /// Returns the mean bounty of a knockout.
    pub(crate) const fn bounty(&self) -> f64 {
        self.bounties.mean
    }

    /// Returns the same prizes and bounties for a table of fewer players.
    pub(crate) fn fewer(&self, players: usize) -> Self {
        Self::new(self.prizes.first(players), self.bounties)
    }
}

impl Worth for Prized {
    fn worth(&self, ending: &Ending<'_>) -> Vec<f64> {
        let after = ending.after;
        let mut values = self.prizes.shares(after, ending.busted);
        for &(winner, share) in ending.knockouts {
            values[winner] = share.mul_add(self.bounties.mean, values[winner]);
        }
        if self.bounties.future {
            let alive = after.iter().filter(|&&chips| chips > 0.0).count();
            let left = f64::from(u32::try_from(alive).unwrap_or(1)) - 1.0;
            let total: f64 = after.iter().sum();
            for (value, chips) in values.iter_mut().zip(after) {
                *value += left * self.bounties.mean * chips / total;
            }
        }
        values
    }
}

/// Players of a final table in preflop order, the big blind last.
pub struct Table {
    /// Chips of every player before posting.
    stacks: Vec<f64>,
    /// Antes and blinds every player posts.
    posted: Vec<f64>,
    /// What the end of a hand is worth.
    worth: Box<dyn Worth>,
}

impl Table {
    /// Creates a table.
    #[must_use]
    pub fn new(stacks: Vec<f64>, posted: Vec<f64>, worth: Box<dyn Worth>) -> Self {
        Self {
            stacks,
            posted,
            worth,
        }
    }
}

/// Values of the players in buy-ins after the ways a hand ends.
pub trait Outcomes {
    /// Returns the number of players.
    fn seats(&self) -> usize;
    /// Returns the values when everybody folds to a player, who takes what was posted.
    fn steal(&self, taker: usize) -> Vec<f64>;
    /// Returns the values after an all-in of players ranked best first, ties in one group.
    fn allin(&self, ranking: &[Vec<usize>]) -> Vec<f64>;
}

impl Outcomes for Table {
    fn seats(&self) -> usize {
        self.stacks.len()
    }

    fn steal(&self, taker: usize) -> Vec<f64> {
        let mut after = self.behind();
        after[taker] += self.posted.iter().sum::<f64>();
        self.worth.worth(&Ending::new(&after, &[], &[], false))
    }

    fn allin(&self, ranking: &[Vec<usize>]) -> Vec<f64> {
        Allin::new(self, ranking).values()
    }
}

impl Table {
    /// Returns the chips every player keeps behind what was posted.
    fn behind(&self) -> Vec<f64> {
        self.stacks
            .iter()
            .zip(&self.posted)
            .map(|(stack, posted)| stack - posted)
            .collect()
    }
}

/// All-in of some players of a table, ranked by their hands.
struct Allin<'table> {
    /// Table of the hand.
    table: &'table Table,
    /// Groups of the players all-in, the best hands first; a group holds tied hands.
    ranking: &'table [Vec<usize>],
}

impl<'table> Allin<'table> {
    /// Creates the all-in of ranked players.
    const fn new(table: &'table Table, ranking: &'table [Vec<usize>]) -> Self {
        Self { table, ranking }
    }

    /// Returns the values after the pots are paid, knockouts included.
    fn values(&self) -> Vec<f64> {
        let risks = self.risks();
        let mut after = self.table.behind();
        for &(player, risk) in &risks {
            after[player] = self.table.stacks[player] - risk;
        }
        let layers = self.layers(&risks, &mut after);
        let mut busted: Vec<usize> = risks
            .iter()
            .map(|&(player, _)| player)
            .filter(|&player| after[player] <= 0.0)
            .collect();
        let knockouts: Vec<(usize, f64)> = risks
            .iter()
            .filter(|(player, _)| busted.contains(player))
            .flat_map(|&(_, risk)| layers.knockout(risk))
            .collect();
        busted.sort_by(|one, other| self.table.stacks[*other].total_cmp(&self.table.stacks[*one]));
        let order = if busted.len() > 1 { busted } else { Vec::new() };
        let split = self.ranking.iter().any(|group| group.len() > 1);
        self.table
            .worth
            .worth(&Ending::new(&after, &knockouts, &order, split))
    }

    /// Returns every player all-in with the chips he risks, at most the second largest stack.
    fn risks(&self) -> Vec<(usize, f64)> {
        let players: Vec<usize> = self.ranking.iter().flatten().copied().collect();
        let mut stacks: Vec<f64> = players
            .iter()
            .map(|&player| self.table.stacks[player])
            .collect();
        stacks.sort_by(f64::total_cmp);
        let cap = stacks.iter().rev().nth(1).copied().unwrap_or(0.0);
        players
            .iter()
            .map(|&player| (player, self.table.stacks[player].min(cap)))
            .collect()
    }

    /// Pays every layer of the pot to its best hands and returns the layers with their winners.
    fn layers(&self, risks: &[(usize, f64)], after: &mut [f64]) -> Layers {
        let mut levels: Vec<f64> = risks.iter().map(|&(_, risk)| risk).collect();
        levels.sort_by(f64::total_cmp);
        levels.dedup();
        let all_in: Vec<usize> = risks.iter().map(|&(player, _)| player).collect();
        let mut pot: f64 = (0..self.table.posted.len())
            .filter(|player| !all_in.contains(player))
            .map(|player| self.table.posted[player])
            .sum();
        let mut previous = 0.0;
        let mut layers = Vec::new();
        for level in levels {
            let eligible: Vec<usize> = risks
                .iter()
                .filter(|&&(_, risk)| risk >= level)
                .map(|&(player, _)| player)
                .collect();
            let winners = self.best(&eligible);
            pot = (level - previous)
                .mul_add(f64::from(u32::try_from(eligible.len()).unwrap_or(0)), pot);
            let count = f64::from(u32::try_from(winners.len()).unwrap_or(1));
            for &winner in &winners {
                after[winner] += pot / count;
            }
            pot = 0.0;
            previous = level;
            layers.push((level, winners));
        }
        Layers::new(layers)
    }

    /// Returns the players with the best hands among the eligible ones.
    fn best(&self, eligible: &[usize]) -> Vec<usize> {
        self.ranking
            .iter()
            .map(|group| {
                group
                    .iter()
                    .copied()
                    .filter(|player| eligible.contains(player))
                    .collect::<Vec<usize>>()
            })
            .find(|group| !group.is_empty())
            .unwrap_or_default()
    }
}

/// Layers of the pots of an all-in with the players who won each.
struct Layers {
    /// Chips each player put into the layer, with its winners.
    list: Vec<(f64, Vec<usize>)>,
}

impl Layers {
    /// Creates the layers of the pots.
    const fn new(list: Vec<(f64, Vec<usize>)>) -> Self {
        Self { list }
    }

    /// Returns who wins the bounty of a player busted risking so many chips, and the share.
    fn knockout(&self, risk: f64) -> Vec<(usize, f64)> {
        let winners = self
            .list
            .iter()
            .find(|(level, _)| level.total_cmp(&risk).is_eq())
            .map(|(_, winners)| winners.clone())
            .unwrap_or_default();
        let share = 1.0 / f64::from(u32::try_from(winners.len()).unwrap_or(1));
        winners.into_iter().map(|winner| (winner, share)).collect()
    }
}

#[cfg(test)]
mod tests {
    use super::{Bounties, Outcomes, Prized, Table};
    use crate::domain::icm::Prizes;

    fn table(stacks: &[f64], posted: &[f64], bounty: f64, future: bool) -> Table {
        Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(bounty, future),
            )),
        )
    }

    fn three() -> Table {
        table(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.945,
            true,
        )
    }

    fn close(found: &[f64], expected: &[f64]) -> bool {
        found.len() == expected.len()
            && found
                .iter()
                .zip(expected)
                .all(|(one, other)| (one - other).abs() < 1e-9)
    }

    #[test]
    fn steal_takes_what_everybody_posted() {
        let values = three().steal(1);
        assert!(
            close(
                &values,
                &[
                    4.061_677_985_948_478,
                    3.737_027_577_465_006,
                    3.091_294_436_586_516
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn heads_up_winner_takes_the_bounty_of_the_loser() {
        let values =
            table(&[9000.0, 6000.0], &[750.0, 1350.0], 0.945, true).allin(&[vec![0], vec![1]]);
        assert!(close(&values, &[4.945, 3.0]), "{values:?}");
    }

    #[test]
    fn showdown_leaves_the_others_their_chips_behind() {
        let values = three().allin(&[vec![0], vec![2]]);
        assert!(
            close(
                &values,
                &[5.367_731_481_481_482, 3.522_268_518_518_519, 2.0]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn tied_hands_split_the_pot() {
        let values = three().allin(&[vec![0, 2]]);
        assert!(
            close(
                &values,
                &[
                    4.123_405_526_888_655,
                    3.372_653_247_318_852,
                    3.393_941_225_792_492
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn without_bounties_values_are_the_prizes_alone() {
        let values = table(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.0,
            false,
        )
        .steal(2);
        assert!(
            close(
                &values,
                &[
                    3.220_418_848_167_539,
                    2.858_129_006_617_939,
                    2.921_452_145_214_522
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn player_busted_out_of_the_money_wins_nothing() {
        let values = table(
            &[12500.0, 18000.0, 9350.0, 6150.0],
            &[150.0, 150.0, 750.0, 1350.0],
            0.945,
            true,
        )
        .allin(&[vec![0], vec![3]]);
        assert!(
            close(
                &values,
                &[
                    4.965_471_056_031_004,
                    3.885_533_124_248_152,
                    2.983_995_819_720_845,
                    0.0
                ]
            ),
            "{values:?}"
        );
    }

    fn four() -> Table {
        table(
            &[12500.0, 18000.0, 9350.0, 6150.0],
            &[150.0, 150.0, 750.0, 1350.0],
            0.945,
            true,
        )
    }

    #[test]
    fn players_busted_together_finish_in_the_order_of_their_stacks() {
        let values = four().allin(&[vec![1], vec![0], vec![3]]);
        assert!(
            close(
                &values,
                &[2.0, 6.471_369_565_217_392, 3.363_630_434_782_608_7, 0.0]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn side_pot_goes_to_the_best_hand_that_paid_into_it() {
        let values = four().allin(&[vec![3], vec![0, 1]]);
        assert!(
            close(
                &values,
                &[
                    1.981_091_086_080_089_4,
                    3.154_462_211_310_004_7,
                    2.537_637_224_018_266_7,
                    4.161_809_478_591_638
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn tied_winners_share_the_bounty_of_the_player_they_bust() {
        let values = four().allin(&[vec![0, 1], vec![3]]);
        assert!(
            close(
                &values,
                &[
                    4.204_002_045_775_363,
                    4.641_154_945_295_778,
                    2.989_843_008_928_859_5,
                    0.0
                ]
            ),
            "{values:?}"
        );
    }

    #[test]
    fn player_busted_alone_shares_the_last_places_with_a_player_left_without_chips() {
        let values = table(
            &[800.0, 20000.0, 6000.0, 9000.0],
            &[800.0, 175.0, 175.0, 1575.0],
            0.945,
            true,
        )
        .allin(&[vec![1], vec![2]]);
        assert!(
            (values[0] - 1.0).abs() < 1e-9 && (values[2] - 1.0).abs() < 1e-9,
            "{values:?}"
        );
    }
}
