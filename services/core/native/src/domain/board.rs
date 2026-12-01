//! One round of fictitious play: the values of every decision against the ranges in use.

use crate::domain::cards::CLASSES;
use crate::domain::square::{Matrix, Square};

/// Smallest weight that still counts, so empty ranges divide by something.
const SMALLEST: f64 = 1e-12;

/// Range of a decision with the values of playing every class and of folding.
pub type Answer = (Vec<f64>, (Vec<f64>, f64));

/// Ranges of every decision: how often every class plays.
pub struct Ranges {
    /// Shove of every opener but the big blind.
    pushes: Vec<Vec<f64>>,
    /// Call of every pair of an opener and a player behind, in the order of the pairs.
    calls: Vec<Vec<f64>>,
}

impl Ranges {
    /// Creates the ranges.
    #[must_use]
    pub const fn new(pushes: Vec<Vec<f64>>, calls: Vec<Vec<f64>>) -> Self {
        Self { pushes, calls }
    }

    /// Returns the ranges moved toward the best responses by a step, and the largest move.
    pub(crate) fn toward(&self, values: &Values, step: &Step, forced: bool) -> (Self, f64) {
        let pushes: Vec<(Vec<f64>, f64)> = self
            .pushes
            .iter()
            .zip(&values.pushes)
            .enumerate()
            .map(|(opener, (range, value))| {
                if forced && opener == 0 {
                    (range.clone(), 0.0)
                } else {
                    step.moved(range, value)
                }
            })
            .collect();
        let calls: Vec<(Vec<f64>, f64)> = self
            .calls
            .iter()
            .zip(&values.calls)
            .map(|(range, value)| step.moved(range, value))
            .collect();
        let largest = pushes
            .iter()
            .chain(&calls)
            .map(|(_, change)| *change)
            .fold(0.0, f64::max);
        let ranges = Self::new(
            pushes.into_iter().map(|(range, _)| range).collect(),
            calls.into_iter().map(|(range, _)| range).collect(),
        );
        (ranges, largest)
    }

    /// Returns the shoves and the calls.
    pub(crate) fn lines(self) -> (Vec<Vec<f64>>, Vec<Vec<f64>>) {
        (self.pushes, self.calls)
    }

    /// Returns the shoves, then the calls, each with its values.
    pub(crate) fn decisions(self, values: Values) -> Vec<Answer> {
        self.pushes
            .into_iter()
            .chain(self.calls)
            .zip(values.pushes.into_iter().chain(values.calls))
            .collect()
    }
}

/// Step of fictitious play: how far the ranges move toward the best responses.
pub struct Step {
    /// Share of the way to go, from 0 to 1.
    size: f64,
}

impl Step {
    /// Creates a step.
    #[must_use]
    pub const fn new(size: f64) -> Self {
        Self { size }
    }

    /// Returns a range moved toward playing the classes worth more played, and the largest move.
    pub(crate) fn moved(&self, range: &[f64], value: &(Vec<f64>, f64)) -> (Vec<f64>, f64) {
        let next: Vec<f64> = range
            .iter()
            .zip(&value.0)
            .map(|(play, gain)| {
                let best = if *gain > value.1 { 1.0 } else { 0.0 };
                self.size.mul_add(best - play, *play)
            })
            .collect();
        let change = next
            .iter()
            .zip(range)
            .map(|(new, old)| (new - old).abs())
            .fold(0.0, f64::max);
        (next, change)
    }
}

/// Steps of fictitious play round after round, and when the ranges settle.
pub struct Schedule {
    /// Weight of the later rounds: round t enters the average with about t to this power less one.
    averaging: f64,
    /// Rounds played before the ranges may count as settled.
    warmup: usize,
    /// Largest move of a range that counts as settled.
    tolerance: f64,
}

impl Schedule {
    /// Creates a schedule.
    #[must_use]
    pub const fn new(averaging: f64, warmup: usize, tolerance: f64) -> Self {
        Self {
            averaging,
            warmup,
            tolerance,
        }
    }

    /// Returns the step of a round: later rounds move the ranges less.
    pub(crate) fn step(&self, round: usize) -> Step {
        let weight = f64::from(u32::try_from(round).unwrap_or(u32::MAX));
        Step::new(self.averaging / (weight + self.averaging + 1.0))
    }

    /// Tells whether the ranges settled: past the warm-up and moving less than the tolerance.
    pub(crate) fn settled(&self, round: usize, change: f64) -> bool {
        round > self.warmup && change < self.tolerance
    }
}

/// Values of every decision: the value of playing each class, and of folding.
pub struct Values {
    /// Value of every player before the cards are dealt.
    start: Vec<f64>,
    /// Values of the shoves.
    pushes: Vec<(Vec<f64>, f64)>,
    /// Values of the calls, in the order of the pairs.
    calls: Vec<(Vec<f64>, f64)>,
}

impl Values {
    /// Returns the value of every player before the cards are dealt.
    pub(crate) fn opening(&self) -> &[f64] {
        &self.start
    }
}

/// Values of the players after the hand of two players all-in ends.
pub struct Showdown {
    /// Values when the opener wins.
    win: Vec<f64>,
    /// Values when the caller wins.
    lose: Vec<f64>,
    /// Values of a split pot, less the mean of a win and a loss.
    tie: Vec<f64>,
}

impl Showdown {
    /// Creates the values of a showdown.
    #[must_use]
    pub const fn new(win: Vec<f64>, lose: Vec<f64>, tie: Vec<f64>) -> Self {
        Self { win, lose, tie }
    }

    /// Returns the value of a player when the opener has an equity and a chance to tie.
    pub(crate) fn end(&self, player: usize, equity: f64, tie: f64) -> f64 {
        tie.mul_add(
            self.tie[player],
            equity.mul_add(self.win[player], (1.0 - equity) * self.lose[player]),
        )
    }
}

/// Tables of the pairs of combos weighted by what the cards do.
pub struct Weights {
    /// Pairs of combos without a shared card.
    pairs: Square,
    /// Pairs of combos times the equity of the row.
    wins: Square,
    /// Pairs of combos times the chance of a tie.
    ties: Square,
    /// Pairs of combos of every row, summed.
    sums: Vec<f64>,
}

impl Weights {
    /// Creates the weighted tables.
    #[must_use]
    pub const fn new(pairs: Square, wins: Square, ties: Square, sums: Vec<f64>) -> Self {
        Self {
            pairs,
            wins,
            ties,
            sums,
        }
    }

    /// Returns, for every class, the pairs a range meets, with their equity and ties.
    fn against(&self, range: &[f64]) -> (Vec<f64>, Vec<f64>, Vec<f64>) {
        (
            self.pairs.times(range),
            self.wins.times(range),
            self.ties.times(range),
        )
    }
}

/// Everything a round needs that the ranges do not change.
pub struct Board {
    /// Pairs of an opener and a player behind him.
    pairs: Vec<(usize, usize)>,
    /// Weighted pairs of combos.
    weights: Weights,
    /// Combos of every class.
    combos: Vec<f64>,
    /// Values of the players when everybody folds to one of them.
    steals: Vec<Vec<f64>>,
    /// Values after the showdown of every pair.
    showdowns: Vec<Showdown>,
}

impl Board {
    /// Creates the board of a table.
    #[must_use]
    pub fn new(
        weights: Weights,
        combos: Vec<f64>,
        steals: Vec<Vec<f64>>,
        pairs: (Vec<(usize, usize)>, Vec<Showdown>),
    ) -> Self {
        Self {
            pairs: pairs.0,
            weights,
            combos,
            steals,
            showdowns: pairs.1,
        }
    }

    /// Returns the values of every decision against the ranges.
    pub(crate) fn evaluate(&self, ranges: &Ranges) -> Values {
        let stats: Vec<Called> = self
            .pairs
            .iter()
            .enumerate()
            .map(|(pair, &(opener, _))| self.called(ranges, pair, opener))
            .collect();
        let nodes = self.nodes(ranges, &stats);
        Values {
            start: nodes[0].clone(),
            pushes: (0..self.steals.len() - 1)
                .map(|opener| (self.shove(opener, &stats), nodes[opener + 1][opener]))
                .collect(),
            calls: self
                .pairs
                .iter()
                .enumerate()
                .map(|(pair, &(opener, caller))| {
                    let fold = self.after(opener, caller + 1, &stats)[caller];
                    (self.call(ranges, pair, caller), fold)
                })
                .collect(),
        }
    }

    /// Returns how a caller answers the shoves of the opener's range.
    fn called(&self, ranges: &Ranges, pair: usize, opener: usize) -> Called {
        let pushed = Shoves::new(&ranges.pushes[opener]).weights();
        let (reached, equity, tied) = self.weights.against(&ranges.calls[pair]);
        let shoves = Dot::new(&pushed);
        let mass = shoves.with(&reached);
        let (win, tie) = (
            shoves.with(&equity) / mass.max(SMALLEST),
            shoves.with(&tied) / mass.max(SMALLEST),
        );
        let showdown = &self.showdowns[pair];
        Called {
            chance: mass / shoves.with(&self.weights.sums),
            values: (0..self.steals.len())
                .map(|player| showdown.end(player, win, tie))
                .collect(),
            calls: Shares::new(&reached).of(&self.weights.sums),
            equity: Shares::new(&equity).of(&reached),
            ties: Shares::new(&tied).of(&reached),
        }
    }

    /// Returns the values when it is folded to every player in turn.
    fn nodes(&self, ranges: &Ranges, stats: &[Called]) -> Vec<Vec<f64>> {
        let walk = Walk::new(&self.steals, &self.combos);
        walk.nodes(&ranges.pushes, &|opener, caller| {
            self.answer(stats, opener, caller)
        })
    }

    /// Returns the values after the opener shoves and the players before `from` fold.
    fn after(&self, opener: usize, from: usize, stats: &[Called]) -> Vec<f64> {
        let walk = Walk::new(&self.steals, &self.combos);
        walk.after((opener, from), &|shover, caller| {
            self.answer(stats, shover, caller)
        })
    }

    /// Returns the chance that a player calls the opener's shove, and the values once he has.
    fn answer<'stats>(
        &self,
        stats: &'stats [Called],
        opener: usize,
        caller: usize,
    ) -> (f64, &'stats [f64]) {
        let found = &stats[self.pair(opener, caller)];
        (found.chance, &found.values)
    }

    /// Returns the value of shoving every class for the opener.
    fn shove(&self, opener: usize, stats: &[Called]) -> Vec<f64> {
        let mut gains = vec![0.0; CLASSES];
        let mut folded = vec![1.0; CLASSES];
        for caller in opener + 1..self.steals.len() {
            let pair = self.pair(opener, caller);
            let (called, showdown) = (&stats[pair], &self.showdowns[pair]);
            for class in 0..CLASSES {
                let end = showdown.end(opener, called.equity[class], called.ties[class]);
                gains[class] = (folded[class] * called.calls[class]).mul_add(end, gains[class]);
                folded[class] *= 1.0 - called.calls[class];
            }
        }
        gains
            .iter()
            .zip(&folded)
            .map(|(gain, left)| left.mul_add(self.steals[opener][opener], *gain))
            .collect()
    }

    /// Returns the value of calling with every class for the caller of a pair.
    fn call(&self, ranges: &Ranges, pair: usize, caller: usize) -> Vec<f64> {
        let pushed = Shoves::new(&ranges.pushes[self.pairs[pair].0]).weights();
        let (reached, equity, tied) = self.weights.against(&pushed);
        let showdown = &self.showdowns[pair];
        (0..CLASSES)
            .map(|class| {
                let win = equity[class] / reached[class];
                showdown.end(caller, 1.0 - win, tied[class] / reached[class])
            })
            .collect()
    }

    /// Returns the index of the pair of an opener and a caller.
    fn pair(&self, opener: usize, caller: usize) -> usize {
        self.pairs
            .iter()
            .position(|&pair| pair == (opener, caller))
            .unwrap_or_default()
    }
}

/// Players asked in turn whether they call a shove, until one does or all fold.
pub struct Walk<'table> {
    /// Values of the players when everybody folds to one of them.
    steals: &'table [Vec<f64>],
    /// Combos of every class.
    combos: &'table [f64],
}

/// Chance that a player calls the shove of an opener, and the values once he has.
type Calling<'values> = dyn Fn(usize, usize) -> (f64, &'values [f64]) + 'values;

impl<'table> Walk<'table> {
    /// Creates the walk of a table by its steals and the combos of the classes.
    #[must_use]
    pub const fn new(steals: &'table [Vec<f64>], combos: &'table [f64]) -> Self {
        Self { steals, combos }
    }

    /// Returns the values when it is folded to every player in turn.
    pub(crate) fn nodes(&self, pushes: &[Vec<f64>], calls: &Calling<'_>) -> Vec<Vec<f64>> {
        let players = self.steals.len();
        let total: f64 = self.combos.iter().sum();
        let mut nodes = vec![self.steals[players - 1].clone()];
        for opener in (0..players - 1).rev() {
            let shoves = Dot::new(&pushes[opener]).with(self.combos) / total;
            let behind = self.after((opener, opener + 1), calls);
            let node = behind
                .iter()
                .zip(&nodes[0])
                .map(|(shoved, folded)| shoves.mul_add(*shoved, (1.0 - shoves) * folded))
                .collect();
            nodes.insert(0, node);
        }
        nodes
    }

    /// Returns the values after the opener shoves and the players before `from` fold.
    pub(crate) fn after(&self, (opener, from): (usize, usize), calls: &Calling<'_>) -> Vec<f64> {
        let mut values = vec![0.0; self.steals.len()];
        let mut folded = 1.0;
        for caller in from..self.steals.len() {
            let (chance, ends) = calls(opener, caller);
            for (value, end) in values.iter_mut().zip(ends) {
                *value = (folded * chance).mul_add(*end, *value);
            }
            folded *= 1.0 - chance;
        }
        values
            .iter()
            .zip(&self.steals[opener])
            .map(|(value, stolen)| folded.mul_add(*stolen, *value))
            .collect()
    }
}

/// How the player of a pair answers the opener's shoves.
struct Called {
    /// Chance that he calls, over the opener's range.
    chance: f64,
    /// Values of the players once he has called.
    values: Vec<f64>,
    /// Chance that he calls each class of the opener.
    calls: Vec<f64>,
    /// Equity of each class of the opener when called.
    equity: Vec<f64>,
    /// Chance of a tie for each class of the opener when called.
    ties: Vec<f64>,
}

/// Range of an opener that every class shoves at least a little.
pub(crate) struct Shoves<'range> {
    /// How often every class shoves.
    range: &'range [f64],
}

impl<'range> Shoves<'range> {
    /// Creates the shoves of a range.
    pub(crate) const fn new(range: &'range [f64]) -> Self {
        Self { range }
    }

    /// Returns the weights of the classes, none of them zero.
    pub(crate) fn weights(&self) -> Vec<f64> {
        self.range.iter().map(|play| play + SMALLEST).collect()
    }
}

/// Parts of wholes, class by class.
struct Shares<'parts> {
    /// Parts of every class.
    parts: &'parts [f64],
}

impl<'parts> Shares<'parts> {
    /// Creates the parts.
    const fn new(parts: &'parts [f64]) -> Self {
        Self { parts }
    }

    /// Returns every part divided by its whole.
    fn of(&self, wholes: &[f64]) -> Vec<f64> {
        self.parts
            .iter()
            .zip(wholes)
            .map(|(part, whole)| part / whole.max(SMALLEST))
            .collect()
    }
}

/// Vector that is multiplied with others.
struct Dot<'vector> {
    /// Its values.
    values: &'vector [f64],
}

impl<'vector> Dot<'vector> {
    /// Creates the vector.
    const fn new(values: &'vector [f64]) -> Self {
        Self { values }
    }

    /// Returns the sum of the products with another vector.
    fn with(&self, other: &[f64]) -> f64 {
        self.values
            .iter()
            .zip(other)
            .map(|(one, two)| one * two)
            .sum()
    }
}

#[cfg(test)]
mod tests {
    use super::{Ranges, Schedule, Shoves, Step, Values};

    #[test]
    fn step_moves_toward_the_best_response_by_its_size() {
        let (range, change) = Step::new(0.25).moved(&[0.5, 0.5], &(vec![2.0, 0.0], 1.0));
        assert_eq!((range, change), (vec![0.625, 0.375], 0.125));
    }

    #[test]
    fn play_worth_no_more_than_a_fold_moves_toward_folding() {
        let (range, change) = Step::new(1.0).moved(&[0.5], &(vec![1.0], 1.0));
        assert_eq!((range, change), (vec![0.0], 0.5));
    }

    #[test]
    fn later_rounds_take_smaller_steps() {
        let moved = |round| {
            Schedule::new(4.0, 50, 1e-4)
                .step(round)
                .moved(&[0.0], &(vec![1.0], 0.0))
                .0
        };
        assert_eq!((moved(0), moved(1)), (vec![0.8], vec![4.0 / 6.0]));
    }

    #[test]
    fn ranges_settle_after_the_warmup_below_the_tolerance() {
        let schedule = Schedule::new(4.0, 50, 1e-4);
        let found = [(51, 0.0), (50, 0.0), (51, 1e-4), (60, 1e-5)]
            .map(|(round, change)| schedule.settled(round, change));
        assert_eq!(found, [true, false, false, true]);
    }

    #[test]
    fn every_class_shoves_at_least_a_little() {
        assert_eq!(Shoves::new(&[0.0, 1.0]).weights(), [1e-12, 1.0 + 1e-12]);
    }

    #[test]
    fn forced_first_player_keeps_playing_while_the_others_move() {
        let ranges = Ranges::new(vec![vec![1.0], vec![0.5]], Vec::new());
        let values = Values {
            start: Vec::new(),
            pushes: vec![(vec![0.0], 1.0), (vec![2.0], 1.0)],
            calls: Vec::new(),
        };
        let (moved, _) = ranges.toward(&values, &Step::new(1.0), true);
        assert_eq!(moved.pushes, [vec![1.0], vec![1.0]]);
    }
}
