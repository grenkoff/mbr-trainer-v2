//! Push/fold at a final table without overcalls, solved by fictitious play.

use crate::domain::board::{Board, Ranges, Schedule, Showdown, Values, Weights};
use crate::domain::cards::CLASSES;
use crate::domain::square::{Matrix, Square};
use crate::domain::table::{Outcomes, Table};

/// Most rounds of fictitious play.
const ROUNDS: usize = 300;
/// Rounds played before the ranges may count as settled.
const WARMUP: usize = 50;
/// Largest move of a range that counts as settled.
const TOLERANCE: f64 = 1e-4;
/// Weight of the later rounds: round t enters the average with a weight of about t cubed.
const AVERAGING: f64 = 4.0;

/// What the cards of the classes do against each other.
#[derive(Clone)]
pub struct Deck {
    /// Pairs of combos without a shared card, for every two classes.
    pairs: Square,
    /// Heads-up equity of the row against the column.
    wins: Square,
    /// Chance that the row and the column tie.
    ties: Square,
    /// Number of combos of every class.
    combos: Vec<f64>,
}

impl Deck {
    /// Creates the deck from its tables.
    #[must_use]
    pub const fn new(pairs: Square, wins: Square, ties: Square, combos: Vec<f64>) -> Self {
        Self {
            pairs,
            wins,
            ties,
            combos,
        }
    }
}

/// Hand of a final table about to be played as push/fold.
pub struct Spot {
    /// Table and its values.
    table: Table,
    /// Cards of the classes.
    deck: Deck,
    /// Whether the first player is all-in from posting and so always plays.
    forced: bool,
}

impl Spot {
    /// Creates a spot.
    #[must_use]
    pub const fn new(table: Table, deck: Deck, forced: bool) -> Self {
        Self {
            table,
            deck,
            forced,
        }
    }
}

/// Decision of one player at one node: shove or fold, or call or fold.
pub struct Decision {
    /// The opener, then the caller for a call.
    key: Vec<usize>,
    /// How often every class plays.
    play: Vec<f64>,
    /// Value of playing every class, in buy-ins.
    gain: Vec<f64>,
    /// Value of folding, in buy-ins.
    fold: f64,
}

impl Decision {
    /// Creates a decision.
    #[must_use]
    pub const fn new(key: Vec<usize>, play: Vec<f64>, gain: Vec<f64>, fold: f64) -> Self {
        Self {
            key,
            play,
            gain,
            fold,
        }
    }
}

/// Decision as a solution shows it.
pub trait Choice {
    /// Returns the opener, then the caller for a call.
    fn key(&self) -> &[usize];
    /// Returns how often every class plays.
    fn play(&self) -> &[f64];
    /// Returns the value of playing every class.
    fn gain(&self) -> &[f64];
    /// Returns the value of folding.
    fn fold(&self) -> f64;
}

impl Choice for Decision {
    fn key(&self) -> &[usize] {
        &self.key
    }

    fn play(&self) -> &[f64] {
        &self.play
    }

    fn gain(&self) -> &[f64] {
        &self.gain
    }

    fn fold(&self) -> f64 {
        self.fold
    }
}

/// Spot that has an equilibrium.
pub trait Equilibrium {
    /// Returns every decision of the equilibrium: the shoves, then the calls.
    fn solve(&self) -> Vec<Decision>;
    /// Returns the value of every player before the cards are dealt, when all play the equilibrium.
    fn start(&self) -> Vec<f64>;
}

impl Equilibrium for Spot {
    fn solve(&self) -> Vec<Decision> {
        let (openers, pairs, ranges, values) = self.settle();
        let keys = openers
            .iter()
            .map(|&opener| vec![opener])
            .chain(pairs.iter().map(|&(opener, caller)| vec![opener, caller]));
        keys.zip(ranges.decisions(values))
            .map(|(key, (play, (gain, fold)))| Decision::new(key, play, gain, fold))
            .collect()
    }

    fn start(&self) -> Vec<f64> {
        self.settle().3.opening().to_vec()
    }
}

impl Spot {
    /// Plays fictitious play until the ranges settle; returns the openers, the pairs, the ranges and their values.
    fn settle(&self) -> (Vec<usize>, Vec<(usize, usize)>, Ranges, Values) {
        let openers = self.openers();
        let pairs = self.pairs(&openers);
        let board = self.board(&pairs);
        let mut ranges = Ranges::new(
            openers
                .iter()
                .map(|&opener| vec![if self.forced && opener == 0 { 1.0 } else { 0.5 }; CLASSES])
                .collect(),
            vec![vec![0.5; CLASSES]; pairs.len()],
        );
        let schedule = Schedule::new(AVERAGING, WARMUP, TOLERANCE);
        let mut values = board.evaluate(&ranges);
        for round in 0..ROUNDS {
            let (next, change) = ranges.toward(&values, &schedule.step(round), self.forced);
            ranges = next;
            values = board.evaluate(&ranges);
            if schedule.settled(round, change) {
                break;
            }
        }
        (openers, pairs, ranges, values)
    }

    /// Returns every player who may open: all but the big blind.
    fn openers(&self) -> Vec<usize> {
        (0..self.table.seats() - 1).collect()
    }

    /// Returns every pair of an opener and a player behind him.
    fn pairs(&self, openers: &[usize]) -> Vec<(usize, usize)> {
        let players = self.table.seats();
        openers
            .iter()
            .flat_map(|&opener| (opener + 1..players).map(move |caller| (opener, caller)))
            .collect()
    }

    /// Returns the board of the spot: its tables and the values of every way the hand ends.
    fn board(&self, pairs: &[(usize, usize)]) -> Board {
        let showdowns = pairs
            .iter()
            .map(|&(opener, caller)| {
                let win = self.table.allin(&[vec![opener], vec![caller]]);
                let lose = self.table.allin(&[vec![caller], vec![opener]]);
                let split = self.table.allin(&[vec![opener, caller]]);
                let tie = split
                    .iter()
                    .zip(win.iter().zip(&lose))
                    .map(|(tied, (won, lost))| tied - (won + lost) / 2.0)
                    .collect();
                Showdown::new(win, lose, tie)
            })
            .collect();
        let pairs_of = &self.deck.pairs;
        let weights = Weights::new(
            pairs_of.clone(),
            pairs_of.masked(&self.deck.wins),
            pairs_of.masked(&self.deck.ties),
            pairs_of.times(&vec![1.0; CLASSES]),
        );
        Board::new(
            weights,
            self.deck.combos.clone(),
            (0..self.table.seats())
                .map(|taker| self.table.steal(taker))
                .collect(),
            (pairs.to_vec(), showdowns),
        )
    }
}

#[cfg(test)]
mod tests {
    use super::{Choice, Deck, Equilibrium, Spot};
    use crate::domain::cards::{Classes, Grid};
    use crate::domain::icm::Prizes;
    use crate::domain::table::{Bounties, Prized, Table};
    use crate::domain::tables::{Embedded, Showdowns};

    type Expected = (
        &'static [usize],
        f64,
        f64,
        &'static [(&'static str, f64, f64)],
    );

    fn deck() -> Deck {
        Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        )
    }

    fn spot(stacks: &[f64], posted: &[f64], bounty: f64, future: bool) -> Spot {
        let table = Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(bounty, future),
            )),
        );
        Spot::new(table, deck(), false)
    }

    fn assert_matches(spot: &Spot, expected: &[Expected]) {
        let decisions = spot.solve();
        let combos = Grid.combos();
        for (key, range, fold, hands) in expected {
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

    #[test]
    fn first_player_all_in_from_posting_always_plays() {
        let table = Table::new(
            vec![800.0, 20000.0, 6000.0, 9000.0],
            vec![800.0, 175.0, 175.0, 1575.0],
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(0.945, true),
            )),
        );
        let decisions = Spot::new(table, deck(), true).solve();
        let opener = decisions.iter().find(|decision| decision.key() == [0]);
        let always = |play: &f64| (play - 1.0).abs() < 1e-12;
        assert!(opener.is_some_and(|decision| decision.play().iter().all(always)));
    }

    #[test]
    fn decisions_are_the_shoves_then_the_calls() {
        let decisions = spot(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.0,
            false,
        )
        .solve();
        let keys: Vec<&[usize]> = decisions.iter().map(Choice::key).collect();
        assert_eq!(keys, [&[0][..], &[1], &[0, 1], &[0, 2], &[1, 2]]);
    }

    #[test]
    fn players_start_with_their_values_in_the_equilibrium() {
        let close = |found: Vec<f64>, expected: &[f64]| {
            found.len() == expected.len()
                && found
                    .iter()
                    .zip(expected)
                    .all(|(one, other)| (one - other).abs() < 1e-3)
        };
        let heads_up = spot(&[9000.0, 6000.0], &[750.0, 1350.0], 0.945, true).start();
        let three = spot(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.945,
            true,
        )
        .start();
        assert!(close(heads_up, &[4.175_567, 3.769_433]));
        assert!(close(three, &[4.129_992, 3.513_410, 3.246_599]));
    }

    #[test]
    fn heads_up_matches_the_old_solver() {
        assert_matches(
            &spot(&[9000.0, 6000.0], &[750.0, 1350.0], 0.945, true),
            HEADS_UP,
        );
    }

    #[test]
    fn three_handed_matches_the_old_solver() {
        let spot = spot(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.945,
            true,
        );
        assert_matches(&spot, THREE);
    }

    #[test]
    fn three_handed_icm_without_bounties_matches_the_old_solver() {
        let spot = spot(
            &[12000.0, 8000.0, 7000.0],
            &[150.0, 750.0, 1350.0],
            0.0,
            false,
        );
        assert_matches(&spot, THREE_ICM);
    }

    #[test]
    fn four_handed_matches_the_old_solver() {
        let spot = spot(
            &[12500.0, 18000.0, 9350.0, 6150.0],
            &[150.0, 150.0, 750.0, 1350.0],
            0.945,
            true,
        );
        assert_matches(&spot, FOUR);
    }

    /// Decisions of the old solver at the spot `heads_up`.
    const HEADS_UP: &[Expected] = &[
        (
            &[0, 1],
            69.092,
            3.602_950,
            &[
                ("AA", 1.000, 4.322_840),
                ("KQs", 1.000, 3.962_497),
                ("A5o", 1.000, 3.854_548),
                ("T9s", 1.000, 3.759_297),
                ("72o", 0.000, 3.487_530),
                ("22", 1.000, 3.761_543),
                ("K9o", 1.000, 3.853_548),
                ("Q7s", 1.000, 3.779_536),
            ],
        ),
        (
            &[0],
            75.425,
            4.069_750,
            &[
                ("AA", 1.000, 4.590_227),
                ("KQs", 1.000, 4.343_998),
                ("A5o", 1.000, 4.267_154),
                ("T9s", 1.000, 4.191_660),
                ("72o", 0.000, 4.005_237),
                ("22", 1.000, 4.202_237),
                ("K9o", 1.000, 4.265_444),
                ("Q7s", 1.000, 4.209_331),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `three`.
    const THREE: &[Expected] = &[
        (
            &[0, 1],
            24.481,
            3.431_525,
            &[
                ("AA", 1.000, 4.354_072),
                ("KQs", 1.000, 3.663_337),
                ("A5o", 1.000, 3.476_089),
                ("T9s", 0.000, 3.321_504),
                ("72o", 0.000, 2.857_558),
                ("22", 0.000, 3.335_557),
                ("K9o", 1.000, 3.460_599),
                ("Q7s", 0.000, 3.298_152),
            ],
        ),
        (
            &[0, 2],
            39.191,
            3.119_560,
            &[
                ("AA", 1.000, 4.073_134),
                ("KQs", 1.000, 3.464_090),
                ("A5o", 1.000, 3.298_146),
                ("T9s", 1.000, 3.162_883),
                ("72o", 0.000, 2.754_363),
                ("22", 1.000, 3.175_815),
                ("K9o", 1.000, 3.285_102),
                ("Q7s", 1.000, 3.142_231),
            ],
        ),
        (
            &[0],
            60.377,
            4.053_006,
            &[
                ("AA", 1.000, 4.691_810),
                ("KQs", 1.000, 4.296_288),
                ("A5o", 1.000, 4.212_756),
                ("T9s", 1.000, 4.138_431),
                ("72o", 0.000, 3.970_729),
                ("22", 1.000, 4.199_445),
                ("K9o", 1.000, 4.160_885),
                ("Q7s", 1.000, 4.102_123),
            ],
        ),
        (
            &[1, 2],
            60.764,
            3.091_294,
            &[
                ("AA", 1.000, 4.097_712),
                ("KQs", 1.000, 3.550_580),
                ("A5o", 1.000, 3.402_100),
                ("T9s", 1.000, 3.284_499),
                ("72o", 0.000, 2.822_810),
                ("22", 1.000, 3.225_363),
                ("K9o", 1.000, 3.396_922),
                ("Q7s", 1.000, 3.302_423),
            ],
        ),
        (
            &[1],
            89.119,
            3.365_629,
            &[
                ("AA", 1.000, 4.247_658),
                ("KQs", 1.000, 3.842_211),
                ("A5o", 1.000, 3.720_604),
                ("T9s", 1.000, 3.583_585),
                ("72o", 0.000, 3.315_781),
                ("22", 1.000, 3.637_028),
                ("K9o", 1.000, 3.709_614),
                ("Q7s", 1.000, 3.606_031),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `three_icm`.
    const THREE_ICM: &[Expected] = &[
        (
            &[0, 1],
            7.089,
            2.926_097,
            &[
                ("AA", 1.000, 3.325_080),
                ("KQs", 0.000, 2.867_084),
                ("A5o", 0.000, 2.776_272),
                ("T9s", 0.000, 2.677_083),
                ("72o", 0.000, 2.467_888),
                ("22", 0.000, 2.727_320),
                ("K9o", 0.000, 2.731_110),
                ("Q7s", 0.000, 2.672_027),
            ],
        ),
        (
            &[0, 2],
            16.535,
            2.724_060,
            &[
                ("AA", 1.000, 3.198_188),
                ("KQs", 1.000, 2.783_118),
                ("A5o", 0.000, 2.698_838),
                ("T9s", 0.000, 2.611_182),
                ("72o", 0.000, 2.422_550),
                ("22", 0.000, 2.657_333),
                ("K9o", 0.000, 2.659_865),
                ("Q7s", 0.000, 2.606_796),
            ],
        ),
        (
            &[0],
            40.953,
            3.289_186,
            &[
                ("AA", 1.000, 3.411_045),
                ("KQs", 1.000, 3.317_499),
                ("A5o", 1.000, 3.302_160),
                ("T9s", 1.000, 3.301_687),
                ("72o", 0.000, 3.267_404),
                ("22", 1.000, 3.305_360),
                ("K9o", 1.000, 3.292_586),
                ("Q7s", 1.000, 3.292_822),
            ],
        ),
        (
            &[1, 2],
            46.834,
            2.695_794,
            &[
                ("AA", 1.000, 3.253_652),
                ("KQs", 1.000, 2.915_443),
                ("A5o", 1.000, 2.820_453),
                ("T9s", 1.000, 2.738_783),
                ("72o", 0.000, 2.476_817),
                ("22", 1.000, 2.724_664),
                ("K9o", 1.000, 2.817_065),
                ("Q7s", 1.000, 2.749_621),
            ],
        ),
        (
            &[1],
            77.245,
            2.858_129,
            &[
                ("AA", 1.000, 3.193_584),
                ("KQs", 1.000, 3.025_098),
                ("A5o", 1.000, 2.979_070),
                ("T9s", 1.000, 2.919_630),
                ("72o", 0.000, 2.826_245),
                ("22", 1.000, 2.947_337),
                ("K9o", 1.000, 2.969_302),
                ("Q7s", 1.000, 2.914_499),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `four`.
    const FOUR: &[Expected] = &[
        (
            &[0, 1],
            11.161,
            4.019_280,
            &[
                ("AA", 1.000, 5.362_466),
                ("KQs", 1.000, 4.064_049),
                ("A5o", 0.000, 3.796_617),
                ("T9s", 0.000, 3.652_245),
                ("72o", 0.000, 3.182_467),
                ("22", 0.000, 3.799_581),
                ("K9o", 0.000, 3.671_345),
                ("Q7s", 0.000, 3.571_919),
            ],
        ),
        (
            &[0, 2],
            5.430,
            2.615_051,
            &[
                ("AA", 1.000, 3.751_223),
                ("KQs", 0.000, 2.284_992),
                ("A5o", 0.000, 2.010_099),
                ("T9s", 0.000, 1.808_848),
                ("72o", 0.000, 1.269_225),
                ("22", 0.000, 1.972_852),
                ("K9o", 0.000, 1.831_868),
                ("Q7s", 0.000, 1.715_269),
            ],
        ),
        (
            &[0, 3],
            15.622,
            1.579_024,
            &[
                ("AA", 1.000, 2.852_496),
                ("KQs", 1.000, 1.732_731),
                ("A5o", 0.000, 1.513_527),
                ("T9s", 0.000, 1.372_899),
                ("72o", 0.000, 0.963_909),
                ("22", 0.000, 1.498_962),
                ("K9o", 0.000, 1.389_984),
                ("Q7s", 0.000, 1.302_415),
            ],
        ),
        (
            &[0],
            29.461,
            3.287_408,
            &[
                ("AA", 1.000, 3.820_317),
                ("KQs", 1.000, 3.372_578),
                ("A5o", 1.000, 3.299_085),
                ("T9s", 1.000, 3.319_366),
                ("72o", 0.000, 3.157_182),
                ("22", 1.000, 3.315_477),
                ("K9o", 0.000, 3.275_263),
                ("Q7s", 0.000, 3.281_431),
            ],
        ),
        (
            &[1, 2],
            10.407,
            2.638_362,
            &[
                ("AA", 1.000, 3.666_027),
                ("KQs", 1.000, 2.722_269),
                ("A5o", 0.000, 2.476_547),
                ("T9s", 0.000, 2.273_596),
                ("72o", 0.000, 1.473_063),
                ("22", 0.000, 2.150_551),
                ("K9o", 0.000, 2.464_369),
                ("Q7s", 0.000, 2.304_498),
            ],
        ),
        (
            &[1, 3],
            48.269,
            1.602_197,
            &[
                ("AA", 1.000, 2.777_824),
                ("KQs", 1.000, 2.060_090),
                ("A5o", 1.000, 1.870_518),
                ("T9s", 1.000, 1.718_147),
                ("72o", 0.000, 1.109_772),
                ("22", 1.000, 1.627_304),
                ("K9o", 1.000, 1.863_270),
                ("Q7s", 1.000, 1.740_887),
            ],
        ),
        (
            &[1],
            90.517,
            3.983_767,
            &[
                ("AA", 1.000, 4.684_488),
                ("KQs", 1.000, 4.307_689),
                ("A5o", 1.000, 4.208_441),
                ("T9s", 1.000, 4.134_540),
                ("72o", 0.000, 3.955_914),
                ("22", 1.000, 4.185_600),
                ("K9o", 1.000, 4.193_048),
                ("Q7s", 1.000, 4.118_856),
            ],
        ),
        (
            &[2, 3],
            61.946,
            1.541_074,
            &[
                ("AA", 1.000, 2.866_645),
                ("KQs", 1.000, 2.131_846),
                ("A5o", 1.000, 1.940_408),
                ("T9s", 1.000, 1.802_582),
                ("72o", 0.000, 1.155_527),
                ("22", 1.000, 1.687_114),
                ("K9o", 1.000, 1.939_377),
                ("Q7s", 1.000, 1.816_899),
            ],
        ),
        (
            &[2],
            96.120,
            2.494_144,
            &[
                ("AA", 1.000, 3.664_636),
                ("KQs", 1.000, 3.147_855),
                ("A5o", 1.000, 2.991_523),
                ("T9s", 1.000, 2.815_161),
                ("72o", 0.000, 2.469_953),
                ("22", 1.000, 2.880_513),
                ("K9o", 1.000, 2.979_106),
                ("Q7s", 1.000, 2.849_165),
            ],
        ),
    ];
}
